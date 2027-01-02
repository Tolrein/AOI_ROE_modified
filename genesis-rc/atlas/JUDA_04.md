# Juda 1207 p.n.e. • przegląd 04 • Codex

Tylko kontrola populacji i kultur na gałęzi ny-historical-atlas po 47b7dc6a. Bez ingerencji w mechaniki, nazwy w grze, prawa kulturowe, religie, rozwój, granice i stolice. Hebron pozostaje osadą oraz stolicą N01. Części gospodarcza i infrastrukturalna odłożone na życzenie autora projektu.

## 1. Wielkość i rozkład

Porównano skompilowane definicje z judah.csv i NY_WORLD_MASTER.csv. Każdy z ośmiu profili mieści się w dotychczasowym roboczym przedziale. W modelu 50 osób/POP otrzymujemy 3100 osób łącznie z zapleczem osad. To rozdział stałej puli. Nie jest niezależnym wyliczeniem rozmiarów stanowisk.

| Terytorium | POP | Osoby modelowe | Wczesnoizraelskie | Lokalne | Ocena |
|---|---:|---:|---:|---|---|
| Etam 4278 | 8 | 400 | 6 | 2 yeru_shalemi | Zachować jako powiązanie północne. Nie dowodzi przynależności politycznej. |
| Bet-Sur 4283 | 10 | 500 | 7 | 3 hebroni | Koncentracja regionalna uzasadnia wariant. Rekord Kh. et-Tubeiqa 4598 ma środek na polu 4278 i lukę chronologiczną. |
| Hebron 4284 | 12 | 600 | 7 | 5 hebroni | 600 wobec wcześniejszej propozycji 350 i widełek 175–700. Wysoki wariant siedziby plemienia. |
| Maon 4285 | 6 | 300 | 4 | 2 hebroni | Cztery niepewne przypisania regionalne. Sprawdzić skupisko Rabud przed dalszym zmniejszaniem. |
| Zif 4286 | 7 | 350 | 5 | 2 hebroni | Cztery niepewne przypisania, w tym Tel Eton. Nie sumować hektarów jako powierzchni Zif. |
| Adoraim 4288 | 8 | 400 | 1 | 7 lakisi | Brak środków stanowisk z okresu w komórce. Zachować roboczo. Najsłabiej sprawdzona przewaga powiązań z Lakisz. |
| Esztemoa 4295 | 7 | 350 | 1 | 6 hebroni | Rekord Eshtemoa 4755 jest późniejszy, środek na 4285. Nie przypisywać go automatycznie do 4295. |
| Arad 4299 | 4 | 200 | 0 | 4 hebroni | Największa niepewność kulturowa. Rozważyć opis „lokalna ludność południa” w atlasie. Nie tworzyć osobnej kultury na podstawie tego wpisu. |

## 2. Kontrola identyfikacji

Z NY_SITES.csv wybrano środki przypisane do ośmiu pól z zakresem dat obejmującym −1207. 15 odrębnych ID, wszystkie z niepewnym dopasowaniem. Pole records w evidence.csv to identyfikatory stanowisk, nie terytoriów. Liczba środ­ków nie jest wagą demograficzną. Er-Rumeida 4416 ma fazę obejmującą −1207, lecz brak center. Nie doliczono stanowiska do okolic Hebronu drugi raz. Tell Arad 5589 ma datowanie −1150 do −980 i środek na 4287, poza startowym N01. Nie można nim uzasadniać populacji 4299 w roku 1207.

## 3. Kultury

31 ny_early_israelite, 22 hebroni, 7 lakisi, 2 yeru_shalemi. Trzy lokalne identyfikatory to w BAR grupa canaanite. Używać ich jako oznaczeń regionalnych. Nie ma materiału pozwalającego traktować przypisanie każdego gospodarstwa jako pewne. Nie scalać mechanicznie kultur, bo zmienia to możliwości integracji i mobilizacji. Wskaźniki stanowisk nie wyznaczają języka ani religii. Por. [Finkelstein, Ethnicity and Origin](https://www.journals.uchicago.edu/doi/10.2307/3210562) oraz [Sergi, The Two Houses of Israel](https://www.sbl-site.org/wp-content/uploads/2024/12/9781628373431_txt.pdf#page=146).

## 4. Klasy i stolica

Juda ma 1 nobles, 3 citizen, 25 freemen, 30 tribesmen, 3 slaves. W Hebronie odpowiednio 1, 2, 4, 5, 0. Z 7 wczesnoizraelskich POP-ów jeden reprezentuje otoczenie starszyzny i jeden gospodarstwa specjalistyczne. Drugi citizen należy do hebroni. Taki podział to hipoteza projektowa. W istniejącym 00_hardcoded.txt występują modyfikatory is_capital_city i is_tribe. Nie przesądzają o zachowaniu tych klas.

## 5. Dynamika i testy

Archiwalna próba atlasFive ma zgodny plik Kanaanu z wersją BEFORE, a nie z pilotem. Na stałych ośmiu polach 1694.1.1 i 1695.1.1 odczytano po 61 POP-ów (31/21/7/2). Osobne 4287 ma 5 hebroni i należy do N01 w obu odczytach. Nie wliczać go do stałej ósemki. Liczba freemen na ośmiu polach spadła z 20 do 17, slaves wzrosła z 8 do 11. Trzy zmiany po ID w changes.csv. Nie wykazano przyczyny. Nie przenosić wyniku na obecny pilotaż. Brak testu silnika z nowymi elitami. Przed rozciągnięciem modelu na inne plemiona odczytać świeże zapisy tej samej kampanii po miesiącu, pół roku i roku.

Uruchamianie z Atlas1207, wyłącznie tekstowe zapisy tej samej kampanii w porządku chronologicznym. Pliki wynikowe tworzyć poza modem.

    python -B genesis-rc/atlas/judah_review.py ../Judah04 ../docs/research/historical_world/data ../Atlas03before/NY_Genesis_RC ../Atlas03after/NY_Genesis_RC ../OfficeFix/atlasFive/1694.rome ../OfficeFix/atlasFive/1695.rome
