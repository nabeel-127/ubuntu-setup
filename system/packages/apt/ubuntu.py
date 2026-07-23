from __future__ import annotations

from runtime.catalog import SoftwareItem
from runtime.runner import RuntimeContext
from system.browser_validation import PLAYWRIGHT_RUNTIME_RESOLVER, browser_validation_packages
from system.packages.actions import run_post_install_actions


def install_items(items: list[SoftwareItem], context: RuntimeContext) -> None:
    command = context.command

    for item in items:
        if not _supports_arch(item, context.host.arch):
            command.warn(f"Skipping {item.title}: unsupported architecture {context.host.arch}")
            continue

        for component in item.data.get("enable_components", []):
            command.run(["add-apt-repository", "-y", str(component)], sudo=True)

        for architecture in item.data.get("foreign_architectures", []):
            _ensure_foreign_architecture(str(architecture), context)

    command.run(["apt", "update"], sudo=True)

    for item in items:
        if not _supports_arch(item, context.host.arch):
            continue
        packages = _packages_for_item(item, context)
        missing = [package for package in packages if not _package_installed(package, context)]
        if not missing:
            command.info(f"Already installed: {item.title}")
            _run_post_install(item, context)
            continue
        command.info(f"Installing {item.title}: {', '.join(missing)}")
        command.run(["apt", "install", "-y", *missing], sudo=True)
        _run_post_install(item, context)


def uninstall_items(items: list[SoftwareItem], context: RuntimeContext) -> None:
    command = context.command

    for item in items:
        if not _supports_arch(item, context.host.arch):
            command.warn(f"Skipping {item.title}: unsupported architecture {context.host.arch}")
            continue

        packages = _removal_packages_for_item(item, context)
        if not packages:
            command.info(f"Not installed: {item.title}")
            continue

        command.info(f"Uninstalling {item.title}: {', '.join(packages)}")
        command.run(["apt", "remove", "-y", *packages], sudo=True)


def _packages_for_item(item: SoftwareItem, context: RuntimeContext) -> list[str]:
    if item.data.get("resolver") == "dotnet_lts":
        return [_resolve_dotnet_package(context)]
    if item.data.get("resolver") == PLAYWRIGHT_RUNTIME_RESOLVER:
        return browser_validation_packages(context.host)

    candidates = item.data.get("package_candidates")
    if isinstance(candidates, list) and candidates:
        if any(_package_installed(str(candidate), context) for candidate in candidates):
            return []
        for candidate in candidates:
            package = str(candidate)
            if _package_available(package, context):
                return [package]
        return [str(candidates[-1])]

    return item.packages


def _removal_packages_for_item(item: SoftwareItem, context: RuntimeContext) -> list[str]:
    if item.data.get("resolver") == "dotnet_lts":
        candidates = ["dotnet-sdk-10.0", "dotnet-sdk-8.0"]
    elif isinstance(item.data.get("package_candidates"), list):
        candidates = [str(package) for package in item.data["package_candidates"]]
    else:
        candidates = item.packages

    if context.command.dry_run:
        return candidates
    return [package for package in candidates if _package_installed(package, context)]


def _resolve_dotnet_package(context: RuntimeContext) -> str:
    for package in ["dotnet-sdk-10.0", "dotnet-sdk-8.0"]:
        if _package_available(package, context):
            return package
    return "dotnet-sdk-10.0"


def _package_installed(package: str, context: RuntimeContext) -> bool:
    result = context.command.run(
        ["dpkg-query", "-W", "-f=${Status}", package],
        capture=True,
        check=False,
    )
    return result.returncode == 0 and "install ok installed" in result.stdout


def _package_available(package: str, context: RuntimeContext) -> bool:
    if context.command.dry_run:
        return True
    result = context.command.run(["apt-cache", "show", package], capture=True, check=False)
    return result.returncode == 0


def _ensure_foreign_architecture(architecture: str, context: RuntimeContext) -> None:
    if architecture == context.host.arch:
        return
    result = context.command.run(
        ["dpkg", "--print-foreign-architectures"],
        capture=True,
        check=False,
    )
    enabled = set(result.stdout.splitlines())
    if architecture in enabled:
        return
    context.command.info(f"Enabling {architecture} architecture support")
    context.command.run(["dpkg", "--add-architecture", architecture], sudo=True)


def _run_post_install(item: SoftwareItem, context: RuntimeContext) -> None:
    run_post_install_actions(item, context)


def _supports_arch(item: SoftwareItem, arch: str) -> bool:
    supported = item.data.get("architectures")
    return not supported or arch in supported
