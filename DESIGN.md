---
name: TrailNet
description: Technical precision dark-first UI for Cebu mountain bike trail intelligence and ride coordination.
colors:
  primary: "#34d399"
  primary-hover: "#6ee7b7"
  primary-on: "#022c22"
  surface-0: "#090b0c"
  surface-1: "#0f1214"
  surface-2: "#15191c"
  surface-3: "#1d2227"
  border-subtle: "#1e2328"
  border-default: "#2b323a"
  border-strong: "#46505b"
  text-primary: "#eef2f5"
  text-secondary: "#a2acb8"
  text-muted: "#7f8a96"
  warn: "#fbbf24"
  danger: "#f87171"
typography:
  display:
    fontFamily: "Barlow Condensed, Arial Narrow, sans-serif"
    fontSize: "2.4rem"
    fontWeight: 800
    lineHeight: 0.98
    letterSpacing: "0.015em"
  body:
    fontFamily: "Inter, system-ui, sans-serif"
    fontSize: "0.96875rem"
    fontWeight: 400
    lineHeight: 1.55
    letterSpacing: "0em"
  mono:
    fontFamily: "JetBrains Mono, ui-monospace, monospace"
    fontSize: "0.75rem"
    fontWeight: 600
    lineHeight: 1.2
    letterSpacing: "0.08em"
rounded:
  sm: "2px"
  md: "2px"
  lg: "3px"
spacing:
  sm: "0.5rem"
  md: "1rem"
  lg: "1.5rem"
  xl: "2rem"
components:
  button-primary:
    backgroundColor: "{colors.primary}"
    textColor: "{colors.primary-on}"
    rounded: "{rounded.sm}"
    padding: "0.65rem 1.15rem"
  button-secondary:
    backgroundColor: "{colors.surface-2}"
    textColor: "{colors.text-primary}"
    rounded: "{rounded.sm}"
    padding: "0.65rem 1.15rem"
  card:
    backgroundColor: "{colors.surface-1}"
    textColor: "{colors.text-primary}"
    rounded: "{rounded.lg}"
    padding: "1.5rem"
---

# Design System

## Overview

TrailNet uses a **Technical Precision Instrument** aesthetic: obsidian dark surfaces stepped with crisp `1px` hairline borders, sharp `2px–3px` corners, condensed uppercase display headings, and monospaced telemetry labels. TrailNet's emerald green (`#34d399`) serves as the high-contrast primary action and active-state headlight.

## Colors

- **Canvas & Surfaces:** `#090b0c` (`--surface-0`), `#0f1214` (`--surface-1`), `#15191c` (`--surface-2`), `#1d2227` (`--surface-3`).
- **Hairlines:** `#1e2328` (`--border-subtle`), `#2b323a` (`--border-default`), `#46505b` (`--border-strong`).
- **Accent:** `#34d399` (`--accent`) with `#022c22` (`--accent-on`) text for WCAG AA contrast.

## Typography

- **Display (`--font-display`):** `Barlow Condensed` (700/800, uppercase) for page titles, hero headlines, and trail/event card titles.
- **Body (`--font-sans`):** `Inter` (400–700) for prose, transport guides, reviews, and chat messages.
- **Telemetry & Controls (`--font-mono`):** `JetBrains Mono` (400–700, `tabular-nums`) for nav links, buttons, chips, badges, form labels, and stat readouts.

## Layout

- Max container width `1200px` (`.shell`), narrow form container `640px` (`.shell--narrow`).
- Directory grids (`.trail-grid`) use `gap: 1px` on `--border-subtle` background for architectural hairline cells.
- Stat strips (`.stats--ruled`) use top/bottom hairlines with vertical column dividers on desktop.

## Elevation & Depth

Depth comes from surface lightness steps and `1px` borders, not drop shadows. Only floating layers (`.menu__panel`, `.modal`) use `--shadow-float`.

## Shapes

Sharp rectangular geometry (`--radius-sm: 2px`, `--radius-lg: 3px`) across buttons, inputs, badges, chips, avatars, and cards.

## Components

- `.topbar` + mobile `.drawer` + fixed mobile `.tabbar`.
- `.btn` (`--primary`, `--secondary`, `--ghost`, `--danger`, `--sm`, `--block`).
- `.filterbar` + `.filterbar__row` + `.filterbar__chips`.
- `.card`, `.card--flush`, `.rows`, `.tabs`, `.diff`, `.status`, `.hazard-tag`.

## Do's and Don'ts

- **Do** reuse existing token variables and BEM classes (`.filterbar`, `.stats--ruled`, `.trail-grid`, `.form-head`).
- **Don't** invent one-off inline styles, heavy rounded pills, or unbacked fake telemetry numbers.
