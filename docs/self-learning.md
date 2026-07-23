# Self-Learning

## Current Verified Facts

- Scope: `ubuntu-setup` root. Last verified: 2026-07-23.
- Real install and uninstall runs are intended to be launched with `sudo` from
  the normal target user. Direct root without `SUDO_USER` is unsafe because
  user-owned tooling and Docker group membership would target root.
- Docker native Engine is managed by the `docker` catalog item through Docker's
  official apt repository plus an allowlisted Python post-install action.
- Docker access on the inspected WSL host failed because `/var/run/docker.sock`
  is `root:docker` mode `660`, while user `nabeel` and running Codex processes
  lacked the `docker` supplementary group.
- Playwright Chromium on the inspected WSL host used Playwright `1.61.1`
  browsers from `~/.cache/ms-playwright`; launch failed because system browser
  libraries such as `libnspr4.so`, `libnss3.so`, `libnssutil3.so`,
  `libsmime3.so`, and `libasound.so.2` were not visible to the linker.
- Browser Validation Tools installs Playwright OS runtime dependencies for
  Ubuntu 22.04 and 24.04 only. Other Ubuntu releases must fail closed until
  package maps are verified.
- `./ubuntu-setup --doctor` is non-mutating and reports Docker/browser blockers
  as PASS/WARN/FAIL lines.
