# Atlas 07 • Codex • drugi przegląd świata 1207 p.n.e.

## Wynik

W porównaniu z Atlasem 06 podzielono 15 regionów i 15 prowincji w obrębie 23 dotychczasowych regionów. Pozostałe 96 zachowuje podział. Część nazw roboczych pochodzi z BAR. KEEP oznacza brak korekty w tej iteracji, nie zatwierdzenie wszystkich nazw przez historyka. To projekt administracyjny gry. Nie uznajemy granic za poświadczone w konkretnym roku ani za zasięg etniczny.

| Wersja | Regiony | Prowincje | Grywalne terytoria |
|---|---:|---:|---:|
| BAR | 99 | 676 | 7014 |
| Atlas 06 | 119 | 720 | 7014 |
| Atlas 07 | 134 | 735 | 7014 |

Względem 06 tylko prowincję zmieniają 73 pola, tylko region 539, oba klucze 12. Razem 624 pola. Względem BAR odpowiednio 248, 1301 i 132. Razem 1681. Liczymy zmienione identyfikatory. Pole pozostające w macierzystej jednostce może mieć nową nazwę lub innych sąsiadów administracyjnych.

## Interpretacja obszarów i ograniczenia

Numery w nawiasach kwadratowych odsyłają do katalogu poniżej. Źródła służą ocenie znaczenia ośrodków i kontekstu epoki. Dokładne przypisania wynikają z geometrii gry i decyzji projektowych zapisanych w districts.csv. To podział roboczy. Nie przenosimy granic z opracowań wprost na pola BAR.

1. Anatolia [1,10–12]. Zachowano Hattusę, Wilusę i rozdzielenie zachodniego wybrzeża od interioru. Nowe regiony obejmują górną Purunę, dolinę Zuliya, zatokę Adramyttion z Lesbos, górny Meander z Mirą oraz cylicyjską równinę z wybrzeżem. Zachodnią część okręgu Hattusy, południową część Troady oraz zaplecza Apasy, Kanesz i Nahity wydzielono jako prowincje. Identyfikacja zasięgu Miry i Seha pozostaje dyskusyjna. W północnej Anatolii zachowano jednostki Pala, bez wytyczania arbitralnej granicy państwa Kaska. Tarhuntassa pozostała w układzie 06, bo proponowany zachodni podział doliny Hulaya odcinał 11 pól.
2. Grecja i Tracja [2,8,9]. Rozdzielono zachodnie zaplecze Pylos i północną część zachodniego Peloponezu, Lakonię z Kytherą i Argolidę z częścią Arkadii, Lokrydę i Beocję oraz dolinę Strymonu i obszar Nestos. Na poziomie prowincji wydzielono północną Arkadię, pola na północny wschód od Larissy oraz wschodnią część Sapaike. Szczególna decyzja dla Myken to pola 211, 214, 215 i 217. Tiryns i Argos pozostają razem. Pylos nie podzielono ze względu na odniesienie decyzji do całej prowincji. Wydzielenie Myken nie nadaje im niezależności politycznej. Kreta i Cypr pozostają w obecnych granicach regionalnych, bez arbitralnego przypisywania terytoriów pałacom.
3. Mezopotamia [3,14]. Wydzielono okolice Nagar i Urkesh, Nippur i Marad oraz Der i wschodnie pogranicze. Lokalne korekty dotyczą też Guzany i Urkesh. Wcześniejsze regiony Aszur, Niniwy, Babilonu oraz Ur i Eridu pozostają rozdzielone. Nie przywracamy miastom niezależności charakterystycznej dla innych epok.
4. Egipt i Nubia [4]. Wydzielono zachodni skraj delty i część prowincji zachodniego Harpuna. Zachowano regiony katarakt i Kermy. Nie utożsamiamy listy nomów z podziałem obowiązującym dokładnie w 1207 p.n.e. Zachowano rolniczy pas Nilu, brak ingerencji w zasoby, POP i garnizony.
5. Syria [5,13]. Wydzielono odcinki Eufratu przy Emar i Karkemisz oraz wschodnią część okręgu Katny. Ugarit, Mukisz, rdzeń Kadesz i obszar Damaszku pozostają w układzie 06. Żadna decyzja nie zakłada konkretnej daty zniszczenia miasta. Kanaan 356/356 bez zmian.
6. Iran [6]. Pozostawiono osobne nizinne otoczenie Suzy i wyżynne Anszanu. Wydzielono wschodnią część Dena. Nie zmieniano zależności politycznych ani wcześniejszej decyzji formowania Elamu. Nadal wymaga testu losowanie ograniczone do rdzenia Suzy.
7. Arabia, obrzeża Kaukazu i Bałkany [1,7,8]. Wydzielono północno-zachodnią część Hili. Zachowano rozróżnienie zachodniej Zatoki i Omanu. Zasięg mapy ogranicza analizę Kaukazu. Nie dodano terytoriów poza BAR, a obecność szlaku handlowego nie wystarcza do wyznaczenia granicy politycznej.

## Reguły i testy

Dla typowych podziałów lokalnych porównano zwarte grupy po przecięciu w kilku kierunkach, z minimum pięcioma polami po każdej stronie. Mykeny są wyjątkiem 4+5. Oceniono ciągłość przy użyciu indeksu NY_ALL, w tym przejścia sea i river_large. Wszystkie podziały zachowały liczbę dodatkowych niepołączonych części. Łącznie 14 prowincji i 13 regionów pozostaje wieloczęściowych, m.in. wyspy i oazy.

Instalator zbudował 279 plików. Zmiany względem 06 dotyczą dwóch definicji mapy, pliku lokalizacji angielskiej i 29 skryptów. Zastosowano warunki OR dla dawnych zasięgów. Porównanie całej kompilacji, zgodność 44 terytoriów i 12 stolic oraz niezmienność wszystkich plików setup sprawdzono statycznie. Bez zmian geometrii, własności, ludności, kultur i wierzeń. Regiony mogą zmienić handel, żywność, zarządzanie i mobilizację. Gra, AI, zapisy i działanie misji nie były testowane w silniku. Dwa zrzuty HTML pochodzą z Chrome.

## Integracja dla Claude’a

Po zatwierdzeniu przez Michała utworzyć osobną gałąź integracyjną z aktualnej gałęzi testowej. Zachować całą kolejność 05 → 06 → 07 przed normalizacją i warstwami Muse. Sprawdzić również wcześniejszy pilotaż Judy. Nie nadpisywać pełnych plików BAR i nie pomijać kontroli PREV. W przypadku konfliktu zbudować po kolei nowe bazy bez późniejszych warstw. Przetestować nową kampanię, mapę, język angielski, formowanie Argolidy, Wilusy, Hatti, Elamu i Akadu, misje Babilonii i Waset, konfederację, żywność, handel, mobilizację, logi i zapis. Bez scalania do main.

Z genesis-rc, BEFORE to izolowany build 06, BAR to katalog moda 2448788091, BASE to NY_Tribes_preview, AFTER to nowy katalog. Pierwsze polecenie tylko do regeneracji.

    python atlas/districts.py BEFORE/NY_Genesis_RC BAR
    python install.py --base BASE --dest AFTER
    python atlas/districts.py BEFORE/NY_Genesis_RC BAR AFTER/NY_Genesis_RC
    python -m unittest discover -s atlas

## Katalog materiałów
1. [The Met • Anatolia and the Caucasus](https://www.metmuseum.org/it/toah/ht/03/waa)
2. [The Met • Mycenaean Civilization](https://www.metmuseum.org/essays/mycenaean-civilization)
3. [The Met • Mesopotamia](https://www.metmuseum.org/ko/toah/ht/03/wam)
4. [UCL • Provinces of Egypt](https://www.ucl.ac.uk/museums-static/digitalegypt/geo/index.html)
5. [The Met • The Eastern Mediterranean and Syria](https://artistproject.metmuseum.org/toah/ht/03/wae.html)
6. [Encyclopaedia Iranica • Elam I](https://www.iranicaonline.org/articles/elam-i/)
7. [The Met • Arabian Peninsula](https://www.metmuseum.org/pt/toah/ht/03/wap.html)
8. [The Met • Southern Europe](https://www.metmuseum.org/zh/toah/ht/03/eus)
9. [UNESCO • Mycenae and Tiryns](https://whc.unesco.org/en/list/941)
10. [UNESCO • Hattusha](https://whc.unesco.org/en/list/377/)
11. [UNESCO • Troy](https://whc.unesco.org/en/list/849)
12. [European Journal of Archaeology • The Hittites and their Geography](https://www.cambridge.org/core/journals/european-journal-of-archaeology/article/abs/hittites-and-their-geography-problems-of-hittite-historical-geography/83F3F11C29A814C16E81C06C3FB514F7)
13. [Iraq • Tablets from the vicinity of Emar and elsewhere](https://www.cambridge.org/core/journals/iraq/article/abs/tablets-from-the-vicinity-of-emar-and-elsewhere/64B42BB3776F4F92E78A47B22B27E58F)
14. [University of Chicago • Nippur, 1973–74](https://isac.uchicago.edu/sites/default/files/uploads/shared/docs/ar/71-80/73-74/73-74_Nippur.pdf#page=4)
