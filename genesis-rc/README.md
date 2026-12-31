# Nachalat Yahweh – Genesis 1.0 RC

Test branch for Imperator Rome 2.0.5. Use only this subdirectory as an incremental installer. The repository root contains the older ny-core project.

Requires Python 3.10+, the local NY_Tribes_preview build from Genesis 1.0A, Bronze Age Reborn 2.7 (2448788091), Better UI (1845165876) and the original game. The installer reconstructs only the test overlay using local source files and verifies SHA-256 before writing. No external downloads. A different build of any input can fail verification.

From the directory containing NY_Tribes_preview, run the following command using the actual path to install.py.

    python path/to/genesis-rc/install.py --base NY_Tribes_preview --check
    python path/to/genesis-rc/install.py --base NY_Tribes_preview

Use --steam for a non-default steamapps directory and --dest for a different Imperator mod directory. Close the launcher first. Use a separate playset in order Better UI, Bronze Age Reborn, Nachalat Yahweh - Genesis 1.0 RC. Start a new game. Restore by switching back to the old playset. Do not mix NY versions.

Campaign 1693–2600 YFF (1207–300 BCE). Experimental political model, 12 protected tribes, 130 scripted characters. No claim of historical accuracy for independent minor polities. Known issues include inherited TAG_LIMIT assertions, unresolved GUI warnings, early AI office turnover and incomplete interactive welcome-event verification. A separate long simulation concerns the preceding RC build. Do not merge to main without review.

## Muse RC and World Forge

Keep the existing JSON layers unchanged. The final genesis_zz_codex.json applies checked deltas over earlier layers (PREV) and uses project DDS files under gfx/interface (ART). The start screen comes from the local NY base. After JSON layers, sync_rc.py restores original Muse art, covers loading slots 0–10 and normalizes character IDs in 000_ny_genesis.txt. Install into a clean target. Never mix with the old setup/characters/ny_genesis.txt. Start a new campaign.

Copy world-forge/tools over GenesisBG/tools in an existing developer checkout and run world_forge/buildBG.ps1 with the original build dependencies and cache. This is a source overlay, not a standalone distribution. Select Genesis RC 1207 BCE. The 1207–1201 preview uses the 1200 name pool. Seti II's age and court relationships still require review.
