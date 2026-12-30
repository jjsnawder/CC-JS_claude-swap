# Code map

`CC-JS_claude-swap` is an editable fork of `claude-swap` (`cswap`) installed into system Python 3.13. Code lives under `src/claude_swap/`; tests live under `tests/`.

## Entry points

There are no scheduled timers in this repo. Everything runs by hand (or from another tool invoking `cswap`):

- **CLI scripts:** `cswap` and `claude-swap` both call `claude_swap.cli:main` (defined in `pyproject.toml`, implemented in `src/claude_swap/cli.py`).
- **Module run:** `python -m claude_swap` runs `src/claude_swap/__main__.py`, which calls `claude_swap.cli:main`.
- **Default interactive view:** bare `cswap` in a terminal opens the Textual dashboard (`src/claude_swap/tui/app.py`). `cswap watch` opens straight to the live monitor.
- **Pre-dispatched commands** (in `src/claude_swap/cli.py`): `run`, `auto`, `config`, `warm`, `engine` (fork-only, delegates to `src/claude_swap/engine_control.py`), `fleet` (fork-only, delegates to `src/claude_swap/fleet_remote.py`), `map`, `unmap`, `unclaimed`, `alias`, `threshold`, `priority`, `swap`, `move`.
- **Flag-aliased commands** (`_SUBCOMMAND_FLAGS` in `src/claude_swap/cli.py`): `help`, `list`/`ls`, `status`, `switch`, `add`, `add-token`, `remove`/`rm`, `disable`, `enable`, `export`, `import`, `import-usage`, `purge`, `upgrade`/`update`, `tui`, `watch`, `menubar`.
- **macOS menu bar:** `cswap menubar` runs `src/claude_swap/menubar.py` (optional LaunchAgent via `src/claude_swap/launch_agent.py` and wrapper bundle via `src/claude_swap/app_bundle.py`).
- **Manual scratch trial:** `python tools/trial/cswap_trial.py <args>` runs `cswap` against a scratch store guarded by `tools/trial/guard.py`.
- **Usage report helper:** `python tools/report_model_usage.py` parses local session JSONL usage metadata.

## Which file for which change

| Change | Open |
|---|---|
| CLI flags, subcommands, dispatch | `src/claude_swap/cli.py` |
| Core add/remove/switch/move/swap account logic | `src/claude_swap/switcher.py` |
| Credential storage, `.enc` files, unclaimed stash | `src/claude_swap/credentials.py`, `src/claude_swap/macos_keychain.py` |
| Claude Code config and backup path resolution | `src/claude_swap/paths.py` |
| Auto-switch loop, ranking, cooldown, quarantine | `src/claude_swap/autoswitch.py`, `src/claude_swap/lines.py`, `src/claude_swap/poll_policy.py` |
| Settings load/save, validation, suppressed strategies | `src/claude_swap/settings.py` |
| Data models and custom errors | `src/claude_swap/models.py`, `src/claude_swap/exceptions.py` |
| OAuth token refresh and usage API calls | `src/claude_swap/oauth.py`, `src/claude_swap/pace.py` |
| Usage cache and backoff table | `src/claude_swap/usage_store.py`, `src/claude_swap/cache.py` |
| Snapshot read path for TUI / GUI shells | `src/claude_swap/snapshot_source.py` |
| JSON output envelopes (`--json`) | `src/claude_swap/json_output.py` |
| Session mode (`cswap run`) and directory mappings | `src/claude_swap/session.py`, `src/claude_swap/mappings.py` |
| Export/import accounts (`cswap export` / `import`) | `src/claude_swap/transfer.py` |
| Warmup stagger (`cswap warm`) | `src/claude_swap/warmup.py` |
| Outside control of running engine (`cswap engine`) | `src/claude_swap/engine_control.py` |
| Fleet leader/worker follow (`cswap fleet`) | `src/claude_swap/fleet_remote.py`, `src/claude_swap/fleet_lease.py`, `src/claude_swap/fleet_leader.py`, `src/claude_swap/fleet_alerts.py` |
| TUI app, screens, widgets, modals, styles | `src/claude_swap/tui/app.py`, `src/claude_swap/tui/dashboard.py`, `src/claude_swap/tui/autoview.py`, `src/claude_swap/tui/fleetview.py`, `src/claude_swap/tui/data.py`, `src/claude_swap/tui/modals.py`, `src/claude_swap/tui/widgets.py`, `src/claude_swap/tui/theme.py`, `src/claude_swap/tui/cswap.tcss` |
| File locking and Claude Code lock cooperation | `src/claude_swap/locking.py`, `src/claude_swap/claude_locks.py` |
| Process detection and safe subprocess spawning | `src/claude_swap/process_detection.py`, `src/claude_swap/spawn.py`, `src/claude_swap/fsutil.py` |
| Terminal output, theme appearance, logging | `src/claude_swap/printer.py`, `src/claude_swap/appearance.py`, `src/claude_swap/logging_config.py` |
| One-time data migrations and update check | `src/claude_swap/migrations.py`, `src/claude_swap/update_check.py` |
| macOS menu bar, `.app` bundle, launchd agent | `src/claude_swap/menubar.py`, `src/claude_swap/app_bundle.py`, `src/claude_swap/launch_agent.py` |
| Scratch-store manual trial helpers | `tools/trial/cswap_trial.py`, `tools/trial/fake_account.py`, `tools/trial/guard.py` |
| Test runner wrapper (low priority) | `tools/run_tests_low.py` |
| Package metadata, entry points, pytest config | `pyproject.toml` |
| Agent roster, routing, subagent guard hook | `.claude/routing.md`, `.claude/agents/`, `.claude/hooks/guard_subagent.py` |

## Tests

Tests live in `tests/` with shared fixtures and the real-store write guard in `tests/conftest.py`. Sample fixture data is in `tests/fixtures/sample_config.json`. Run via `tools/run_tests_low.py` so pytest runs at `BELOW_NORMAL` priority (it defaults to `-n 8`, overriding `pyproject.toml`'s `-n auto`).

- **All tests:** `python tools/run_tests_low.py -q -n 4 -p no:cacheprovider`
- **One test file:** `python tools/run_tests_low.py -q -n 0 -p no:cacheprovider tests/test_autoswitch.py`
- **One test function:** `python tools/run_tests_low.py -q -n 0 -p no:cacheprovider tests/test_autoswitch.py -k test_name`

## Docs

- **Project instructions and rules:** `CLAUDE.md`
- **Upstream CLI guide:** `README.md`
- **Decisions log (append-only):** `docs/decisions.md`
- **Fleet contract and guide:** `docs/fleet.md`
- **Upstream reconcile runbook:** `workflows/reconcile-upstream.md`
- **Plans:** `docs/plans/` (index note: `docs/plans/README.md`)
- **Cross-project collaborations:** `docs/collaborations/`
- **Session handoffs:** `session-handoffs/` (index note: `session-handoffs/README.md`)

## Where data lives

No secrets or account data live in this repo. Runtime data lives outside the repo (never inspect or print live credential values):

- **Claude Code files** (`src/claude_swap/paths.py`): config home is `$CLAUDE_CONFIG_DIR` or `~/.claude`; credentials file is `<config_home>/.credentials.json`; global config is `<config_home>/.config.json` (legacy) or `~/.claude.json`.
- **Backup root** (`src/claude_swap/paths.py`): `~/.claude-swap-backup/` on Windows and macOS; `$XDG_DATA_HOME/claude-swap/` (default `~/.local/share/claude-swap/`) on Linux/WSL.
- **Files under backup root:** `sequence.json`, `settings.json`, `autoswitch_state.json`, `mappings.json`, `.migrations.json`, `.lock`, `claude-swap.log` (created lazily when logging writes), and `menubar_settings.json` (macOS menu bar).
- **Folders under backup root:**
  - `credentials/` — base64-encoded `.creds-*.enc` files and unclaimed stash (Windows/Linux/WSL; macOS uses Keychain)
  - `configs/` — saved `.claude-config-*.json` backups
  - `sessions/` — isolated `cswap run` profiles
  - `cache/` — `usage.json`, `.usage.lock`, and `update_check.json`
  - `engine-control/` — live engine endpoint files for `cswap engine`
  - `fleet/` — `hosts.json`, `lease.json`, and `alerts.json`
  - `warmup/` — warmup stagger state (`src/claude_swap/warmup.py`)
