# Era Szofetim 0.3 — stan implementacji i prób

## Model kampanii

Państwo członkowskie przechowuje odwołanie do siedziby w ny_conf_seat. Siedziba prowadzi indeks ny_conf_roll dla GUI i głosowań. Rada rozpoznaje stary dwustronny zapis ny_conf_compact podczas otwierania lub dorocznego przeglądu. Siedziba rozwiązuje przymierze przy własnym wystąpieniu. Państwo spoza przymierza może założyć radę lub zaproponować przyjęcie przez dyplomację. Po uchwale zaproszone państwo odpowiada samodzielnie.

W danej chwili trwa jedna sprawa. Zgłaszający popiera ją automatycznie. Termin wynosi 30 dni. Liczymy wszystkich uprawnionych. Wstrzymanie i brak odpowiedzi mają odrębne oznaczenia. Większość oznacza ponad połowę członków, dwie trzecie zaokrąglamy w górę, jednomyślność wymaga wszystkich głosów za. Przy trzech członkach większość i dwie trzecie wymagają dwóch głosów. Mandat Szofeta trwa 365 dni. Miesięczny przegląd sprawdza jego ważność. Kontyngent kosztuje 5 złota i 0,5 jednostki zasobu manpower.

Wynik gotowości do integracji łączy spójność, tożsamość, centralizację, odwrotność autonomii, zagrożenie i poparcie monarchii z wagami 25/20/20/15/5/15. Debata nad monarchią i mandat ofensywny zapisują decyzje polityczne. Wypowiedzenie rzeczywistej wojny podlega zwykłej dyplomacji. Progi i długość mandatów to założenia rozgrywki. Inspiracją dla urzędu są tradycje o sędziach.

## Próby

1. Na kopii zapisu Judy otwórz Nation Overview → Confederation. Porównaj stan po migracji ze starym zapisem. Otwórz Samarię przez herb i sprawdź przynależność w Foreign Relations.
2. Zaproponuj wybór Szofeta. Sprawdź kandydata, głos zgłaszającego i głos drugiego członka. Po ponad 30 dniach porównaj protokół z obsadą urzędu. Przy dwóch członkach jeden głos za jest niewystarczający.
3. Zaproś trzecie i czwarte państwo. Sprawdź odmowę, przyjęcie, próbę podwójnego członkostwa, wykluczenie, wystąpienie i utratę siedziby. Powtórz po zapisie podczas otwartego głosowania.
4. Przetestuj odmowę kontyngentu na poziomach integracji 1 i 3, braki środków, śmierć i uwięzienie Szofeta. W wieloletniej symulacji sprawdź częstość uchwał AI, każde z czterech zagrożeń, skutki odpowiedzi i wyciszenie.
5. Otwórz diagnostykę przez konsolę poleceniem event ny_era.99. Dotychczasowy Engine Lab jest dostępny z tego menu.

## Wyniki i ograniczenia

Zrzuty użytkownika z 14–15 maja 437 pokazują listę Judy i Samarii z herbami, dwóch członków, spójność 50, poziom integracji 1, wakat, wniosek o wybór Szofeta i otwarte opcje głosowania. Dyplomacja Samarii pokazuje własną konfederację. Użytkownik potwierdził wcześniej zachowanie dwustronnego przymierza po wczytaniu. Kod opisowych etykiet dodano po wykonaniu zrzutów.

Test offline sprawdza 25 par gracz–cel, powiązania scripted GUI, nawiasy GUI i nagłówek DDS. Podczas rozruchu Imperator 2.0.5 zamontował lokalny mod i zarejestrował 18 wydarzeń ny_era. Próba ujawniła niedozwolone operatory progów, które zastąpiono porównaniem obliczonego marginesu do zera. Pierwsze uruchomienie zakończyło się wyjątkiem C0000005; kolejne dotarło do działającego okna gry. Brak wyniku pełnej symulacji, wyborów, kryzysów i ponownej regresji E01–E12 na wersji 0.3. Podstawowa instalacja gry nie zawiera polskiej lokalizacji.

Wspólna obrona wystawia płatne oddziały poszczególnych państw. Mandat ofensywny i karta monarchii mają charakter polityczny. Do dalszej weryfikacji pozostają prezentacja obcej rady, tooltip wieloczłonowy, odświeżanie indeksu po aneksji oraz przebieg migracji w dużej kampanii.

## Kolejna próba użytkownika — rada dwóch państw

Ekran rady pokazał odrzucenie przy podziale głosów 1:1 oraz przyjęcie przy dwóch głosach za. Protokół wyświetlił przyjęcie uchwały. Kolejny zrzut pokazał Marę Davidid (ID 7651) w sekcji Szofeta wraz z jej portretem i kartą postaci. Potwierdzono angielskie etykiety głosów i wyników. Trwałość obsadzonego urzędu po wczytaniu i wygaśnięcie mandatu wymagają osobnych prób. Po teście powiększono miejsce na portret i podpis; nowy odstęp sprawdzono statycznie.
