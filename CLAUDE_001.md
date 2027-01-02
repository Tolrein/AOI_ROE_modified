# CLAUDE_001 — niezgodność rodów i urzędów po starcie kampanii

Autor: Claude Code. Gałąź ny-claude-diagnostics, punkt wyjścia cc4a2f3. Gry nie uruchamiano, wszystkie wnioski pochodzą z istniejących zapisów, plików skryptów i testów syntetycznych.

## Wynik

Setup daje plemionom więcej rodów, niż gra dopuszcza dla państwa tej rangi. Miesięczne zdarzenie `family_events.7` („Tribal family fall”) usuwa więc co miesiąc po jednym rodzie z każdego plemienia ponad limitem. Wygnana głowa rodu traci przy tym urząd.

- Wyjaśnia to wszystkie 10 z 10 różnic rodowych w obu zapisach oraz 3 z 4 różnic urzędów w kontroli i 6 z 7 w core.
- Jedna różnica pozostaje bez ustalonej przyczyny w obu zapisach: N11, Eleazar, `office_high_priest`.
- Parser i setup postaci nie są źródłem różnic. Religia też nie: kontrola bez warstwy religijnej zachowuje się tak samo.
- Problem narasta. W zapisach z 1694 i 1695 r. każde plemię ma dokładnie 3 rody. Setup definiuje ich 57, z czego zostają 34.

## Mechanizm

| Element | Źródło | Treść |
|---|---|---|
| Limit | gra, `common/defines/00_defines.txt`, NFamily | `FAMILY_COUNT_*` 3 dla hordy, miasta i potęgi lokalnej, 4 dla regionalnej i dużej, 5 dla wielkiej. BAR i NY tego nie zmieniają |
| Nadmiar | NY, `setup/main/00_default.txt` | N01 5, N02 4, N03 5, N04 7, N05 1, N06 4, N07 7, N08 5, N09 4, N10 3, N11 4, N12 8 |
| Wywołanie | NY, `common/on_action/00_monthly_country.txt` | `monthly_country_pulse` zawiera `family_events.7` |
| Warunek | BAR, `events/rise_of_the_family.txt` | `is_tribal = yes`, `num_of_families > num_allowed_families`, pokój |
| Skutek | to samo zdarzenie | losowy ród bez wodza klanu, `remove_family`, `was_once_great`, a dla głowy rodu `remove_all_positions` i `move_country` |

Losowy wybór tłumaczy, dlaczego dwie kampanie tracą różne rody w N04, N08 i N12. Ta sama gra ma też zdarzenie odwrotne, `family_events.6`. Dan (N05) ma w setup jeden ród i jest uzupełniany do trzech nazwami obcych plemion, np. `Ny_clan_n12_helek`, bo pula nazw rodów w kulturze jest wspólna.

### Dowody w zapisach

- Każda z 10 osób na zapis ma `was_once_great` i `foreign_citizen` z datą 1693.2.1, przebywa w obcym państwie, a jej rodu nie ma w bazie rodów.
- Liczba rodów z setup w zapisach: 1693.2.1 57, 1693.3.1 47, 1693.4.1 41, 1693.5.1 38, 1693.6.1 35, 1694.1.1 34, 1695.1.1 34. Wartości są identyczne we wszystkich sprawdzonych próbach z tą samą datą w katalogach OfficeFix, MuseFix i StableRC.
- N05 i N10 nie przekraczają limitu i nie tracą żadnego rodu.
- Lutowy zapis istnieje (OfficeFix/seed38c) i daje 108/108 oraz 36/36. Pierwsze usunięcie następuje po zapisie z 1693.2.1.

Zapis nie przechowuje nazwy uruchomionego zdarzenia. Przypisanie do `family_events.7` wynika ze zgodności znaczników, dat, warunku plemiennego i liczby rodów. Dla plemion nie znalazłem innego zdarzenia, które usuwa nadmiarowy ród.

## Rozbieżności

Wspólne dla obu kampanii (11):

| TAG | Osoba | Ród | Urząd |
|---|---|---|---|
| N01 | Gamliel | zerah | |
| N02 | Elyasaf | hanokh | office_elder |
| N03 | Rapi-ilu | yamin | |
| N06 | Puvah | yahtzeel | office_elder |
| N07 | Milki-ili | ozni | |
| N09 | Milki-ili | tola | office_elder |
| N11 | Ili-tahmu | shutelah | |
| N11 | Eleazar | | office_high_priest, przyczyna nieustalona |

Tylko kontrola (3): N04 Asayah ashbel, N08 Yaptih-Haddu yishvi, N12 Balu-thipti aviezer. Żadna z tych osób nie miała urzędu.

Tylko core (6): N04 Ili-madhir bela, N08 Ili-shalim yimnah, N12 Nefeg makhir. Każda z nich była starszym plemienia i straciła też `office_elder`. Stąd 29/36 zamiast 32/36. To wynik losowania, nie dowód wpływu religii.

### Eleazar (N11)

Urząd zmienił posiadacza 1693.2.1 w obu kampaniach. Eleazar żyje, pozostaje w N11 i ma `loyalty_office_lost` wygasające 1695.8.1, czyli 30 miesięcy później. Następcą jest Itamar w kontroli i inna postać w core. Tego samego dnia N11 stracił ród shutelah i obsadził na nowo kilka urzędów. Zbieżność dat sugeruje przetasowanie dworu, ale zapis nie pokazuje sprawcy. Nie przypisuję tego AI.

### Zabulon N10

`check_n10.py` oraz nowy parser wskazują w obu zapisach Abdi-Balu, `ny_bg_83`, ur. 1642.1.1. Wcześniejsza poprawka działa.

## Zgodność baz

- Core: profil religion02 wskazuje dokładnie na użytą bazę.
- Kontrola: zapis z 08:59 powstał na `OfficeFix/seed38-build`, a zalecana baza `sync_git` jest z 09:11. Różnią się trzema plikami skryptów i trzema grafikami. Setup postaci i `00_default.txt` są identyczne, więc porównanie jest ważne.
- SHA-256 obu zapisów sprawdzono przed pracą i po niej, bez zmian.

## Zmiany w diagnostyce

- `roster_diff.py`: osobny parser bloków, dopasowanie po kluczu `ny_bg`, dacie urodzenia i TAG. Zapisuje CSV i JSON, porównuje dwie kampanie i przy każdym uruchomieniu zestawia swoje liczby z `audit.py`.
- NY_Test: pełny test i analiza ręczna dopisują przyczyny do raportu oraz tworzą `rody_urzedy.csv` i `rody_urzedy.json` w katalogu próby. Awaria tej części trafia na listę problemów.
- `test_roster.py`: 11 testów, w tym zmiana ID, wakat, upadek i zmiana rodu, śmierć, brak sekcji, błędne odwołania i wadliwy setup.
- `audit.py` bez zmian. Nie znalazłem w nim błędu, więc nie ma wyniku „przed i po”. Dotychczasowe asercje zostały, a wynik na obu zapisach jest identyczny z referencją.

Klasy: `BLAD_PARSOWANIA`, `BRAK_DANYCH`, `WADLIWY_SETUP`, `ZMIANA_W_KAMPANII`, `PRZYCZYNA_NIEUSTALONA`. Zmiana potwierdzona datą może mieć przyczynę „nieustalona”. `WADLIWY_SETUP` oznacza sprzeczność w samych plikach. Nadmiar rodów jest podany osobno, w `clans` w JSON.

## Komendy

Z katalogu z tym plikiem:

    python -B -X utf8 genesis-rc/diagnostics/roster_diff.py "../OfficeFix/seed38d/save games/autosave.rome" "../Micpa38/sync_git/NY_Genesis_RC" --porownaj "../OfficeFix/religion02/save games/autosave.rome" "../OfficeFix/religion02-build/NY_Genesis_RC" --out WYNIKI

Z katalogu genesis-rc/diagnostics:

    python -B -X utf8 -m unittest test_events test_mizpah test_roster

Kod wyjścia 1 oznacza różnice, jak w `audit.py`.

| Sprawdzenie | Wynik |
|---|---|
| Testy jednostkowe | 16/16 |
| `audit.py` na obu zapisach | identyczny z control.json i core.json |
| `roster_diff.py`, kontrola | 130 zgodnych, 14 różnic, zgodny z audytem |
| `roster_diff.py`, core | 127 zgodnych, 17 różnic, zgodny z audytem |
| Zapis lutowy seed38c | 144/144 |
| Zapis 1695.1.1 atlasFive | 111 zgodnych, 33 różnice, zgodny z audytem |

## Poprawka scenariusza, zaakceptowana przez Michała 2027-01-02

Warstwa `genesis-rc/genesis_zzn_tribal_clans.json` przenosi `family_events.7` z listy zdarzeń do osobnej akcji `ny_tribal_family_fall_pulse` z warunkiem `NOT = { ny_is_israel_tribe = yes }`. Ten sam układ, czyli akcja z własnym warunkiem wywoływana z `monthly_country_pulse`, stosuje już gra. Warunki samego zdarzenia pozostają bez zmian, a inne państwa zachowują się jak dotąd.

- Kompilacja próbna przechodzi i różni się od bazy religion02 tylko plikiem `00_monthly_country.txt`.
- Poprawki nie sprawdzono jeszcze w grze.
- Podniesienie `FAMILY_COUNT_*` odrzucono, bo tworzyłoby nowe rody w innych państwach.
- Dan (N05) nadal dostaje dwa rody z nazwami obcych plemion przez `family_events.6`. To wymaga osobnej decyzji.

## Ograniczenia i dalsze próby

- Nie uruchomiono NY_Test z grą ani nie przebudowano EXE. Integrację sprawdzono importem modułów i testami funkcji raportu.
- Późne zapisy mogą tracić ślady. W atlasFive N08 Ili-shalim ma `PRZYCZYNA_NIEUSTALONA`, bo znacznika upadku rodu już nie ma.
- Zapis atlasFive porównano z bazą seed38, a nie z jego własną.
- Do sprawdzenia poprawki: nowa kampania do 1693.6.1 i 1694.1.1, oczekiwane 57 rodów z setup, kontrola lojalności i obsady przy liczbie rodów ponad limit.
- Dla Eleazara: dzienne zapisy od 1693.1.31 do 1693.2.2, także po wyłączeniu `family_events.7`.
