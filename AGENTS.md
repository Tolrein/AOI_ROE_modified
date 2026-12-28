# Nachalat Yahweh — agent instructions
Work on ny-core, not main. Preserve upstream behavior outside explicitly scoped changes. Read docs/DESIGN_BIBLE.md before implementation.
Use ny_ prefixes for new script identifiers. Keep research evidence separate from gameplay balance. Distinguish archaeology, biblical tradition, scholarly reconstruction and alternative history.
First milestone: idempotent country initialization and a small Judah (MAM) prototype using the existing start date. Do not change map geometry, calendar, religion IDs or upstream startup hooks until audited.
Use existing Imperator script patterns as evidence; do not invent engine APIs. Document unverified scopes and GUI capabilities. Keep changes small, reviewable and reversible. Add English and Polish localization where supported.
Theology shares sum to 100; cult practice indices are independent. Factions are interest groups, not fixed theological parties. Preserve succession without excessive dynasty micromanagement.
Validate references, localization, variable bounds, save/load behavior and AI. Static checks do not replace in-game testing. Never claim runtime tests passed without evidence.
Before distribution verify upstream licensing. Do not merge to main without review.
