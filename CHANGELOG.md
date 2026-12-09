# Changelog

AUROR follows [semantic versioning](https://semver.org). Read this file
before upgrading: it says what changed and what you have to touch.

**How to read a version bump**

| Bump | Means | What you do |
| --- | --- | --- |
| Patch — `1.0.x` | Fixes inside existing components. Contrast, rounding, a broken state. | Nothing. Pull it. |
| Minor — `1.x.0` | New components, new tokens, new modifiers. Nothing existing changes meaning. | Nothing. Pull it, use the new parts when you need them. |
| Major — `x.0.0` | A class, token or component behaves differently than before. | Read the **Breaking** section and change your app. |

A rename, a token whose meaning shifts, or a component that changes its
visual weight (outline becoming solid, light becoming dark) is breaking even
when nothing throws — it silently changes how your screens read.

---

## 1.0.0 — 2026-09-21

First versioned release. Everything below is the starting point, not a change.

### Components

`Button`, `Card`, `Notice`, `TextField` — compiled, importable from the
bundle. Everything else is a CSS pattern in `css/ui.css`.

### Patterns in `css/ui.css`

Header with nav drawer and current-section highlight, floating audio bar,
tags, stacked tables for narrow screens, modal, toast, notice, empty state.

### Behaviour

`js/brand.js`, `js/audio-bar.js`, `js/overlays.js`.

### Themes

Light, dark, and e-ink — white surfaces, black outlines, no shadows, colour
carrying no meaning.

### Type

Space Grotesk for the interface, Space Mono for coordinates, code and
timers. Both self-hosted, SIL OFL.

---

## Unreleased

### Breaking

- **One font: Space Grotesk.** Space Mono is removed (`@font-face` and
  `fonts/SpaceMono-*`). `--auror-mono` is now an alias of `--auror-font`,
  so nothing throws, but text that used it is no longer monospaced. Where
  digits have to line up (times, timers, coordinates, columns of numbers)
  add `font-variant-numeric: var(--auror-num)` (new token,
  `tabular-nums`). Drop any `ui-monospace` or `monospace` of your own.
  `.codeInline` is now weight 600 with a slashed zero.
- **Hover and selection are solid fills.** `.aurorBtn`, `.iconBtn`,
  `.themeToggle`, `.dsNavToggle`, `.iconBtnSm`, nav links, `.aurorChip`,
  stepper and audio-bar buttons now hover to solid amber with ink text
  (`--hover-bg` / `--hover-text`). `aria-current` in the nav is ink with
  light text (`--selected-bg` / `--selected-text`). `.aurorBtn.danger`
  hovers solid red. `.aurorEntry` (task) is filled with its `--c`, no tint.
  If your app has its own hover or selected rows, switch them to these
  tokens; never `-soft`, `-tint` or `color-mix` for a state.
Nothing is renamed and nothing throws, but three things look different
(from Raptor). Check screens that position things around them.
- **Toast stack is bottom-centre on every screen**, not bottom-right.
  Anything you placed to dodge the bottom-right corner can move back.
- **Toast action is amber and bold**, no longer underlined. In e-ink it
  stays white and underlined.
- **Touch targets: 44px on coarse pointers.** Under `@media (pointer:
  coarse)` `.aurorBtn`, `.aurorInput`, `.aurorSelect`, `.iconBtn`,
  `.themeToggle` and `.dsNavToggle` grow to 44px, `.iconBtnSm` to 36px,
  `.aurorChip` to 40px. Mouse layouts are untouched; on phones and
  tablets rows of controls get taller.

### Added
- `js/i18n.js` — the string table the Voice section always documented, now
  real. IT default, EN equal, `data-i18n` / `-placeholder` / `-title`
  resolved on load, choice persisted and shared across open pages.
- `js/number-field.js` + `.inputUnit .stepper` — number inputs get AUROR's
  own step buttons. The native spinner is tiny, hover-only, and lands on top
  of a unit suffix.

- Planning patterns from Raptor, all additive:
  - `--kick` token — darker amber for small uppercase labels (light
    `#a86b00`, dark `#f5a000`, e-ink black) and `.aurorKicker`
    (`--late`, `--muted`).
  - `.aurorChip` / `.aurorChipRow` — toggle chips with `aria-pressed`,
    `--lg`, `--saved`, `.chipDot`, `.chipX`.
  - `.aurorEntry` — calendar/agenda line: task pill, `--event` square,
    `--alarm` inverse, icon on the left, `--done`, multi-day `.cont`/`.more`.
  - `.dueFlag` (`--soon`, `--late`) — deadline flag, icon plus text.
  - `AurorModal.choose()` + `.modalFoot--choice` — "solo questo / tutta la
    serie / annulla" for recurring items. Returns a Promise.
  - `AurorToast.undo(message, onUndo)` — shorthand for delete-with-undo.
- `pixel/` — pixel icons and mascots of every ranzaWARE app in one place:
  the rule (icons on a 32 grid, mascots 48 wide, 1/8 gap, one colour),
  text sprites, `render.py` (theme-following SVG, light/dark PNG, contact
  sheet, rule check) and `.aurorPixel`. Gallery in the Icons section.
- Mascots of Raptor, Mimus and Quetza at 48, from the apps' own pixels, in the five base poses
  (aspetta, muove, dorme, festeggia, saluta), light and dark GIFs, and
  32-grid icons for Mimus and Quetza. Generators in `pixel/tools/`.

### Fixed

- Dark theme: text on amber (primary buttons) was light grey on amber; it is now ink, `--text-on-accent: #111827`.
- `js/overlays.js` header listed `AurorModal.confirm()`, which never
  existed. Now documents `choose()`.
- Switch thumb travel is a transform instead of a change of `left`. Layout
  offsets round per element, so at fractional device-pixel ratios the 3px
  gap survived on some rows and collapsed on others.
- Settings is fully keyed: every tab, not just General.
