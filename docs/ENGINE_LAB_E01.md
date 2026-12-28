# E01 — native alliance effect
Branch ny-engine-lab only. Source: Codex audit ENGINE_CAPABILITIES / diplomacy excerpt (vanilla common/missions/02_egypt_mission_3_empire.txt line 675: add_alliance = c:CAR). Adapted target MAN. This is a hypothesis, not a runtime confirmation. No automatic hooks or changes to setup.
1. Fresh Judah MAM, pause, verify Samaria MAN exists, both independent, at peace, not allied. If not, stop.
2. Run event ny_lab_alliance.1. Cancel first; verify no change.
3. Repeat and select Attempt alliance with Samaria.
4. Inspect diplomacy of both countries; verify reciprocal alliance and independence, no territorial changes. Record screenshot.
5. Save/reload, inspect again. Check error.log for ny_lab_alliance and add_alliance. Compare with baseline.
6. Optional separate disposable save: observe defensive and offensive calls to arms; do not infer participation from alliance alone.
PASS only if reciprocal alliance persists and no new relevant errors. No scripted PASS label: diplomatic state is verified manually. This does not implement confederation, consent, AI or judge authority.
