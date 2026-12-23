---
name: verify
description: Public verification playbook for RemoteCC (bridge syntax and tests, relay syntax check, web tests, static docs build, and optional release integrity check).
---

# Verify — RemoteCC

Run from the repository root after meaningful changes and before opening a pull request or cutting a release.

## 1. Bridge syntax & config checks
```bash
PY="${PY:-python3}"
for f in bridge/*.py bridge/remotecc-resume; do
  "$PY" -m py_compile "$f"
done
for f in bridge/*.sh; do
  bash -n "$f"
done
"$PY" -c "import json; json.load(open('bridge/appconfig.json'))"
echo "BRIDGE SYNTAX OK"
```
(When running against a dedicated bridge virtualenv with `cryptography`, `websockets`, and `segno`, pass `PY=/path/to/venv/bin/python`.)

## 2. Relay syntax check
```bash
node --check relay/src/relay.js
```

## 3. Web unit tests & JS syntax check
```bash
# Runs WebCrypto/format tests; Python bridge interop tests run automatically when bridge/ is present and PY has `cryptography`.
cd web && npm test
# Equivalent with an explicit Python interpreter:
# cd web && PY=/path/to/venv/bin/python node --test test/*.test.mjs
```
Optional quick syntax check for Worker/public scripts:
```bash
node --check web/src/worker.js
for f in web/public/*.js; do node --check "$f"; done
```

## 4. Bridge unit tests
Offline / local-only tests (no live relay or external agent CLI required):
```bash
python3 bridge/tests/localweb.py
```
`themes.py` pure validation checks (requires `cryptography`/`websockets` importable via `harness.py`, or run inside the bridge venv):
```bash
PY="${PY:-python3}"
"$PY" bridge/tests/themes.py
```
Full integration suites in `bridge/tests/` (such as `appconfig.py`, `edge_cases.py`, `files.py`, `turns.py`, `update.py`, `lan.py`, `changes.py`, `pairing_easy.py`, `codex.py`, `agy.py`) spawn an isolated throwaway bridge using `REMOTECC_DIR` + `link_tools: False` and connect over the configured relay or local agent CLIs. Run the suites matching the area you changed:
```bash
PY="${PY:-python3}"
"$PY" bridge/tests/appconfig.py
"$PY" bridge/tests/edge_cases.py
```
Always ensure test bridges do not modify real user wrappers or leave temporary processes running.

## 5. Web pages build check
```bash
python3 web/pages/build.py
git diff --stat web/public/
```
Verify that generated HTML/Markdown pages, `web/public/sitemap.xml`, and `web/public/llms.txt` build without errors and only expected files change.

## 6. Protocol compatibility & release integrity (when relevant)
- If touching `bridge/tunnel.py`, `bridge/localstore.py`, `bridge/remotecc_tools.py`, `relay/src/relay.js`, or web crypto (`web/public/tunnel.js`, `web/public/fs.js`), verify every identifier listed in `docs/PROTOCOL.md` remains unchanged.
- To verify a published signed release matches `bridge/` byte-for-byte (requires network access):
  ```bash
  ./verify-release.sh
  ```

## 7. Visual / KPI checks (when changing UI or performance)
- **UI changes:** open the local web app (`http://127.0.0.1:7791` or static preview) in desktop and mobile viewports across Light and Dark themes; verify contrast, overflow, Safe Area insets, and loading/error/offline states.
- **Performance / size changes:** capture a baseline metric (e.g., frame compression ratio, round-trip latency, asset size, test runtime), apply the change, re-run verification, and record before/after numbers.
