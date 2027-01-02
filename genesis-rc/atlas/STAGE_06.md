# Historical Atlas 06 • Codex • świat 1207 p.n.e.

## Zakres
Pierwsza wersja administracyjna całej grywalnej mapy. Podział służy rozgrywce. Nie zakłada, że w 1207 p.n.e. działały historycznie poświadczone urzędy o takich granicach. Nazwy pomocnicze nowych prowincji pochodzą z ośrodków mapy BAR. Weryfikacja historyczna toponimów pozostaje otwarta.

Źródła techniczne to map_data/areas.txt, regions.txt, provinces.png i definition.csv z BAR 2448788091, indeks NY_ALL.csv i kompilacje Atlas 05 oraz 06. W tabelach liczymy tylko grywalne pola lądowe. Podział świata porównano z oryginalnym BAR, więc obejmuje też wcześniejszy etap Kanaanu.

| Element | BAR | Atlas 05 | Atlas 06 |
|---|---:|---:|---:|
| Regiony | 99 | 101 | 119 |
| Prowincje | 676 | 681 | 720 |
| Terytoria | 7014 | 7014 | 7014 |

199 pól zmieniło tylko klucz prowincji, 786 tylko region, 96 oba. Pozostałe 5933 zachowały przypisania. Pole w dotychczasowej części podzielonej jednostki mogło zachować klucz mimo zmiany granic lub nazwy.

## Metoda
Wybrano 18 podziałów regionów według położenia ośrodków, układu dolin, wybrzeży, wysp i sąsiedztwa. Wydzielono m.in. Eubeę, zachodnią Kretę, północ Hatti, step syryjski, Synaj, rejon Kermy, pierwszej katarakty, Niniwy, Babilonu, zachodniej Suzjany i Omanu. Zachowano wszystkie 356 zatwierdzonych pól Kanaanu. Dla prowincji poza Kanaanem przeglądano zwarte jednostki liczące co najmniej 12 pól. Kandydatów dzielono wzdłuż osi geograficznych, minimalizując rozproszenie pól, z limitem minimum pięciu terytoriów i kontrolą spójności obu części. Wybrano 39 podziałów, zachowując klucz macierzysty po stronie wybranego głównego ośrodka. Podział nie ustawia nowej stolicy państwa. Szczegóły są w world.csv w katalogu atlas. Plik world.csv obok HTML jest oddzielnym eksportem wszystkich terytoriów.

## Kontrole i ograniczenia
- Instalator utworzył 272 pliki w odizolowanym katalogu. Zmienione względem 05 są dwie definicje mapy, jedna lokalizacja i 39 skryptów. Porównanie całego wyniku potwierdza brak innych zmian. Populacja, kultury, wierzenia, granice polityczne i 12 stolic bez zmian względem 05. Brak zmian skryptów rekrutacji. Wpływ nowego podziału na żywność, handel, administrację i mobilizację pozostaje do sprawdzenia.
- Po uwzględnieniu sąsiedztwa i przepraw sea oraz river_large zarówno BAR, jak Atlas wykazują 14 prowincji i 13 regionów wieloczęściowych. Dla wysp Krety i Zatoki to m.in. zachowane części dawnych grup wysp. Szczegóły w connectivity.csv raportu. Nie dodano połączeń ani zmian geometrii.
- Rozdzielono dwa klucze red_sea_region. Ląd zachowuje stary klucz, akwen otrzymuje ny_red_sea_water_region. W grze sprawdzić nazwę akwenu.
- Warstwa uwzględnia wcześniejszy zasięg warunków geograficznych w skryptach z world_scripts.csv, w tym misję Waset, podświetlenia Babilonii i roszczenia. Decyzja Elamu nadal losuje pojedyncze pole w regionie Suzy, bez zachodniej Suzjany. Nie powielano efektu. Wymaga weryfikacji.
- Przeprowadzono budowę, testy statyczne i podgląd HTML w Chrome. Bez uruchomienia gry, testu zapisu, AI i weryfikacji lokalizacji w silniku. Zacząć nową kampanię po integracji.

## Claude • bez automatycznego scalenia
Po akceptacji atlasu przez Michała utwórz osobną gałąź integracyjną z aktualnej gałęzi testowej. Uwzględnij całą historię ny-historical-atlas, w tym poprzedni pilotaż Judy. Zachowaj warstwy Muse i kolejność 05 → 06 → normalizacja → zzm. Nie zastępuj pełnych plików mapy wersją BAR. Przy zmianach PREV odbuduj warstwy na aktualnych źródłach, nie omijaj kontroli skrótów. Po instalacji porównaj stan końcowy również po warstwach Muse. Sprawdź 7014 pól, 119 regionów i 720 prowincji, decyzje, obie misje, logi i działanie konfederacji. Nie scalaj do main.

## Odtworzenie
Z katalogu genesis-rc. BEFORE jest buildem z warstwą 05 bez 06. BAR jest katalogiem lokalnej instalacji Bronze Age Reborn. Pierwsze polecenie tylko przy regeneracji. AFTER musi być świeżym katalogiem.

    python atlas/world.py BEFORE/NY_Genesis_RC BAR
    python install.py --base BASE --dest AFTER
    python atlas/world.py BEFORE/NY_Genesis_RC BAR AFTER/NY_Genesis_RC
    python -m unittest discover -s atlas
