# Atlas 1207 p.n.e. • etap 03 • Codex

## Audyt kultur

Punkt odniesienia 757b9d1e. BAR i nadpisania NY, bez zmiany definicji kultur. W 8438 blokach terytoriów występuje 43 727 POP-ów, także na terenach poza państwami. Na 711 kluczy kultury 506 ma ludność, 205 żadnej. Brak POP-ów nie oznacza błędu ani zgody na usunięcie. Kolumna territories liczy główną kulturę terytorium, POP obejmuje także mniejszości. Pole states wskazuje liczbę państw z daną kulturą podstawową. Kontrola angielskich nazw przeszukuje pliki BAR i NY, nie rozstrzyga priorytetu lokalizacji w silniku.

| Klucz | Problem do sprawdzenia | POP |
|---|---|---:|
| tukri | gutian oraz hurrian | 324 |
| zalwari | hurrian oraz kizzuwatnan | 31 |
| amoritic | canaanite oraz sinai_palestinian | 0 |
| mahrusah | dwa wpisy eblaite | 0 |
| testno | brak nazwy angielskiej w badanych plikach | 0 |

Najpierw ustalić skuteczną grupę dla tukri i zalwari w uruchomionej grze. Nie scalać mechanicznie kultur. Audyt techniczny całego świata nie stanowi historycznej weryfikacji każdej nazwy.

## Metoda dla następnych regionów

1. Zamrozić własność i stolice z setup/main. Wydzielić tereny zajmowane po starcie. Porównywać to samo stadium kampanii. Wykonać spis wszystkich grup społecznych według terytorium, kultury i religii.
2. Jednostką jest terytorium z zapleczem. Jeżeli są dane o powierzchni zasiedlonej i lokalnej gęstości, pomnożyć równoczesną zabudowę w ha przez uzasadniony dla regionu przedział osób/ha. Osobno ująć osady satelitarne i ludność mobilną. Nie sumować powtórnie stanowisk i zaplecza. Bez takich danych zachować sumę regionalną oraz publikować warianty projektowe.
3. Dla Judy zamrożono 62 POP-y, czyli 3100 osób w umownej skali 50 osób/POP. Scenariusz wykorzystuje przesunięcie siedmiu POP-ów z południa i wschodu do strefy Hebron–Bet-Sur. Low i high to przedziały testowe w POP, bez interpretacji statystycznej. Przy zmianie jednego pola wyrównać bilans pozostałych. Nie mnożyć wszystkich minimów lub maksimów w celu określenia historycznej populacji.
4. Najpierw ustalić lokalną ciągłość i kontakty, następnie przydzielić warstwy społeczne. Oddzielnie zapisywać kulturę i wyznanie. W tym pilotażu zachowano powiązania i liczebności kulturowo-religijne na poziomie państwa. Etykiety wyrażają tożsamość w grze, bez przypisywania stanowiskom pewnej etniczności.
5. Nobles reprezentuje gospodarstwa starszyzny i ich otoczenie, citizen wyspecjalizowane gospodarstwa wymiany oraz administracji. Nazwy klas mają znaczenie techniczne. Nie dowodzą obecności urzędników państwa, miejskich praw obywatelskich ani dziedzicznej arystokracji. Zestaw 1, 3, 25, 30, 3 zastępuje 0, 0, 26, 33, 3. Zmiana może wpłynąć na badania, dochód i typy wojsk.
6. Sprawdzić sumy, zgodność klas, praw i kultury, następnie awanse, degradację, migrację i garnizony w grze po 1, 6 i 12 miesiącach. Nie wymuszać trwałości elit przez automatyczne odtwarzanie POP-ów.

## Karty Judy

Kolumny israel i local w judah.csv podają kolejno nobles, citizen, freemen, tribesmen i slaves. B oznacza regionalne przesłanki osadnicze, C hipotezę projektową. Wszystkie liczby są decyzjami scenariusza. Rangi, towary, fortyfikacje i dane polityczne pozostają takie jak w bazie.

| ID i obszar | POP | Wczesnoizraelskie / lokalne | Uzasadnienie |
|---|---:|---:|---|
| 4278 Etam | 8 → 8 | 6 / 2 | Zachowany kontakt z okolicami Jerozolimy. Lokalizacja i zasięg wpływu wymagają weryfikacji. |
| 4283 Bet-Sur | 8 → 10 | 7 / 3 | Północne skupisko osad. Jeden citizen reprezentuje wymianę. |
| 4284 Hebron | 7 → 12 | 7 / 5 | Siedziba plemienia. Jedna elita i dwa gospodarstwa specjalistyczne, w tym jedno miejscowe. Brak podstaw do założenia dużego miasta warownego. |
| 4285 Maon | 8 → 6 | 4 / 2 | Mniejsze pasterskie zaplecze. |
| 4286 Zif | 8 → 7 | 5 / 2 | Mieszana gospodarka. Identyfikator mapy zachowany mimo pisowni Zip. |
| 4288 Adoraim | 8 → 8 | 1 / 7 | Zachowana miejscowa przewaga powiązań z Lakisz. |
| 4295 Esztemoa | 8 → 7 | 1 / 6 | Ograniczony udział ludności plemienia na południu. |
| 4299 Arad | 7 → 4 | 0 / 4 | Rozproszone osadnictwo w regionie. Nie zakładamy ciągłości wcześniejszego miasta ani późniejszej twierdzy. Dawny towar drewno i teren leśny wymagają osobnego audytu. |

Słownik roboczy dla Atlasu. ny_early_israelite = wczesnoizraelska (31), hebroni = lokalna kananejska okolic Hebronu (22), lakisi = lokalna kananejska okolic Lakisz (7), yeru_shalemi = lokalna kananejska okolic Jerozolimy (2). Zachowano nazwy w grze i wszystkie identyfikatory. Przypisanie hebroni do Aradu jest odziedziczoną hipotezą o niskiej pewności. Terytorium 4287 pozostaje poza setup Judy. Nie przenosić do startu obszarów 4152, 4252, 4255 i 4287 obserwowanych później.

## Podstawa źródłowa

- Omer Sergi, [The Two Houses of Israel](https://www.sbl-site.org/wp-content/uploads/2024/12/9781628373431_txt.pdf#page=146), SBL Press, 2023, PDF 82, 129 i 146. Skupiska osad, skromna obecność w Hebronie, niepewna chronologia ponownego zasiedlenia i brak potwierdzenia ponownego użycia wcześniejszych murów. Rozkład z całej epoki żelaza I nie musi być równoczesny w 1207.
- [Israel Nature and Parks Authority, Tel Arad](https://en.parks.org.il/reserve-park/tel-arad-national-park/), bez daty. Rozdzielenie okresów miasta kananejskiego i twierdz królewskich. Bez liczbowego szacunku dla 1207.
- Joz 14,6–15 stanowi kontekst narracyjny Hebronu i Kaleba. Rola stolicy wynika z projektu. Pozostałe role i przedziały C wymagają badań stanowiskowych. Nie kopiowano materiałów ilustracyjnych.

## Odtwarzanie

Z katalogu genesis-rc. BEFORE jest kompilacją 757b9d1e. BASE to lokalne NY_Tribes_preview. AFTER musi być nowym katalogiem. Instalator czyta gotową warstwę automatycznie.

    python atlas/judah.py BASE
    python install.py --base BASE --dest AFTER
    python atlas/regression.py BEFORE/NY_Genesis_RC AFTER/NY_Genesis_RC REPORT
    python -m unittest discover -s atlas

W przypadku zmiany źródła odbudować i zweryfikować warstwę. Do wycofania na kopii usunąć z ładowania tylko genesis_zzh_atlas_03.json i zbudować do pustego katalogu. Zmiany dotyczą nowej kampanii. Nie instalować raportu jako moda.
