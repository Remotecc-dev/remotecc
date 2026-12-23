# DESIGN — RemoteCC Web

Design conventions for the RemoteCC web client (`web/public/styles.css`, `index.html`, `theme.js`). Keep the interface calm, editorial, readable for long technical replies, and responsive on both desktop and mobile browsers.

## 1. Visual tone & appearance modes
- **Tone:** Warm paper canvas with a clay terracotta accent (`#D97757`), pairing serif typography for assistant prose and branding with a clean sans-serif UI shell and monospace code blocks.
- **Themes:** `System`, `Light`, and `Dark` (`:root[data-dark="1"]`, applied before first paint via `theme.js` to avoid flashing). User-created custom themes (`bridge/themes.py`) override tokens and may add validated gradients, glyph patterns, particles, raster wallpapers, looping video, or HTML/Three.js scenes.

## 2. Design tokens (`web/public/styles.css`)
| Token | Light | Dark | Role |
|---|---|---|---|
| `--bg` | `#F5F4EE` | `#262624` | Primary page & sidebar canvas |
| `--surface` | `#FFFFFF` | `#30302E` | Cards, menus, form controls |
| `--bubble` | `#EAE7DE` | `#3A3A37` | User message bubble, hover/active list item |
| `--border` | `#DEDBD1` | `#45443F` | Hairline dividers and button outlines |
| `--text` | `#1F1E1D` | `#EDECE7` | Primary body text |
| `--muted` | `#73726C` | `#A6A49C` | Secondary metadata, timestamps, hints |
| `--accent` | `#D97757` | `#D97757` | Primary CTA, active states, live activity |
| `--code` | `#F0EEE6` | `#1F1F1D` | Inline code and fenced code block backgrounds |

- **Typography:**
  - `--serif`: `"Source Serif 4", "Noto Serif", Georgia, serif` (assistant responses, brand titles, headings).
  - `--sans`: `"Be Vietnam Pro", -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif` (UI chrome, controls, lists).
  - `--mono`: `ui-monospace, "SF Mono", Menlo, monospace` (code, paths, diffs).
- **Vietnamese diacritics:** Keep web font stacks intact so stacked diacritics render cleanly across macOS, Linux, and mobile browsers.

## 3. Layout & responsive conventions
- **Desktop:** Persistent `290px` sidebar + flexible main chat pane with centered reading measure (`max-width: 760px`).
- **Mobile & safe areas:** Respect `env(safe-area-inset-top)` / `env(safe-area-inset-bottom)` on login and composer chrome; collapsible navigation drawer; touch-friendly `>= 34px` icon targets.
- **Required states:** Connecting/online/offline indicators, streaming/active turn spinner, queued/Soft-Steer status, empty session list, and clear pairing/error/PIN-lock feedback.
- **Localization:** Source `index.html` is English; UI strings map through `web/public/i18n.js`, and marketing/docs pages build from `web/pages/*.md` via `python3 web/pages/build.py`.

## 4. What to avoid
- Do not allow custom theme CSS/SVG/HTML inputs to bypass `bridge/themes.py` sanitization or block interactive controls.
- Do not hardcode light-only colors on new surfaces — always reference CSS custom properties so Dark mode and custom themes stay legible.
- Avoid heavy animations that obscure reading flow or ignore reduced-motion expectations.
