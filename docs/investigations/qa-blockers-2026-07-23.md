# Docker and Browser QA Blockers

Date: 2026-07-23
Revision inspected before changes: c5af660
Agents: main controller; implementation worker attempted and was closed after
stalling.

## Question

Why were Docker-backed full-stack validation and Playwright browser validation
blocked on this PC, and what repository changes should make future workstation
setup cover those requirements?

## Evidence

- Host is Ubuntu 24.04 WSL2 on `amd64` with systemd.
- Docker packages `docker-ce`, `docker-ce-cli`, `containerd.io`,
  `docker-buildx-plugin`, and `docker-compose-plugin` are installed; services
  are active.
- Docker context is `default` and points at `unix:///var/run/docker.sock`.
- Docker socket is `root:docker` mode `660`; user `nabeel` and running Codex
  processes do not include the `docker` group.
- Local Playwright project found at
  `/home/nabeel/Workspace/Codebase/planner/planner-web`, pinned to Playwright
  `1.61.1`.
- Playwright browser cache is owned by `nabeel`, but Chromium launch fails on
  `libnspr4.so`, and `ldd` also reports missing NSS and ALSA libraries.
- Playwright `install-deps --dry-run chromium` reported missing system packages
  including `libnspr4`, `libnss3`, and `libasound2t64`.

## Conclusion

Docker was blocked by target/current process group membership, not missing
Docker packages or inactive services. Browser validation was blocked by missing
Ubuntu OS runtime libraries, not by missing Playwright browser cache or wrong
architecture.

Repository changes should configure Docker native Engine usability as part of
the Docker item, add a single Browser Validation Tools checkbox for Playwright
OS dependencies, and provide a non-mutating doctor command that reports these
states directly.
