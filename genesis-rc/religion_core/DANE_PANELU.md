# Dane religii dla panelu (kontrakt core → UI)

Gałąź: `ny-claude-religion-core`. Właściciel: core. Panel tylko czyta te dane, a reformę uruchamia przez gotowe scripted GUI. Zmiana nazwy wymaga zmiany tego pliku.

## Zmienne państwa

Ustawiane dla każdego państwa z `ny_rel_tribe = yes`. Ten warunek obejmuje teraz każde państwo religii `ny_yahweh`, także po buncie, nie tylko N01–N12. Brak zmiennej = kreska, zero = prawdziwe 0. Przy starcie z -play dane pojawiają się po pierwszym miesiącu (od 1693.2.2).

| Zmienna | Typ | Znaczenie |
|---|---|---|
| `ny_rel_stage` | 1–4 | Politeizm, Jahwizm, Monolatria, Judaizm |
| `ny_rel_high_priest` | postać | Urzędujący arcykapłan. Brak zmiennej = wakat. Nowy od razu, wakat najpóźniej po miesiącu |
| `ny_rel_fidelity` | 0–100 | Wierność przymierzu |
| `ny_rel_cult_centralization` | 0–100 | Centralizacja kultu |
| `ny_rel_stage_progress` | 0–100 | Jak blisko są warunki reformy. Brak w etapie IV |
| `ny_rel_reform_id` | 1 | Trwa Odnowienie przymierza. Brak zmiennej = brak reformy |
| `ny_rel_reform_progress` | 0–100 | Postęp trwającej reformy. Brak zmiennej = brak reformy |
| `ny_rel_share_el`, `ny_rel_share_yahweh`, `ny_rel_share_mixed`, `ny_rel_share_local` | 0–100 | Udziały wierzeń, suma 100 |
| `ny_rel_practice_baal`, `ny_rel_practice_asherah`, `ny_rel_practice_heights`, `ny_rel_practice_home` | 0–100 | Praktyki niezależne od siebie, nie sumują się do 100 |
| `ny_rel_sanctuary` | prowincja | Główne sanktuarium plemienia. Brak = brak danych |
| `ny_rel_sanctuary_status` | 1–2 | 1 w naszych rękach, 2 utracone |
| `ny_rel_ark` | prowincja | Miejsce Arki, to samo u wszystkich plemion |
| `ny_rel_ark_status` | 1–2 | 1 u czcicieli Jahwe, 2 w obcych rękach |
| `ny_rel_levites` | 0–100 | Pozycja Lewitów, wspólna dla wszystkich plemion |
| `ny_rel_levite_cities` | liczba | Miasta lewickie w granicach państwa |

Pomocnicze, nie do pokazywania: `ny_rel_israel`, `ny_rel_left`. Po porzuceniu religii część zmiennych zostaje, więc panel zawsze sprawdza najpierw `ny_rel_tribe`.

Stan wspólny trzymają zmienne globalne `ny_rel_ark_site` i `ny_rel_levites_standing`. Panel powinien czytać kopie państwowe z tabeli.

## Reforma

- Scripted GUI `ny_rel_renew_covenant_sgui` (scope country): `is_shown` gdy reforma ma sens, `is_valid` gdy spełnione są warunki i koszt, `effect` rozpoczyna reformę. Ten sam kod obsługuje decyzję `ny_rel_renew_covenant`.
- Lokalizacja: `ny_rel_renew_covenant`, `ny_rel_renew_covenant_desc`.

## Nazwy bóstw

Silnik pokazuje `deity_ny_rel_<klucz>`, np. `Yahweh Cewa'ot (of Hosts)`, więc istniejące wywołania w panelu dostają tłumaczenie bez zmian. Osobno:

- `ny_rel_<klucz>_name` nazwa hebrajska, np. `Yahweh Cewa'ot`
- `ny_rel_<klucz>_en` pełne tłumaczenie, np. `Yahweh of Hosts`

Klucze, nazwy i tłumaczenia są w `catalog.json` (pola `name`, `en`, `short`). Nowe klucze: `nechusztan` (ID 1831) i `dagan` (ID 1832).
