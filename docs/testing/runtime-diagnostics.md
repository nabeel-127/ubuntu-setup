# Runtime Diagnostics Testing

## Current Environment Observation

Last checked: 2026-07-23 on Ubuntu 24.04 WSL2.

Observed Docker blocker before applying setup:

- Docker CLI and compose plugin are installed.
- `containerd` and `docker` services are active.
- `/var/run/docker.sock` is `root:docker` mode `660`.
- User `nabeel` and running Codex processes lack the `docker` supplementary
  group, so non-root Docker API access fails.

Observed browser blocker before applying setup:

- Playwright `1.61.1` browser cache exists under `~/.cache/ms-playwright` and is
  owned by `nabeel`.
- Chromium and headless shell have unresolved `libnspr4.so`, `libnss3.so`,
  `libnssutil3.so`, `libsmime3.so`, and `libasound.so.2`.
- WSLg signals are present, so headed QA is not the first browser blocker.

## Reusable Checks

- `python3 -m compileall -q bootstrap.py main.py runtime system`
- `PYTHONDONTWRITEBYTECODE=1 ./tests/smoke.sh`
- `./ubuntu-setup --doctor`
- `PYTHONDONTWRITEBYTECODE=1 ./ubuntu-setup --include-wsl-skipped --yes --dry-run --only docker`
- `PYTHONDONTWRITEBYTECODE=1 ./ubuntu-setup --yes --dry-run --only browser-validation-tools`
