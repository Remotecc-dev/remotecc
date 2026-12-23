# PRODUCT — RemoteCC

## 1. Product & target users
- **One-line description:** Open-source remote control for local coding agents (Claude Code, Codex CLI, and Gemini via `agy`) driven from any modern browser or companion iPhone/iPad/Mac app.
- **License & distribution:** Apache-2.0 (`Remotecc-dev/remotecc`); web app hosted at `https://remotecc.dev` or served locally by the bridge at `http://127.0.0.1:7791`; companion iOS/iPadOS/Mac app on the App Store.
- **Target users:** Developers who run CLI coding agents on their own workstation (macOS, Linux, or Windows WSL2) and want to monitor, answer, steer, and share files from a phone, tablet, or second laptop without creating a cloud account.

## 2. Core value & primary flows
1. **Zero-account pairing:** Install the bridge (`install.sh`), scan a QR code / paste a pairing link (or auto-pair locally on the same computer), and confirm with a 4-digit check code on the host machine.
2. **Live multi-agent sessions:** Browse, search, pin, start, and resume sessions across Claude Code, Codex CLI, and Gemini (`agy`); switch models mid-session; send queued messages or **Soft-Steer** instructions while a turn is running; spin up side questions (`/btw`) and child branches.
3. **Host visibility & tooling:** Track plan usage limits, per-session token/cost metrics, RAM/CPU temperature/free disk, file uploads/media previews, interactive HTML artifacts, and host-stored secrets encrypted in transit.
4. **Private & verifiable delivery:** End-to-end encryption (X25519 + HKDF-SHA256 + AES-256-GCM) over a blind relay or direct LAN/Tailscale path, plus Ed25519-signed auto-updates verifiable with `./verify-release.sh`.

## 3. Non-goals
- No hosted user accounts, cloud databases, or cloud message storage (sessions and files stay on the user's computer under `~/.remotecc` and the agent CLI's local directory).
- No paywall gating of bridge, relay, or web features — all core functionality is free and open source.
- No breaking renames of wire identifiers documented in `docs/PROTOCOL.md` without coordinated client releases.

## 4. Success metrics (KPIs)
- End-to-end pairing and round-trip encryption interop pass across Python bridge, WebCrypto, and Swift CryptoKit.
- High reliability across network transitions (direct LAN/Tailscale fallback to blind relay without losing in-flight requests).
- Verifiable reproducible releases (`./verify-release.sh` passes byte-for-byte SHA-256 + Ed25519 signature check).
- Fast, readable mobile and desktop web UX with minimal payload overhead (raw-DEFLATE frames + `ifNoneMatch` 304 polls).
