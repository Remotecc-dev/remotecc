# SECURITY — Threat Model (RemoteCC)

Architectural threat model for the open-source RemoteCC bridge (`bridge/`), web client (`web/`), and blind relay (`relay/`). For vulnerability disclosure instructions, see [`../SECURITY.md`](../SECURITY.md). For frozen wire identifiers relied upon by installed clients, see [`PROTOCOL.md`](PROTOCOL.md).

## 1. Architecture & trust boundaries
- **Host computer (`bridge/`, `~/.remotecc`):** Trust root. Stores pairing identity, allowed device tokens, local SQLite store, artifacts, media, and encrypted secrets; executes coding agents (`claude`, `codex`, `agy`) under the user's chosen access mode (`Standard` or `Full`).
- **Client (`web/` or companion app):** Holds a per-device X25519 key pair (optionally locked with a user PIN via PBKDF2 + AES-GCM in the browser) and verifies pairing with a 4-digit check code.
- **Blind relay (`relay/src/relay.js`):** Untrusted for message confidentiality. Cloudflare Worker + Durable Object forwarding ciphertext frames, checking token hashes, enforcing abuse caps, and relaying fixed-text APNs notifications.
- **Direct path (LAN / Tailscale):** Direct WebSocket to the bridge using a per-connection derived key (`HKDF` info `clo2-lan`).
- **Release distribution:** Static files + `MANIFEST.json` / `MANIFEST.sig` verified against the embedded Ed25519 release public key (`ClDHkat2E/DjMTt0HZuMFSdOItSIwnQA7WBf/ssB7YQ=`).

## 2. Assets that matter
- Host execution authority (preventing unpaired or revoked devices from running agent turns or bridge ops).
- Confidentiality and integrity of end-to-end encrypted traffic (prompts, transcripts, files, artifacts, secrets).
- Secrets stored on the host (never exposed in plaintext outside the host vault, never written to logs/replies/transcripts).
- Integrity and monotonic version ordering of bridge auto-updates (`seq` rollback protection + Ed25519 signature + per-file SHA-256).
- Localhost control API safety (`127.0.0.1` Host validation, CORS/origin checks, CSRF protection).

## 3. In-scope threats (MUST protect)
- **Unauthorized pairing or access:** Pairing without owner confirmation, bypassed 4-digit check code, revoked device tokens remaining accepted, or unauthenticated relay room takeover.
- **Cryptographic / transport flaws:** Weak or reused keys, tampering accepted by AES-GCM, downgraded HKDF derivation, cross-client interop mismatches, or sensitive content leaking into relay logs/APNs alerts.
- **Supply-chain / updater bypass:** Accepting unsigned manifests, mismatched SHA-256 hashes, path traversal in manifest filenames (`NAME` regex), invalid pip specs, or rolling back to a lower `seq`.
- **Local web / control-page attacks:** DNS rebinding (non-localhost `Host` headers), unauthorized cross-origin reads of `/api/localpair`, or serving bridge source files outside `web-*` assets.
- **Injection & unsafe client payloads:** Malicious CSS/SVG/event handlers in custom themes (`bridge/themes.py` must sanitize), path traversal in `bundle.get` / file uploads / media ops, or secret exfiltration through transcripts.
- **Relay abuse:** Exceeding per-room message/byte/socket/APNs rate limits (`ROOM_BYTES_PER_MIN`, `ROOM_MSGS_PER_MIN`, `MAX_FRAME`, `MAX_DEVICE_SOCKETS`, `PUSH_PER_HOUR`).

## 4. Explicitly out-of-scope
Documented so contributors and automated reviewers focus on real boundaries rather than over-engineering non-threats:
- **Actions taken by a coding agent within owner-granted permissions:** e.g., file edits or shell commands run when the owner selects **Standard** or **Full access**.
- **Already-compromised host computer or already-compromised paired device:** OS-level malware or an attacker who controls the owner's unlocked browser/phone.
- **Traffic metadata visible to the relay:** ciphertext frame sizes, timing, IP addresses, and room online presence are inherent to a blind WebSocket relay.
- **Data retention by upstream LLM providers:** once the host forwards a prompt to the coding agent's configured provider.
- **Third-party website/CDN behavior inside user-requested HTML artifacts** (artifacts are intentionally sandboxed in iframes / webviews and may run inline scripts requested by the user).

## 5. Verification & disclosure
- Run `.agents/skills/verify/SKILL.md` (including crypto interop tests and `localweb.py`) before merging security-sensitive changes.
- Verify published releases match source via `./verify-release.sh`.
- Report vulnerabilities privately to **support@remotecc.dev** — do not open public issues for security bugs.
