from __future__ import annotations

import grp
import stat
from pathlib import Path

from runtime.catalog import SoftwareItem
from runtime.runner import RuntimeContext


DOCKER_DESKTOP_WSL_PATHS = (
    Path("/mnt/wsl/docker-desktop"),
    Path("/mnt/wsl/docker-desktop-data"),
)


def run_pre_install_actions(item: SoftwareItem, context: RuntimeContext) -> None:
    seen = getattr(context.command, "_ubuntu_setup_pre_install_actions", set())
    for action in item.data.get("pre_install", []):
        action_name = str(action)
        key = (item.id, action_name)
        if key in seen:
            continue
        seen.add(key)
        setattr(context.command, "_ubuntu_setup_pre_install_actions", seen)
        if action_name == "docker_preflight_native_engine":
            _docker_preflight_native_engine(context)
        else:
            raise RuntimeError(f"{item.id} declares unsupported pre_install action: {action_name}")


def run_post_install_actions(item: SoftwareItem, context: RuntimeContext) -> None:
    for action in item.data.get("post_install", []):
        action_name = str(action)
        if action_name == "pipx_ensurepath":
            context.command.run_as_user_shell("pipx ensurepath || true")
        elif action_name == "docker_configure_native_engine":
            _docker_configure_native_engine(context)
        else:
            raise RuntimeError(f"{item.id} declares unsupported post_install action: {action_name}")


def _docker_preflight_native_engine(context: RuntimeContext) -> None:
    if context.command.dry_run:
        print("[DRY-RUN] check Docker Desktop WSL integration conflict before native Docker Engine install")
        return
    _fail_on_docker_desktop_conflict(context)


def _docker_configure_native_engine(context: RuntimeContext) -> None:
    _fail_on_docker_desktop_conflict(context)
    target_user = context.host.real_user
    context.command.warn(
        "Adding a user to the docker group grants root-equivalent Docker access. "
        "ubuntu-setup never makes /var/run/docker.sock world-writable."
    )
    context.command.run(["groupadd", "--force", "docker"], sudo=True)
    context.command.run(["usermod", "-aG", "docker", target_user], sudo=True)

    if context.host.has_systemd:
        context.command.run(["systemctl", "enable", "--now", "containerd.service"], sudo=True)
        context.command.run(["systemctl", "enable", "--now", "docker.service"], sudo=True)
        context.command.run(["systemctl", "restart", "docker.service"], sudo=True)
    else:
        context.command.warn("systemd is not available; start Docker and containerd manually for this host.")

    _validate_docker_native_engine(context)
    if context.host.is_wsl:
        context.command.warn(
            "WSL detected: close Codex and run 'wsl --shutdown' from Windows before relying on "
            "new docker group membership in normal shells or Codex."
        )
    else:
        context.command.warn(
            "Existing shells and Codex processes will not gain docker group membership until they are restarted."
        )


def _fail_on_docker_desktop_conflict(context: RuntimeContext) -> None:
    if not context.host.is_wsl:
        return
    present = [str(path) for path in DOCKER_DESKTOP_WSL_PATHS if path.exists()]
    if present:
        raise RuntimeError(
            "Docker Desktop WSL integration appears to be present. ubuntu-setup's docker item manages "
            "native Docker Engine and will not install or reconfigure a competing engine while Docker "
            f"Desktop integration paths exist: {', '.join(present)}"
        )


def _validate_docker_native_engine(context: RuntimeContext) -> None:
    socket_path = Path("/var/run/docker.sock")
    if context.command.dry_run:
        print("[DRY-RUN] validate /var/run/docker.sock owner root, group docker, mode 660")
        print(f"[DRY-RUN] validate {context.host.real_user} can run docker info and Docker socket /_ping")
        return

    try:
        socket_stat = socket_path.stat()
    except OSError as exc:
        raise RuntimeError(f"Docker socket is missing or inaccessible: {socket_path}") from exc

    if not stat.S_ISSOCK(socket_stat.st_mode):
        raise RuntimeError(f"Docker socket path is not a Unix socket: {socket_path}")
    group = grp.getgrgid(socket_stat.st_gid).gr_name
    mode = stat.S_IMODE(socket_stat.st_mode)
    if socket_stat.st_uid != 0 or group != "docker":
        raise RuntimeError(
            f"Docker socket should be owned by root:docker; got uid={socket_stat.st_uid} group={group}"
        )
    if mode != 0o660:
        raise RuntimeError(f"Docker socket mode should be 660; got {mode:o}")

    membership = context.command.run(["id", "-nG", context.host.real_user], capture=True)
    if "docker" not in membership.stdout.split():
        raise RuntimeError(f"{context.host.real_user} is not listed in the docker group after usermod")

    context.command.run_as_user_shell("docker info >/dev/null")
    ping = context.command.run_as_user_shell(
        "curl --silent --show-error --unix-socket /var/run/docker.sock http://localhost/_ping",
        capture=True,
    )
    if ping.stdout.strip() != "OK":
        raise RuntimeError(f"Docker socket /_ping returned unexpected output: {ping.stdout.strip()!r}")
