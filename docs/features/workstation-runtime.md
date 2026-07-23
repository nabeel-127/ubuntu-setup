# Workstation Runtime Features

## Docker Engine Runtime

The Docker Engine item installs native Docker Engine packages from Docker's
official Ubuntu apt repository. It runs the allowlisted
`docker_preflight_native_engine` action before apt mutation and
`docker_configure_native_engine` after package installation.

Behavior:

- Detects likely Docker Desktop WSL integration paths and refuses to configure a
  competing native Engine when they are present.
- Creates or reuses the `docker` group, adds the invoking `SUDO_USER`, enables
  and starts `containerd.service` and `docker.service` when systemd is present,
  and restarts Docker.
- Validates that `/var/run/docker.sock` is a Unix socket owned by `root:docker`
  with non-world-writable permissions.
- Validates Docker API access as the target user with `docker info` and socket
  `/_ping`.
- Warns that Docker group membership is root-equivalent and that existing
  shells/Codex processes need restart. On WSL, users should run
  `wsl --shutdown` from Windows.

## Browser Validation Tools

`browser-validation-tools` is an Ubuntu Apt item in the Programming and Browsers
categories. It installs OS runtime packages for Playwright browser validation,
including Chromium, Firefox, WebKit, common fonts, and `xvfb` dependencies.

Behavior:

- Supports Ubuntu 22.04 and 24.04 package maps.
- Fails closed on other Ubuntu releases until package names are verified.
- Does not install Playwright packages or browser binaries. Each project still
  owns its pinned Playwright dependency and browser install command.

## Doctor Diagnostics

`./ubuntu-setup --doctor` runs non-mutating diagnostics for Docker and browser
validation readiness.

Docker checks include CLI availability, context readability, systemd service
state, socket ownership/mode, target/current group membership, Docker API access,
socket `/_ping`, and running Codex process group membership.

Browser checks include supported Ubuntu version, Browser Validation Tools
package installation, linker-visible browser libraries, temporary
`LD_LIBRARY_PATH` workarounds, Playwright cache ownership, unresolved browser
executable libraries, and WSLg display signals.
