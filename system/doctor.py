from __future__ import annotations

import grp
import os
import pwd
import re
import shutil
import stat
import subprocess
from dataclasses import dataclass
from pathlib import Path

from runtime.runner import RuntimeContext
from system.browser_validation import REQUIRED_BROWSER_LIBRARIES, browser_validation_packages, supported_ubuntu_version


@dataclass(frozen=True)
class DoctorCheck:
    status: str
    area: str
    message: str
    detail: str = ""


def run_doctor(context: RuntimeContext) -> bool:
    checks: list[DoctorCheck] = []
    checks.extend(_docker_checks(context))
    checks.extend(_browser_checks(context))

    for check in checks:
        line = f"[{check.status}] {check.area}: {check.message}"
        if check.detail:
            line = f"{line} ({check.detail})"
        print(line)

    return not any(check.status == "FAIL" for check in checks)


def _docker_checks(context: RuntimeContext) -> list[DoctorCheck]:
    checks: list[DoctorCheck] = []
    command = context.command

    if not command.command_exists("docker"):
        return [_fail("docker", "Docker CLI is not installed or not on PATH")]
    version = command.run(["docker", "--version"], capture=True, check=False)
    _add_result(checks, version.returncode == 0, "docker", "Docker CLI is available", _first_line(version.stdout or version.stderr))

    context_result = command.run(["docker", "context", "show"], capture=True, check=False)
    _add_result(
        checks,
        context_result.returncode == 0,
        "docker",
        "Docker context can be read",
        _first_line(context_result.stdout or context_result.stderr),
    )

    if context.host.has_systemd:
        for service in ["containerd", "docker"]:
            result = command.run(["systemctl", "is-active", service], capture=True, check=False)
            _add_result(checks, result.returncode == 0, "docker", f"{service} service is active", _first_line(result.stdout or result.stderr))
    else:
        checks.append(_warn("docker", "systemd is not available; service state was not checked"))

    socket_path = Path("/var/run/docker.sock")
    checks.extend(_docker_socket_checks(socket_path))
    checks.extend(_docker_group_checks(context, socket_path))

    info = command.run(_bounded_args(context, 15, ["docker", "info"]), capture=True, check=False)
    _add_result(checks, info.returncode == 0, "docker", "current process can call docker info", _first_line(info.stderr or info.stdout))

    if not command.command_exists("curl"):
        checks.append(_fail("docker", "curl is not installed; Docker socket /_ping could not be checked"))
    else:
        ping = command.run(
            _bounded_args(
                context,
                10,
                [
                    "curl",
                    "--silent",
                    "--show-error",
                    "--max-time",
                    "10",
                    "--unix-socket",
                    str(socket_path),
                    "http://localhost/_ping",
                ],
            ),
            capture=True,
            check=False,
        )
        _add_result(checks, ping.returncode == 0 and ping.stdout.strip() == "OK", "docker", "Docker socket /_ping returns OK", _first_line(ping.stderr or ping.stdout))
    checks.extend(_codex_docker_group_checks(socket_path))
    return checks


def _docker_socket_checks(socket_path: Path) -> list[DoctorCheck]:
    try:
        socket_stat = socket_path.stat()
    except OSError as exc:
        return [_fail("docker", "Docker socket is missing or inaccessible", str(exc))]

    checks = []
    mode = stat.S_IMODE(socket_stat.st_mode)
    group = _group_name(socket_stat.st_gid)
    detail = f"mode={mode:o} uid={socket_stat.st_uid} group={group}"
    checks.append(_pass("docker", "Docker socket exists", detail))
    _add_result(checks, stat.S_ISSOCK(socket_stat.st_mode), "docker", "Docker socket path is a Unix socket", detail)
    _add_result(checks, socket_stat.st_uid == 0 and group == "docker", "docker", "Docker socket owner/group is root:docker", detail)
    _add_result(checks, mode == 0o660, "docker", "Docker socket mode is 660", detail)
    return checks


def _docker_group_checks(context: RuntimeContext, socket_path: Path) -> list[DoctorCheck]:
    checks = []
    try:
        docker_group = grp.getgrnam("docker")
    except KeyError:
        return [_fail("docker", "docker group does not exist")]

    target_groups = context.command.run(["id", "-nG", context.host.real_user], capture=True, check=False)
    _add_result(
        checks,
        target_groups.returncode == 0 and "docker" in target_groups.stdout.split(),
        "docker",
        f"{context.host.real_user} is listed in the docker group",
        _first_line(target_groups.stderr or target_groups.stdout),
    )

    if os.geteuid() == 0:
        checks.append(_warn("docker", "doctor is running as root; current non-root process group membership was not proven"))
    else:
        _add_result(
            checks,
            docker_group.gr_gid in os.getgroups(),
            "docker",
            "current process has docker as a supplementary group",
            f"socket={socket_path}",
        )
    return checks


def _codex_docker_group_checks(socket_path: Path) -> list[DoctorCheck]:
    try:
        docker_gid = grp.getgrnam("docker").gr_gid
    except KeyError:
        return []

    pgrep = _run_capture(["pgrep", "-f", "[c]odex"])
    if pgrep.returncode != 0 or not pgrep.stdout.strip():
        return [_warn("docker", "no running Codex processes found for docker group inspection")]

    missing: list[str] = []
    for pid in pgrep.stdout.split():
        status = Path("/proc") / pid / "status"
        try:
            text = status.read_text(encoding="utf-8")
        except OSError:
            continue
        groups_line = next((line for line in text.splitlines() if line.startswith("Groups:")), "")
        groups = {int(value) for value in groups_line.removeprefix("Groups:").split() if value.isdigit()}
        if docker_gid not in groups:
            missing.append(pid)

    if missing:
        return [
            _fail(
                "docker",
                "running Codex processes do not have docker group membership",
                f"pids={','.join(missing)} socket={socket_path}",
            )
        ]
    return [_pass("docker", "running Codex processes include docker group membership")]


def _browser_checks(context: RuntimeContext) -> list[DoctorCheck]:
    checks: list[DoctorCheck] = []
    try:
        version = supported_ubuntu_version(context.host)
        checks.append(_pass("browser", "Ubuntu version is supported for browser-validation-tools", version))
        required_packages = browser_validation_packages(context.host)
    except RuntimeError as exc:
        return [_fail("browser", str(exc))]

    missing_packages = _missing_packages(required_packages, context)
    if missing_packages:
        checks.append(_fail("browser", "browser-validation-tools packages are missing", ", ".join(missing_packages[:20])))
    else:
        checks.append(_pass("browser", "browser-validation-tools packages are installed"))

    if not context.command.command_exists("ldconfig"):
        checks.append(_fail("browser", "ldconfig is not installed or not on PATH"))
    else:
        linker = context.command.run(["ldconfig", "-p"], capture=True, check=False)
        if linker.returncode != 0:
            checks.append(_fail("browser", "ldconfig cache could not be read", _first_line(linker.stderr)))
        else:
            missing_libraries = [library for library in REQUIRED_BROWSER_LIBRARIES if library not in linker.stdout]
            if missing_libraries:
                checks.append(_fail("browser", "required browser libraries are not visible to the linker", ", ".join(missing_libraries)))
            else:
                checks.append(_pass("browser", "required browser libraries are visible to the linker"))

    checks.extend(_ld_library_path_checks(context))
    checks.extend(_playwright_cache_checks(context))
    checks.extend(_wslg_checks(context))
    return checks


def _bounded_args(context: RuntimeContext, seconds: int, args: list[str]) -> list[str]:
    if context.command.command_exists("timeout"):
        return ["timeout", f"{seconds}s", *args]
    return args


def _missing_packages(packages: list[str], context: RuntimeContext) -> list[str]:
    if not context.command.command_exists("dpkg-query"):
        return packages
    missing = []
    for package in packages:
        result = context.command.run(["dpkg-query", "-W", "-f=${Status}", package], capture=True, check=False)
        if result.returncode != 0 or "install ok installed" not in result.stdout:
            missing.append(package)
    return missing


def _ld_library_path_checks(context: RuntimeContext) -> list[DoctorCheck]:
    pattern = re.compile(r"LD_LIBRARY_PATH.*(tmp|temp|nspr|nss|chrom)", re.IGNORECASE)
    checks = []
    value = os.environ.get("LD_LIBRARY_PATH", "")
    if value and re.search(r"(tmp|temp|nspr|nss|chrom)", value, re.IGNORECASE):
        checks.append(_warn("browser", "LD_LIBRARY_PATH contains a temporary browser-library-looking path", value))
    else:
        checks.append(_pass("browser", "current LD_LIBRARY_PATH has no browser temporary-library workaround"))

    hits = []
    for name in [".bashrc", ".profile", ".bash_profile", ".zshrc"]:
        path = context.host.real_home / name
        try:
            for index, line in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
                if pattern.search(line):
                    hits.append(f"{path}:{index}")
        except OSError:
            continue
    if hits:
        checks.append(_warn("browser", "shell profile may contain obsolete browser LD_LIBRARY_PATH workaround", ", ".join(hits)))
    else:
        checks.append(_pass("browser", "shell profiles have no detected browser LD_LIBRARY_PATH workaround"))
    return checks


def _playwright_cache_checks(context: RuntimeContext) -> list[DoctorCheck]:
    cache = context.host.real_home / ".cache" / "ms-playwright"
    if not cache.exists():
        return [_warn("browser", "Playwright browser cache is absent; projects still need their pinned browser install")]

    checks = [_pass("browser", "Playwright browser cache exists", str(cache))]
    target_uid = _uid_for_user(context.host.real_user)
    not_owned = []
    browser_executables = []
    for path in _walk_limited(cache, max_depth=5):
        try:
            path_stat = path.stat()
        except OSError:
            continue
        if path_stat.st_uid != target_uid and len(not_owned) < 10:
            not_owned.append(str(path))
        if path.is_file() and os.access(path, os.X_OK) and path.name in {"chrome", "chrome-headless-shell", "headless_shell"}:
            browser_executables.append(path)

    if not_owned:
        checks.append(_fail("browser", "Playwright cache contains files not owned by the target user", ", ".join(not_owned)))
    else:
        checks.append(_pass("browser", "Playwright cache ownership matches target user"))

    if not browser_executables:
        checks.append(_warn("browser", "no Playwright browser executable found in cache"))
        return checks

    if not context.command.command_exists("ldd"):
        checks.append(_fail("browser", "ldd is not installed; browser executable shared libraries could not be checked"))
        return checks

    unresolved = []
    for executable in browser_executables:
        result = context.command.run(["ldd", str(executable)], capture=True, check=False)
        missing = [line.strip() for line in result.stdout.splitlines() if "not found" in line]
        if missing:
            unresolved.append(f"{executable}: {'; '.join(missing[:5])}")
    if unresolved:
        checks.append(_fail("browser", "Playwright browser executables have unresolved shared libraries", " | ".join(unresolved[:3])))
    else:
        checks.append(_pass("browser", "Playwright browser executables have no unresolved shared libraries"))
    return checks


def _wslg_checks(context: RuntimeContext) -> list[DoctorCheck]:
    if not context.host.is_wsl:
        return []
    details = f"DISPLAY={os.environ.get('DISPLAY', '')} WAYLAND_DISPLAY={os.environ.get('WAYLAND_DISPLAY', '')}"
    if Path("/mnt/wslg").is_dir() and (os.environ.get("DISPLAY") or os.environ.get("WAYLAND_DISPLAY")):
        return [_pass("browser", "WSLg signals are present for headed browser QA", details)]
    return [_warn("browser", "WSLg/display signals are missing; headless QA may still work", details)]


def _walk_limited(root: Path, *, max_depth: int) -> list[Path]:
    paths: list[Path] = []
    base_depth = len(root.parts)
    for current, directories, filenames in os.walk(root):
        current_path = Path(current)
        depth = len(current_path.parts) - base_depth
        if depth >= max_depth:
            directories[:] = []
        paths.append(current_path)
        paths.extend(current_path / filename for filename in filenames)
    return paths


def _uid_for_user(user: str) -> int:
    try:
        return pwd.getpwnam(user).pw_uid
    except KeyError:
        return os.getuid()


def _group_name(gid: int) -> str:
    try:
        return grp.getgrgid(gid).gr_name
    except KeyError:
        return str(gid)


def _add_result(checks: list[DoctorCheck], ok: bool, area: str, message: str, detail: str = "") -> None:
    checks.append(_pass(area, message, detail) if ok else _fail(area, message, detail))


def _pass(area: str, message: str, detail: str = "") -> DoctorCheck:
    return DoctorCheck("PASS", area, message, detail)


def _warn(area: str, message: str, detail: str = "") -> DoctorCheck:
    return DoctorCheck("WARN", area, message, detail)


def _fail(area: str, message: str, detail: str = "") -> DoctorCheck:
    return DoctorCheck("FAIL", area, message, detail)


def _first_line(text: str) -> str:
    return next((line.strip() for line in text.splitlines() if line.strip()), "")


def _run_capture(args: list[str]) -> subprocess.CompletedProcess[str]:
    if shutil.which(args[0]) is None:
        return subprocess.CompletedProcess(args, 127, "", f"{args[0]} is not installed")
    return subprocess.run(args, check=False, text=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
