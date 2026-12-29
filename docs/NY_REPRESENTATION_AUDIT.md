# Audyt reprezentacji i wyborów

## Źródła i synchronizacja

Po git fetch lokalny HEAD, origin/ny-representation i wynik git ls-remote były identyczne: 197ad300d89e45b56a33c61a88430b04f037cf84. dlc_load.json wskazuje mod/Nachalat_Yahweh.mod. Ścieżka w tym pliku i wpis Mounted Data w debug.log wskazują ten sam folder Nachalat_Yahweh w Dokumentach. Lokalna modyfikacja descriptor.mod pozostała poza commitami.

## Przyczyna awarii

game.log z 08:12 zarejestrował 3 wydarzenia ny_sandbox i 18 ny_era. console_history.txt zawiera poprawne wywołanie po wcześniejszej literówce. W bazowej rewizji wydarzenie jest ukryte i cały efekt zależy od koniunkcji warunków bez gałęzi błędu. Załadowanie wydarzenia i jego uruchomienie nie potwierdza wykonania bloku.

W setup/main/00_default.txt:591 MAP jest feudatariuszem MBG. W zapisie NY_Conf_Test.rome (22 IV 437, gracz Judah) zależność ma identyfikatory 193 → 179. Dodatkowo MAM ma ny_conf_seat wskazujące na siebie (176) i ny_era_size = 1. Pierwotne sprawdzenie NOT ny_conf_is_active odrzuca zatem Judę jeszcze przed utworzeniem fixture. Pozostałe warunki sprawdzono na stanach zapisanych na dysku. Log starej wersji nie przechowuje śladu poszczególnych predykatów ani identyfikatora wczytanego zapisu.

| Tag | Terytoria | Niezależne | Przynależność | Oczekiwane mandaty po przygotowaniu |
|---|---:|---|---|---:|
| MAM | 6 | tak | własna siedziba | 2 |
| MAN | 13 | tak | brak | 3 |
| MAJ | 5 | tak | brak | 2 |
| MAL | 4 | tak | brak | 1 |
| MAF | 15 | tak | brak | 4 |
| MAI | 29 | tak | brak | 6 |
| MAP | 10 | nie, MBG | brak | 3 |

Zapis nie zawiera ny_era_total_seats. GUI odczytuje tę zmienną z siedziby. To wyjaśnia zero w tej kopii przed inicjalizacją reprezentacji. W samej rewizji 197ad30 zwykłe założenie nowej rady już wywoływało refresh_seats. Nie ma dowodu, że tworzenie nowej rady w każdym przypadku dawało zero. Kod migracji starego paktu dopisywał MAN po pierwszym przeliczeniu; wystąpienie przeliczało liczbę państw bez aktualizacji mandatów.

## Zmiany i kontrola

- events/ny_sandbox.txt: pełna diagnostyka per tag przed zmianą stosunków. W kampanii testowej zwolnienie wyłącznie MAP spod MBG i ponowne sprawdzenie jego niepodległości. Obsługa nowej i bezczynnej jednoosobowej rady Judy. Blokada ponownego wykonania.
- common/scripted_effects/ny_era_membership.txt i ny_era_representation.txt: inicjalizacja brakującej sumy przy otwarciu rady przez ny_era.1, odświeżenie po migracji i wystąpieniu. Agregacja dodaje mandaty jawnie zapisanego członka. Ustawa równa daje 1 mandat, terytorialna 1 + min(8, floor(terytoria / 5)).
- common/scripted_effects/ny_era_election.txt i common/scripted_guis/ny_conf_representation.txt: przy rejestracji, oddaniu głosu, zliczaniu, rankingu i instalacji obowiązują kryteria władcy, życia, wieku i wolności. Samotny kandydat bez podwójnej większości w I turze nie jest już instalowany automatycznie.
- gui/overview_view.gui: oryginalny error.log wskazywał brak pasków przewijania w liniach 164 i 222 oraz rozmiar kontenera w 208. Zastosowano wzorzec istniejących list z tego samego okna. tools/check_conf_diplomacy.py uwzględnia teraz również identyfikatory z pliku reprezentacji.
- Przejrzano również wywołania w events/ny_era.txt, warunki common/scripted_triggers/ny_confederation.txt, progi common/script_values/ny_era_votes.txt i migawki w common/scripted_effects/ny_era_council.txt. Przykład vanilla zwalniania poddanego: events/flavor_sel.txt:107, c:SEL = { release_subject = c:GHA }. Przykład diagnostyki działającego projektu: events/ny_lab_run.txt, debug_log. Ostrzeżenia o ny_era_last_motion, ny_era_election_rule, ny_conf_pending i ny_era_mandate nie wyjaśniają blokady wydarzenia.

## Wybory i granice weryfikacji

Przy otwarciu zapisywane są wagi i siła terytorialna. Jedno państwo przechowuje pojedynczy wybór. Przeliczenie zeruje sumy kandydatów. W I turze potrzeba więcej niż połowy mandatów i więcej niż połowy państw. Po przejściu do drugiej tury głosy są czyszczone, pozostają dwaj finaliści. Ranking końcowy porównuje mandaty, liczbę popierających państw i zapisaną siłę terytorialną. Przy dokładnej równości wszystkich trzech wartości obecny skrypt zachowuje pierwszego w kolejności przeglądu listy. To zależność od kolejności również przy zerowym poparciu; wymaga potwierdzenia reguły projektowej.

Dla modelu z tabeli bezpośrednia większość wymaga co najmniej 11 mandatów i 4 państw. Test 25 par gracz–cel, powiązań GUI i nagłówka DDS zakończony pomyślnie. Izolowany rozruch 2.0.5 załadował 18 wydarzeń ny_era i 3 ny_sandbox. Sam rozruch nie sprawdza działania obu tur. Instrukcja próby: [NY_SANDBOX.md](NY_SANDBOX.md).

Kontrola statyczna objęła zbalansowanie bloków dziesięciu wskazanych plików, unikalność 82 definicji wydarzeń NY oraz cele wywołań z tych plików, progi mandatów 5–40 i komunikaty dla siedmiu tagów. Druga próba, z kopią NY_Conf_Test.rome i osobnym profilem, zakończyła się wyjątkiem procesu C0000005 przed pierwszym znacznikiem testu. Przyczyna wyjątku nieustalona. Brak wyniku runtime inicjalizacji Sandboxa, obu tur i remisu na poprawionej wersji.
