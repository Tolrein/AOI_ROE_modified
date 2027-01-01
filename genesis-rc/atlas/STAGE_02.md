# Atlas 1207 • etap 02 • Codex

## Jak grać w Kanaanie

Egipt zachowuje osiem relacji, ale tylko trzy zapewniają standardową ochronę BAR. To hipoteza projektowa. W modelu [Carolyn R. Higginbotham, The Egyptianizing of Canaan, 1998, przedruk 2022](https://www.biblicalarchaeology.org/wp-content/uploads/2022/07/biblical_peoples_the_world_of_ancient_israel.pdf#page=15) część egipskich form materialnych wynika z naśladownictwa miejscowych elit. Alternatywą jest interpretacja szerokiej obecności personelu egipskiego. Obecność artefaktów sama nie wyznacza granicy administracyjnej.

| Ośrodki | Realizacja | Podstawa i niepewność |
|---|---|---|
| Bet-Szean BYT, Jafa YPO, Gaza GZA | Zwykły trybut BAR. Egipt chroni przed atakiem. | Bet-Szean ma mocniejsze świadectwa garnizonowe. Jafa i Gaza są ośrodkami administracyjnymi w przyjętej interpretacji. Gaza reprezentuje też interesy południowego odcinka szlaku w sąsiedztwie Deir el-Balah. Nie utożsamiamy stanowisk. |
| Aszkelon ALN, Aszdod ASD, Megiddo MGD | Delta Tribute | Lokalne pole do rywalizacji na wybrzeżu i w głębi lądu. [Inskrypcja Merneptaha](https://image-database.nes.lsa.umich.edu/items/show/45) poświadcza twierdzenie o zwycięstwie nad Aszkelonem i Gezer. Nie dowodzi formy ani stawki trybutu. Nie wprowadzamy gotowego pentapolis. |
| Byblos GUB, Kumidu KMD | Delta Tribute | Ostrożne osłabienie istniejącej relacji RC. Dalsza kontrola Egiptu w konkretnym roku ma niski poziom pewności. |
| Gezer GZR, Jerozolima JSM | Bez nowej zależności | Utrzymanie odrębnych aktorów lokalnych jest wyborem scenariusza. |
| N01–N12 | Poza układem | Brak nowych modyfikatorów, rozejmów lub wyjątków od wojny. |

Delta Tribute używa istniejącej stawki subject_pays_tributary. Ustawienia dopuszczają własną dyplomację i zerwanie umowy przez płatnika. Wyłączają automatyczną ochronę, przymus wojskowy i integrację przez tę umowę. Brak zaprogramowanego zerwania. Wtórne oferty ograniczono do WAS i pięciu TAG-ów. Pozostałe standardowe akcje gry są nadal dostępne na zasadach silnika. Weryfikacji wymagają rzeczywista reakcja AI, rozliczenia i interfejs. Przed testem graficznym nie zakładamy, że wszystkie akcje są dostępne.

## Pozostałe mocarstwa

Zaktualizowano angielskie opisy czterech państw w lobby BAR. Zachowano ich istniejące stolice i terytoria. Liczby dotyczą pliku startowego. Nie są historycznym pomiarem powierzchni. W pliku frontiers.csv zliczono sąsiednie pary ID według BAR, bez wyznaczania tras armii lub przepraw morskich.

- **Hatti**. HTT, 485 terytoriów, Hattusa 7677, Karkemisz jako feudatory oraz ośmiu trybutariuszy. Ugarit pozostaje zależny. Zależność od Hatti ma podstawę źródłową, stopień integracji Karkemiszu jest wyborem gry. Status Tarhuntassy i Miry pozostaje do weryfikacji. [UNESCO, Hattusha](https://whc.unesco.org/en/list/377/) i [J. M. Burgin, University of Chicago, Ugarit](https://knowledge.uchicago.edu/nanna/record/656/files/Burgin_uchicago_0330D_13533.pdf#page=197).
- **Asyria**. ASR, 317 terytoriów. Aszur 5303 i Kar-Tukulti 5412 są już w tym samym państwie. Według [ORACC, Dating of tablets](https://oracc.museum.upenn.edu/tcma/Eponyms/) rok 1207 może być końcowym rokiem Tukulti-Ninurty I lub przypadać jeszcze w trakcie jego rządów. Aszur-nirari III w slocie 119 jest przedwczesny. Przy kolejnej korekcie dodać odrębną osobę z kontrolą ID i sukcesji. W tej wersji nie podmieniono tożsamości 119.
- **Babilonia**. BBL, 383 terytoria, Babilon 6087. Utrzymano państwo kasyckie i dwie potencjalne osie konfliktu. Zliczono siedem par granicznych z ASR oraz trzy z SUS. [Metropolitan Museum, The Middle Babylonian / Kassite Period](https://www.metmuseum.org/essays/the-middle-babylonian-kassite-period-ca-1595-1155-b-c-in-mesopotamia). Sprawdzić w szczególności obszary Ellipi i Lullubi.
- **Elam**. SUS, 156 terytoriów, Suza 6374 i Anszan 6552 w jednym państwie. Suza jako jedyna stolica to uproszczenie. Brak podstaw do wymuszenia późniejszych najazdów w roku startowym. [Encyclopaedia Iranica, Elam II](https://www.iranicaonline.org/articles/elam-ii/) i [François Vallat, Elam I](https://www.iranicaonline.org/articles/elam-i/).

## Powtarzalność

Z katalogu genesis-rc uruchom kolejno, używając osobnego pustego katalogu docelowego. Krok model.py jest potrzebny tylko do przebudowy warstwy po zmianach źródeł.

```
python -B atlas/model.py <NY_Tribes_preview>
python -B install.py --base <NY_Tribes_preview> --dest <LAB>
python -B atlas/atlas.py <LAB/NY_Genesis_RC> <BAR_territories.csv> <OUT> --base <czysty_RC_8d673c5/NY_Genesis_RC>
python -B atlas/track.py <OUT/przebieg.csv> <zapis1.rome> <zapis2.rome>
```

Porównanie dopuszcza wyłącznie pięć konkretnych zmian umów w setup, nową definicję oraz lokalizację. Każda inna zmiana również poza Izraelem przerywa kontrolę. Po synchronizacji z Muse należy porównywać obie kompilacje z tego samego punktu bazowego.

## Wynik

Test statyczny przeszedł dla 233 plików. 665 państw terytorialnych, 5396 terytoriów przypisanych, 17 zależności. W uruchomieniu Imperator 2.0.5 bez grafiki z parametrami -handsoff -play=ALN zapis 1693.2.1 zawiera 3 zwykłe i 5 nowych zależności WAS. Audyt potwierdził 19/19 tronów względem konfiguracji, 130/130 osób, 108/108 rodów, 24/24 powiązań i 36/36 urzędów. Test nie rozstrzyga poprawności historycznej obsady. W logu wystąpił znany TAG_LIMIT.

W zapisie lutowym wobec 44 terytoriów plemion przypisanych w setup pojawiają się także 4287 N01, 4152 N02, 4255 N04, 4252 N11. Te same pary są w kontrolnym zapisie sprzed Atlasu z tej samej daty. Traktujemy je jako obszar zastrzeżony do kontroli, bez przypisywania w setup. Nie ustalono dokładnego mechanizmu zmian.

## Próba roczna i przekazanie do Muse

Osobne uruchomienie z -handsoff -play=GZR, bez grafiki. Stan 1694.1.1 względem danych startowych, nie względem lutowego zapisu innej sesji.

| Państwo | Setup | Po roku | Zmiana |
|---|---:|---:|---:|
| Egipt | 478 | 483 | +5 |
| Hatti | 485 | 486 | +1 |
| Asyria | 317 | 317 | 0 |
| Babilonia | 383 | 389 | +6 |
| Elam | 156 | 157 | +1 |

Dodatkowe ID Egiptu 1935, 1941, 1947, 2599 i 4745 nie miały właściciela w own_control_core startowego setup. Same liczby nie dowodzą aneksji. Wszystkie osiem państw w układzie przetrwało, nadal 3 + 5. Zachowane Gezer, Jerozolima, 12 plemion. Pozostawiono pełny potencjał gospodarczy WAS. Do oceny kruchości trzeba powtórzyć próby z różnymi startami AI oraz ręcznie sprawdzić wojnę, sojusze i zerwanie. Nie wprowadzono zegara wymuszającego rozpad.

W logu dłuższej sesji ponownie występuje TAG_LIMIT oraz Invalid left side during comparison 'var' w common/scripted_guis/ny_conf_representation.txt, linia 169. Muse powinno sprawdzić obecność ny_era_presiding_realm w siedzibie przed porównaniem przy braku urzędującego szofeta. To hipoteza diagnostyczna, nie zmiana tego pliku. Brak trafień ny_delta i ny_atlas w sprawdzonym error.log nie przesądza o jakości graficznej panelu.

### Drugie urodziny kampanii • 1695.1.1

W drugim roku WAS osiągnął 484 terytoria. Przybył teren 1946, również bez przypisania w początkowym own_control_core. Pozostałe cztery mocarstwa zachowały liczby z pierwszego roku. Osiem zależności WAS nadal aktywnych, 12 plemion ma terytoria, Gezer i Jerozolima pozostają bez zwierzchnika. Dwie migawki nie wykluczają krótkotrwałych zmian pomiędzy zapisami. Przebieg nie osiągnął pięciu lat w wyznaczonym czasie. Dane kontrolne z obu lat zawiera [plik CSV](years.csv).
