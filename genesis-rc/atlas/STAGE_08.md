# Atlas 08 • Codex • rozmieszczenie ludności i klasy POP, 1207 p.n.e.

## Co się zmieniło

Pierwszy etap demografii obejmuje audyt 7014 terytoriów oraz ograniczony wariant rozmieszczenia mieszkańców. To scenariusz gry. Nie określa bezwzględnej ludności świata w epoce brązu. Podstawą są efektywne pliki setup/provinces BAR i Atlasu 07, własność ze skompilowanego setup/main, podział Atlasu 07, NY_ALL i NY_WORLD_MASTER.

| Miara | Przed | Po |
|---|---:|---:|
| POP | 43727 | 43727 |
| Arystokracja | 14 | 48 |
| Obywatele | 3037 | 3017 |
| Wolni | 22962 | 22948 |
| Plemienni | 11106 | 11106 |
| Niewolnicy | 6608 | 6608 |
| POP na polach o randze miasta | 8645 | 8765 |
| Pola o randze miasta | 715 | 715 |

Zmiany w 155 państwach, 70 regionach i 142 prowincjach. Wzrost na 125 polach, spadek na 140, tylko zmiana klas na 35. Łącznie 300. W 1618 polach bez właściciela pozostaje 7660 POP. Polyaigos 8403 ma zero. Bez automatycznego zasiedlania.

## Metoda

- Zakaz zmian na wszystkich polach N01–N12. Bez ruchu między państwami, regionami, kulturami i religiami. Nie zmieniano identyfikatorów kultury i religii. Pominięto pola z mniejszościami i złożonymi grupami. W granicach jednego regionu ośrodek specjalny może otrzymać ludność z innej prowincji. W polach jednorodnych liczba mieszkańców danej kultury rośnie lub spada z wielkością osady.
- W zwykłej stolicy miejskiej poniżej 12 POP przewidziano do 1 dodatkowego POP z tej samej prowincji. Specjalne siedziby dworskie mogą otrzymać do 3, z górnym progiem 25. Dwa wyjątki ze startową rangą osady mają docelowy pułap 8 dla Myken i 18 dla Per-Ramesses. Brak przymusu osiągnięcia pułapu. Zasada selekcji preferuje macierzystą prowincję i liczniejsze pola. Ośrodki specjalne i stolice nie są dawcami. Dawca zachowuje co najmniej 5 w osadzie lub 8 w mieście. Transfery nie symulują migracji w trakcie kampanii.
- 144 przesunięcia po jednym POP. 14 lokalnych przeklasyfikowań wolnych na obywateli i 34 obywateli na arystokrację. Są to zmiany modelowych grup społecznych, a nie liczby historycznie poświadczonych urzędników. Dwór oznacza w tym modelu zbiorczą grupę gospodarstw elit. Poza listą COURTS zwykła stolica monarchii bez obywatela może otrzymać jednego od 6 POP przy minimum 3 wolnych. Arystokracja w zwykłej stolicy monarchii wymaga 15 POP i 4 obywateli, w wybranych centrach 7 POP i 2 obywateli. Progi i lista COURTS w demography.py to założenia projektowe, bez automatycznego przyznania elit wszystkim stolicom.
- Egipt 4646, Babilonia 3445, Hatti 3073, Asyria 2198, Elam 1046. Liczebność nie zmieniła się. W Per-Ramesses 11 → 17, w Mykenach 5 → 8, w Hattusie 13 → 16, w Aszur 18 → 21, w Babilonie 15 → 18, w Suzie 24 → 25. Mykeny i Per-Ramesses pozostają osadami do osobnej decyzji o urbanizacji. Nie zmieniano praw, gospodarki ani wojska. Zmiany klas mogą wpływać na dochody, badania, mobilizację i późniejszą asymilację.

## Skala i źródła

Jednostka 50 osób na POP dotyczy dotychczasowych opracowań lokalnych. W NY_WORLD_MASTER.csv 563 pola mają niski poziom pewności i status projektu. Wariant 50 daje na nich 5819 POP wobec 3263 w kompilacji, czyli różnicę 2556. Nie łączyć automatycznie tych dwóch modeli. Dla pozostałych 6451 pól brak porównywalnego oszacowania w tym arkuszu. 43727 POP nie stanowi oszacowania liczby ludzi w historycznym świecie. Brak podstaw, by nadać wszystkim polom mnożnik 50 i opublikować wynik jako spis ludności.

Kontekst do doboru wybranych siedzib, bez wyprowadzania liczebności z opisów zabytków:
- [UCL • projekt Pi-Ramesse, s. 22](https://www.ucl.ac.uk/engage/media/2627/download?inline=#page=22)
- [UNESCO • Mykeny i Tiryns](https://whc.unesco.org/en/list/941)
- [UNESCO • Hattusa](https://whc.unesco.org/en/list/377/)
- [UNESCO • Aszur](https://whc.unesco.org/en/list/1130/)
- [The Met • świat mykeński i Pylos](https://www.metmuseum.org/essays/mycenaean-civilization)
- [Encyclopaedia Iranica • Elam](https://www.iranicaonline.org/articles/elam-i/)

## Kontrola i następne kroki

Osobna kompilacja 325 plików. Zweryfikowano plan względem zbudowanych grup, pliki poza zakresem, sumy dla kombinacji państwo × region × kultura × religia, niezmienione rangi i stolice. Nie uruchamiano Imperatora. Konieczne testy nowej kampanii, zmian klas po pierwszym miesiącu i roku, żywności, stabilności i mobilizacji. Sprawdzić również odziedziczone ostrzeżenia kulturowe z cultures.csv. Kolejny etap to odrębne przedziały regionalne na podstawie powierzchni zasiedlonych, zagęszczenia i zaplecza wiejskiego, najpierw delta i dolina Nilu oraz Mezopotamia. Bez automatycznej zmiany populacji chronionych plemion.

Z katalogu genesis-rc, BEFORE to skompilowana wersja 07 bez 08, BAR to katalog moda 2448788091, BASE to NY_Tribes_preview, AFTER nowy katalog. Pierwsze polecenie tylko przy regeneracji. Warstwa 08 musi być po 07, przed normalizacją i warstwami Muse. Zweryfikować ponownie po integracji.

    python atlas/demography.py BEFORE/NY_Genesis_RC BAR
    python install.py --base BASE --dest AFTER
    python atlas/demography.py BEFORE/NY_Genesis_RC BAR AFTER/NY_Genesis_RC
    python -m unittest discover -s atlas

Raport lokalny obejmuje mapę Atlas.html, zestawienia world.csv, regions.csv, areas.csv, countries.csv oraz rejestr moves.csv i porównanie model50.csv. W moves.csv wpis seat przesuwa jeden POP, pozostałe wpisy są zmianą klasy w obrębie pola. Populacja przed i po jest liczona z kompilacji.
