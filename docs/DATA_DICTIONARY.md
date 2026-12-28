# NY state schema v1 (proposal)
All variables country scoped for prototype. Values below are gameplay seeds, not historical estimates.
| Variable | Domain | MAM seed |
|---|---|---|
| ny_schema_version | integer | 1 |
| ny_centralization | 0..100 | 35 |
| ny_tribal_autonomy | 0..100 | 65 |
| ny_israelite_identity | 0..100 | 50 |
| ny_temple_authority | 0..100 | 30 |
| ny_written_law | 0..100 | 10 |
| ny_royal_religious_policy | 0 plural, 1 supreme, 2 exclusive, 3 monotheist | 2 |
| ny_polytheism | share | 60 |
| ny_henotheism | share | 25 |
| ny_monolatry | share | 14 |
| ny_monotheism | share | 1 |
| ny_yaho_cult | index | 70 |
| ny_asherah_cult | index | 50 |
| ny_baal_cult | index | 30 |
| ny_el_cult | index | 40 |
| ny_local_cults | index | 65 |
Theology shares sum to 100. Cult indices independent. Factions later: levites, priests, elders, officials, warriors, prophets, scribes, landholders, merchants; influence and loyalty separate, 0..100. No fixed theology per faction. Initial values subject to balance review.
