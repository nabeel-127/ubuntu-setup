# Workstation Validation User Stories

## WV-001: Configure Docker for project validation

Persona: developer using Docker-backed local services and Codex QA.

Given Docker Engine is selected in `ubuntu-setup`, when the developer runs
`sudo ./ubuntu-setup --only docker`, then native Docker packages are installed,
the invoking user is added to the `docker` group, services are started when
systemd is available, and Docker socket access is validated without making the
socket world-writable.

Alternate flow: on WSL with Docker Desktop integration detected, setup refuses
native Engine configuration and explains the conflict rather than uninstalling
anything.

Postcondition: the developer restarts shells and Codex; on WSL this means
running `wsl --shutdown` from Windows before reopening Ubuntu.

## WV-002: Prepare browser validation runtime

Persona: developer running Playwright browser checks from project-specific
dependencies.

Given Browser Validation Tools is selected, when the developer runs
`sudo ./ubuntu-setup --only browser-validation-tools`, then Ubuntu installs the
OS libraries, fonts, and `xvfb` packages required by Playwright browser
validation for the supported Ubuntu release.

Postcondition: each project still runs its own pinned browser install command,
such as `npx playwright install`, before running tests.

## WV-003: Diagnose blockers without mutation

Persona: developer or Codex agent investigating failed Docker/browser QA.

Given no host mutation is desired, when `./ubuntu-setup --doctor` is run, then
the CLI reports PASS/WARN/FAIL lines for Docker and browser validation readiness
and exits non-zero if any blocker is detected.
