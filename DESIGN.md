# DESIGN.md — Deharbe's *Complete Catechism* Design System

Canonical visual, interaction, accessibility, and technical-illustration specification for **`dmic7995/Deharbe-Catechism`**, adapted from `dmic7995/Cursus` and codified via `impeccable`, `apple-design`, and `anatomy`.

---

## 1. Visual Identity

**House Style:** *Rubricated Liturgical Printing* (pre-1955 Catholic Scholastic press aesthetic).

| Role | Light Mode (Parchment) | Dark Mode (Candlelit Vellum) | Usage |
| :--- | :--- | :--- | :--- |
| `--bg` | `#f7f0de` | `#15110d` | Page ground |
| `--panel` | `#fbf7ed` | `#1e1812` | Cards, drawers, primary surfaces |
| `--tint` | `#f0e6cf` | `#272017` | Recessed controls, application blocks |
| `--ink` | `#22190f` | `#efe6d5` | Primary body text & headings |
| `--mute` | `#6b5d4e` | `#afa08b` | Secondary metadata & labels |
| `--line` | `#d9cbae` | `#3e3226` | Hairline rules & card insets |
| `--rubric` | `#a11a1e` | `#e05a5d` | Primary accent, active controls |
| `--gilt` | `#866a2a` | `#d4ae5a` | Secondary highlight, in-progress state |
| `--water` | `#1e5c6b` | `#69b6c2` | "Studied / Taught" progress state |
| `--done` | `#2b633c` | `#6eb884` | "Mastered" progress state |

### Typography
- **Display (`--fraktur`):** `"UnifrakturMaguntia", "EB Garamond", Georgia, serif` — masthead `h1` only.
- **Body (`--serif`):** `"EB Garamond", "Iowan Old Style", Georgia, serif` — `65–75ch` reading measure, `1.62` line-height.
- **UI Controls (`--sans`):** `"IBM Plex Sans", system-ui, -apple-system, sans-serif` — buttons, tabs, badges, tabular numerals.

---

## 2. Surface Modes (`impeccable`)

- **Operate:** Curriculum & Lesson-Plan Management Board — scanability, collapsible unit cards, 4-state progress meters, bulk actions with inline Undo toast.
- **Read:** Catechism Reader & Examination — `65–75ch` measure, clear Q&A / Explanation / Application / Examination hierarchy.
- **Experience:** *Catechetical Triplex Indexer* (`assets/anatomy/catechetical-triplex-plate.html`) — solid-filled isometric SVG instrument in four-tone shading, synced to Light/Dark theme.

---

## 3. Apple HIG Craft & Accessibility (`apple-design`)

- Minimum `44×44px` hit targets on `@media (pointer: coarse)` with `touch-action: manipulation`.
- `font-size: 16px` on inputs/selects on coarse pointers to prevent iOS auto-zoom.
- Crisp `:focus-visible` outlines (`2px solid var(--rubric)`).
- Hover-only visual shifts gated behind `@media (hover: hover)`.
- Respects `env(safe-area-inset-*)`, `prefers-reduced-motion`, and `prefers-reduced-transparency`.
