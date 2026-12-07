---
name: TrailNet
description: Dark-first Cebu mountain biking trail directory, review, and hazard reporting portal.
colors:
  trailhead-emerald: "#34d399"
  trailhead-emerald-hover: "#6ee7b7"
  trailhead-emerald-active: "#10b981"
  emerald-ink: "#022c22"
  obsidian-canvas: "#090b0c"
  obsidian-slate: "#0f1214"
  slate-elevated: "#15191c"
  slate-pressed: "#1d2227"
  hairline-subtle: "#1e2328"
  hairline-default: "#2b323a"
  hairline-strong: "#46505b"
  chalk-primary: "#eef2f5"
  ash-secondary: "#a2acb8"
  steel-muted: "#7f8a96"
  badge-green: "#7bd88f"
  badge-blue: "#5aa2fb"
  badge-black-fill: "#050608"
  signal-amber: "#fbbf24"
  signal-red: "#f87171"
  signal-blue: "#7cb5ff"
  star-gold: "#f5b73d"
typography:
  display:
    fontFamily: "\"Barlow Condensed\", \"Arial Narrow\", \"Impact\", sans-serif"
    fontSize: "clamp(2.4rem, 4.6vw, 3.6rem)"
    fontWeight: 800
    lineHeight: 0.94
    letterSpacing: "0.01em"
  headline:
    fontFamily: "\"Inter\", system-ui, -apple-system, \"Segoe UI\", Roboto, sans-serif"
    fontSize: "clamp(1.85rem, 3.2vw, 2.55rem)"
    fontWeight: 700
    lineHeight: 1.15
    letterSpacing: "-0.025em"
  title:
    fontFamily: "\"Inter\", system-ui, -apple-system, \"Segoe UI\", Roboto, sans-serif"
    fontSize: "1.15rem"
    fontWeight: 700
    lineHeight: 1.15
    letterSpacing: "-0.025em"
  body:
    fontFamily: "\"Inter\", system-ui, -apple-system, \"Segoe UI\", Roboto, sans-serif"
    fontSize: "0.96875rem"
    fontWeight: 400
    lineHeight: 1.5
    letterSpacing: "0em"
  label:
    fontFamily: "\"JetBrains Mono\", ui-monospace, \"Cascadia Mono\", \"SF Mono\", Consolas, monospace"
    fontSize: "0.72rem"
    fontWeight: 600
    lineHeight: 1.2
    letterSpacing: "0.06em"
  stat:
    fontFamily: "\"JetBrains Mono\", ui-monospace, \"Cascadia Mono\", \"SF Mono\", Consolas, monospace"
    fontSize: "clamp(1.45rem, 2.4vw, 1.95rem)"
    fontWeight: 700
    lineHeight: 1.1
    letterSpacing: "-0.03em"
rounded:
  sm: "2px"
  md: "2px"
  lg: "3px"
  pill: "2px"
spacing:
  xs: "0.25rem"
  sm: "0.5rem"
  md: "1rem"
  lg: "1.5rem"
  xl: "2rem"
components:
  button-primary:
    backgroundColor: "{colors.trailhead-emerald}"
    textColor: "{colors.emerald-ink}"
    typography: "{typography.label}"
    rounded: "{rounded.sm}"
    padding: "0.65rem 1.15rem"
  button-primary-hover:
    backgroundColor: "{colors.trailhead-emerald-hover}"
  button-secondary:
    backgroundColor: "{colors.slate-elevated}"
    textColor: "{colors.chalk-primary}"
    typography: "{typography.label}"
    rounded: "{rounded.sm}"
    padding: "0.65rem 1.15rem"
  button-ghost:
    backgroundColor: "transparent"
    textColor: "{colors.ash-secondary}"
    typography: "{typography.label}"
    rounded: "{rounded.sm}"
    padding: "0.65rem 1.15rem"
  card:
    backgroundColor: "{colors.obsidian-slate}"
    textColor: "{colors.chalk-primary}"
    rounded: "{rounded.lg}"
    padding: "1.5rem"
  input:
    backgroundColor: "{colors.obsidian-canvas}"
    textColor: "{colors.chalk-primary}"
    typography: "{typography.body}"
    rounded: "{rounded.sm}"
    padding: "0.65rem 0.85rem"
---

# Design System: TrailNet

## Overview

**Creative North Star: "The Trailhead Signpost"**

TrailNet is a dark-first, utilitarian mountain biking portal for Cebu, Philippines. Designed as the companion and moderation desk for riders and admins, the interface behaves like a rugged trailhead signboard combined with a night-mode bike computer: high-contrast numeric telemetry, unmistakable shape-coded difficulty markers, and scannable status boards with zero decorative fluff.

Surfaces stay dark and calm so the single emerald accent cuts through like a headlight on a dark singletrack. Every interactive element is sharp, tactile, and instrument-grade, favoring crisp 1px hairlines, stepped obsidian grays, and monospaced uppercase controls over soft consumer-app cards or heavy drop shadows.

**Key Characteristics:**
- Dark-first obsidian surfaces stepped by lightness rather than drop shadows
- Single vivid Trailhead Emerald accent reserved for primary actions, active nav, focus rings, and key ratings
- Shape-coded trail difficulty badges (circle, square, diamond, double diamond) where color only reinforces shape
- Monospaced tabular numerals for distances, elevation gain, ratings, and moderation counts
- Sharp technical 2px–3px corners and 1px hairline dividers throughout

## Colors

A disciplined dark neutral ramp anchored by Obsidian Canvas and Obsidian Slate, punctuated by a single vivid emerald accent and isolated semantic signals.

### Primary
- **Trailhead Emerald** (`colors.trailhead-emerald`): Used sparingly for primary CTA fills, active navigation underlines, keyboard focus rings, and positive rating highlights. Paired with deep **Emerald Ink** (`colors.emerald-ink`) on solid buttons for high-contrast WCAG AA legibility.
- **Emerald Hover / Active** (`colors.trailhead-emerald-hover`, `colors.trailhead-emerald-active`): Brightens on hover and deepens on press to give immediate tactile feedback.

### Neutral
- **Obsidian Canvas** (`colors.obsidian-canvas`): Base page background and recessed form inputs.
- **Obsidian Slate** (`colors.obsidian-slate`): Primary card, panel, and topbar surface—one lightness step above the canvas.
- **Slate Elevated / Pressed** (`colors.slate-elevated`, `colors.slate-pressed`): Secondary buttons, hovered feed rows, dropdown menus, and active press states.
- **Hairline Subtle / Default / Strong** (`colors.hairline-subtle`, `colors.hairline-default`, `colors.hairline-strong`): 1px structural dividers, card borders, and hover border shifts.
- **Chalk Primary / Ash Secondary / Steel Muted** (`colors.chalk-primary`, `colors.ash-secondary`, `colors.steel-muted`): Text hierarchy calibrated for at least 5.0:1 contrast on dark surfaces.

### Semantic & Difficulty Signals
- **Difficulty Badges** (`colors.badge-green`, `colors.badge-blue`, `colors.badge-black-fill`): Restricted strictly to difficulty shape icons so trail ratings never clash with brand emerald.
- **Status & Moderation** (`colors.signal-amber`, `colors.signal-red`, `colors.signal-blue`, `colors.star-gold`): Used exclusively for Maintenance warnings, Temporarily Closed / danger states, informational toasts, and star ratings.

**The Headlight Rule.** Trailhead Emerald appears only on primary actions, active navigation, focus rings, and highlighted stats. Never flood whole cards or backgrounds with green.

**The Shape-First Rule.** Difficulty badges and status chips always pair an icon or geometric shape with a text label; color only reinforces meaning.

## Typography

**Display Font:** Barlow Condensed (fallback: Arial Narrow, Impact, sans-serif)
**Body Font:** Inter (fallback: system-ui, -apple-system, Segoe UI, Roboto, sans-serif)
**Label / Telemetry Font:** JetBrains Mono (fallback: ui-monospace, Cascadia Mono, SF Mono, Consolas, monospace)

**Character:** Condensed uppercase display headlines bring trailhead-signboard authority, Inter keeps long transport guides and reviews effortless to read, and JetBrains Mono turns every distance, climb, and button label into a crisp bike-computer readout.

### Hierarchy
- **Display** (800, `clamp(2.4rem, 4.6vw, 3.6rem)`, line-height `0.94`, uppercase): Auth brand hero headlines.
- **Headline** (700, `clamp(1.85rem, 3.2vw, 2.55rem)`, line-height `1.15`, tracking `-0.025em`): Page titles.
- **Title** (700, `1.15rem`, line-height `1.15`, tracking `-0.025em`): Card and section headings.
- **Body** (400, `0.96875rem`, line-height `1.5`, max measure `68ch`): Trail transport guides, review text, and hazard descriptions.
- **Label** (600, `0.72rem`, uppercase, tracking `0.06em`–`0.08em`, monospace): Form labels, stat labels, buttons, and filter chips.
- **Stat** (700, `clamp(1.45rem, 2.4vw, 1.95rem)`, line-height `1.1`, tabular monospace): Trail distances, elevation gains, and average ratings.

**The Telemetry Numeral Rule.** Every numeric stat (km, meters, ratings, counts) uses monospaced tabular figures (`tabular-nums`) so columns and readouts never jitter.

## Layout

Centered `1180px` max-width shell (`640px` narrow shell for focused forms and confirmation views) on a 4px spacing rhythm (`0.25rem` to `2.5rem`).
- **Desktop (`> 900px`):** Two-column dashboard (`Trail Status | Recent Activity`), two-column trail detail (`Guide + Reviews + Hazards | 320px Rating Summary`), and responsive auto-fill trail directory grid (`minmax(290px, 1fr)`).
- **Mobile (`<= 767px`):** Sticky topbar collapses nav links and search into a toggleable drawer, paired with a fixed bottom 3-tab bar (`Home`, `Trails`, `You`) and `5.5rem` bottom shell clearance.

## Elevation & Depth

TrailNet uses **tonal surface stepping and 1px hairlines** rather than drop shadows. Cards sit flat on the canvas (`surface-1` over `surface-0`) with `1px solid` borders (`border-subtle`).

### Shadow Vocabulary
- **Floating Layer** (`box-shadow: 0 16px 40px rgba(0, 0, 0, 0.65)`): Applied exclusively to floating overlays—profile dropdown menus and the delete confirmation modal.

**The Flat-By-Default Rule.** Resting cards, list rows, and buttons never carry drop shadows. Depth is communicated by stepping surface lightness (`#090b0c` -> `#0f1214` -> `#15191c` -> `#1d2227`) and border contrast.

## Shapes

Sharp, technical geometry with minimal corner rounding (`2px` on buttons, inputs, tags, and chips; `3px` on cards) to evoke machined bike hardware and trail signage.
- **Divided Lists:** Feed items, hazard rows, and trail board entries stack inside flush containers separated by `1px solid` horizontal hairlines rather than nested cards.
- **Trail Difficulty Geometry:** Circle (`Green`), square (`Blue`), single diamond (`Black Diamond`), and paired diamonds (`Double Black`).

## Components

Components are sharp, tactile, and instrument-grade: compact uppercase mono controls, crisp 1px borders, and zero ornamental blur.

### Buttons
- **Shape:** Rectangular technical profile (`2px` radius), uppercase JetBrains Mono (`0.72rem`, `600` weight, `0.07em` tracking).
- **Primary:** Trailhead Emerald fill (`#34d399`) with Emerald Ink text (`#022c22`), padding `0.65rem 1.15rem`.
- **Hover / Focus:** Shifts to `#6ee7b7` on hover, depresses `1px` on active, and shows a `2px` `#6ee7b7` outline offset `2px` on `:focus-visible`.
- **Secondary / Ghost / Danger:** Secondary uses Slate Elevated (`#15191c`) with `#2b323a` border; Ghost is transparent with `#1e2328` border; Danger uses translucent red tint (`rgba(248, 113, 113, 0.11)`) with `#f87171` text.

### Chips & Badges
- **Difficulty Badges:** `2px` pill/tag border (`#2b323a`) on `#15191c` with a 12px geometric SVG shape (`circle`, `square`, `diamond`, `double`).
- **Status Chips:** Icon + label (`check` for Open, `wrench` for Maintenance, `x` for Temporarily Closed).
- **Filter Chips:** `2px` radius tags in `#15191c`; active filter chip switches to Trailhead Emerald fill with Emerald Ink text.

### Cards / Containers
- **Corner Style:** `3px` radius.
- **Background:** Obsidian Slate (`#0f1214`).
- **Shadow Strategy:** None at rest; trail cards lift `-2px` on hover and step up to `#15191c` with `#46505b` border.
- **Border:** `1px solid #1e2328`.
- **Internal Padding:** `1.5rem` (or `0` flush for divided row lists).

### Inputs / Fields
- **Style:** `1px solid #2b323a` border, Obsidian Canvas (`#090b0c`) background, `2px` radius, `0.65rem 0.85rem` padding, preceded by an uppercase mono label.
- **Focus:** Border shifts to `#34d399` with a `2px` `rgba(52, 211, 153, 0.11)` outer ring.
- **Error:** Border shifts to `#f87171` with monospace error list below.

### Navigation
- **Desktop:** Sticky `60px` topbar (`#0f1214`, `1px` bottom hairline) with emerald brand mark, active bottom-bordered nav links, pill-padded search input, and profile dropdown menu.
- **Mobile:** Hamburger drawer + fixed bottom 3-tab bar (`Home`, `Trails`, `You`).

## Do's and Don'ts

### Do:
- **Do** use Trailhead Emerald (`#34d399`) sparingly for primary CTAs, active nav states, focus rings, and key ratings.
- **Do** pair every difficulty badge and status chip with its geometric shape or SVG icon and explicit text label.
- **Do** use `tabular-nums` monospace (`JetBrains Mono`) for all trail distances, elevation gains, counts, and timestamps.
- **Do** keep cards flat on `#0f1214` with `1px` hairline borders and divide list items with `1px` rules instead of nesting cards.

### Don't:
- **Don't** use large rounded corners (`8px`–`16px`+) or heavy drop shadows on resting cards.
- **Don't** convey trail difficulty, hazard trust, or status through color alone.
- **Don't** use inline `style="..."` attributes, `!important`, or external UI frameworks.
- **Don't** show `Dismissed` or `Resolved` hazards on the public Trail Status board, or imply that a hazard report closes a trail without Admin action.
