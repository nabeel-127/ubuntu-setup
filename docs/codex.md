# Codex Ledger

Canonical Codex ledger for this repository. The historical top-level
`codex.md` is preserved as a legacy work log for entries before 2026-07-23.

## 2026-07-23T09:20:37Z; session CLI-DOCKER-BROWSER-001

User goal: implement repository fixes for Docker API permission denial at
`/var/run/docker.sock` and Playwright Chromium failing to load `libnspr4.so`,
using Docker setup inside the existing Docker flow, a single Browser Validation
Tools checkbox, and a focused diagnostics command.

Agents/roles/sides: main controller for terminal Ubuntu setup CLI; implementation
worker spawned and closed after stalling without handoff; System/Product QA
agent; User Simulation QA agent.

Branch/worktree and revisions: `main`, start revision `c5af660`, dirty
`AGENTS.md` present before work and left untouched.

Scope and decisions: real install/uninstall now require `sudo` with `SUDO_USER`;
`--list`, `--dry-run`, and `--doctor` remain non-mutating and do not require
sudo. Docker native Engine stays one catalog item and runs allowlisted Python
pre/post-install actions. Browser Validation Tools is one Programming/Browsers
catalog item that installs Playwright OS dependencies for Ubuntu 22.04 and
24.04 only. No real apt install, usermod, groupadd, or systemctl mutation was
run during implementation.

Files changed:

- `bootstrap.py`: added `--doctor`, sudo-launch guard for real installs and
  resolver display in `--list`.
- `runtime/runner.py`: runs allowlisted pre-install actions before certificate,
  source, and package mutation.
- `config/software.yaml`: added `browser-validation-tools`; added Docker
  `docker_preflight_native_engine` and `docker_configure_native_engine` actions.
- `system/browser_validation.py`: added Playwright runtime package maps and
  supported Ubuntu release resolver.
- `system/doctor.py`: added non-mutating Docker/browser diagnostics.
- `system/packages/actions.py`: added allowlisted pre/post-install handlers,
  Docker Desktop WSL preflight, Docker group/service/socket validation, and
  idempotent pre-install action execution.
- `system/packages/apt/ubuntu.py`: added Browser Validation Tools resolver and
  shared post-install action handling.
- `system/packages/apt/external.py`: runs pre-install actions before source or
  package mutation and post-install actions on install/rerun.
- `tests/smoke.sh`: added coverage for sudo guard, Docker lifecycle dry-run,
  Docker Desktop preflight, Browser Validation Tools resolver, doctor output,
  unsupported Ubuntu release behavior, and no `chmod 666`.
- `README.md`, `docs/architecture.md`, `docs/software-sources.md`,
  `docs/ubuntu-setup-execution-report.md`: updated current user and architecture
  documentation.
- Added `docs/self-learning.md`, `docs/features/workstation-runtime.md`,
  `docs/user-stories/workstation-validation.md`,
  `docs/testing/runtime-diagnostics.md`,
  `docs/investigations/qa-blockers-2026-07-23.md`, and this ledger.

Commands and results:

- `cat /etc/os-release`, `uname -a`, `dpkg --print-architecture`,
  `ps -p 1 -o comm=`, `whoami`, `id`, `getent group docker`,
  `stat -Lc ... /var/run/docker.sock`: verified Ubuntu 24.04 WSL2, `amd64`,
  systemd, user `nabeel`, socket `root:docker` mode `660`, and user not in
  `docker`.
- `docker --version`, `docker context show`, `docker context ls`, `docker info`,
  `curl --unix-socket /var/run/docker.sock http://localhost/_ping`,
  `systemctl is-active docker`, `systemctl is-active containerd`: verified Docker
  packages/services/context are present but non-root API access fails.
- `dpkg-query -W libnspr4 libnss3`, `ldconfig -p`, Playwright cache ownership,
  `file` and `ldd` on Playwright Chromium binaries, and a Node Playwright launch
  attempt in `/home/nabeel/Workspace/Codebase/planner/planner-web`: verified the
  browser blocker is missing OS libraries, not cache ownership or architecture.
- `npm exec --no -- playwright install-deps --dry-run chromium` in the local
  Playwright project: verified missing runtime packages include `libnspr4`,
  `libnss3`, and `libasound2t64`.
- `python3 -m compileall -q bootstrap.py main.py runtime system`: pass.
- `PYTHONDONTWRITEBYTECODE=1 ./tests/smoke.sh`: pass after D-001 fix.
- `PYTHONDONTWRITEBYTECODE=1 ./ubuntu-setup --doctor`: expected exit `1` on the
  current unfixed host, reporting Docker group/API failures and missing browser
  runtime libraries.
- `PYTHONDONTWRITEBYTECODE=1 ./ubuntu-setup --include-wsl-skipped --yes --dry-run --only docker`:
  pass; dry-run shows Docker Desktop preflight, Docker packages, group/user
  setup, systemd service commands, socket validation, root-equivalent warning,
  and WSL/Codex restart warning.
- `PYTHONDONTWRITEBYTECODE=1 ./ubuntu-setup --yes --dry-run --only browser-validation-tools`:
  pass; dry-run shows Playwright browser runtime package set with `libnspr4`,
  `libnss3`, and `libasound2t64`.
- `PYTHONDONTWRITEBYTECODE=1 ./ubuntu-setup --yes --only git`: expected exit `1`
  before mutation with sudo-launch guard.

QA and defects:

- System/Product QA initially reported D-001 Blocker: smoke suite failed in an
  inline adapter test because Docker Desktop preflight metadata existed but
  External Apt did not run pre-install actions before package mutation in direct
  adapter execution. Fixed by wiring External Apt pre-install calls and making
  pre-install actions idempotent per command runner. System/Product QA retest
  passed.
- User Simulation QA passed public CLI journeys: help, doctor, Docker dry-run,
  Browser Validation Tools dry-run, non-sudo real install refusal, and
  programming category listing.

Security/privacy/operations impact: Docker group setup is explicit and warns
that membership is root-equivalent. The code never makes the Docker socket
world-writable and refuses likely Docker Desktop WSL/native Engine conflicts.
Doctor is read-only. Browser runtime installs OS packages only; projects still
own pinned Playwright browsers.

Remaining risks and next steps: The actual host blockers remain until the user
runs the real setup command with sudo and restarts WSL/Codex. `AGENTS.md` was
already dirty and protected; it was not modified.
