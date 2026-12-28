# NY Shofetim
Experimental branch derived from ny-core. Do not merge until core smoke tests and module tests pass. No automatic hooks or changes to existing countries yet.
## Gameplay
Any Israelite tribe can establish a judgeship after population, mobilization and ruler achievement thresholds. Confederates retain land and leaders. End mandate on death or replacement; retain direct external conquests, treasury, civilization and bilateral integration progress. Resolve active wars safely. Rival judges possible. Do not treat all synaic cultures as Israelite. Native POP integration, conversion, migration and occupation are foundations; audit raid and captive effects before adding rewards. No duplicated occupation rewards.
## Implementation gates
1. Verify custom tribal government loads and changes correctly.
2. Verify custom subject type creation and release; allow is intentionally disabled pending eligibility and lifecycle tests.
3. Test ruler change, including death during war, save/load, annexation and repeated cleanup.
4. Add achievement tracking from existing battle hooks with deduplication; add decisions and AI.
5. Add bilateral integration, external raids, regional AI and later unification.
No map/calendar changes yet. Test existing MAM and MAN as proxies, not exclusive playable factions.
## Graphics gate
Each mechanic needs localized labels, readable icon and tooltip, and event art where relevant. See SHOFETIM_ART.md. No binary art or GUI is installed yet.
