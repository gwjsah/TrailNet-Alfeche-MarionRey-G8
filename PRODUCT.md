# Product

<!-- impeccable:product-schema 1 -->

## Platform

web

## Users

- **Riders:** Cebu mountain bikers looking for trail difficulty ratings, current surface/hazard conditions, habal-habal or shuttle transport instructions, and organized group rides.
- **Trail Stewards:** Local trail maintainers and moderators who verify/resolve hazard reports and keep trail specs and status up to date.
- **Administrators:** System operators who manage user roles, trails, and community moderation.

## Product Purpose

TrailNet is a hyperlocal mountain bike trail directory and ride coordination web platform for Cebu. It gives riders reliable trail condition updates, point-to-point commuter/shuttle logistics, community reviews, Steward-verified hazard reporting, and scheduled group rides with RSVP-gated crew chat.

## Positioning

Unlike generic global GPS trackers, TrailNet is built around Cebu's local trail ecosystem—pairing trail technical specs with practical habal-habal/shuttle staging directions, verified hazard status lifecycles (`Pending` → `Verified` / `Resolved` / `Dismissed`), and crew ride coordination.

## Operating Context

- **Pilot Trails:** Magdooc (Talisay City), Ichipan (Minglanilla), and Tayad-Tayad (Busay, Cebu City).
- **Workflows:** Public trail browsing (`/` and `/trails/`), authenticated review and hazard submission, Steward/Admin moderation dashboards, and ride event scheduling with 2-hour advance threshold (BR-08), automatic creator enrollment (BR-09), and Going/Maybe-gated crew chat (BR-10).
- **Deployment:** Django 6.1 + PostgreSQL (Supabase), served via Gunicorn + WhiteNoise on Render.

## Capabilities and Constraints

- **Implemented:** Accounts & role-based dashboards (MOD-01), public Trail Directory & transport guides (MOD-02), Ride Event Scheduling & Crew Chat (MOD-04), Community Reviews & Hazard Reporting (MOD-05), custom 404/500 error pages.
- **Out of Scope / Future Work:** Manual segment timing & leaderboards (MOD-03), offline SQLite/Room guide caching & JWT sync (MOD-06), native Android client, and live GPS/BLE telemetry.

## Evidence on Hand

- Seeded Cebu pilot trails in `trails/management/commands/seed_trails.py` and demo accounts/activity in `trails/management/commands/seed_demo.py`.
- Live database metrics (trail count, reviews, active hazards, upcoming rides) queried directly from PostgreSQL—never fabricate stats or testimonials.

## Product Principles

1. **Real field data first:** Every status, rating, hazard, and ride count comes from the database.
2. **Honest safety signals:** Unverified (`Pending`) hazards are visually distinct from Steward-verified hazards.
3. **Clear role boundaries:** Riders contribute reviews, hazards, and rides; Stewards and Administrators moderate and maintain trail truth.

## Accessibility & Inclusion

WCAG AA contrast on dark surfaces, keyboard-focusable controls (`:focus-visible`), semantic landmarks, and reduced-motion support.
