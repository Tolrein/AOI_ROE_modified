# Religia C — rdzeń

Buduj przez install.py na świeżą instalację. Zachowaj katalog religion_core obok instalatora. Zacznij nową kampanię, starych zapisów nie migrujemy. Nazwy zmiennych dla panelu są w DANE_PANELU.md, dane w catalog.json, logika w mechanics.py.

## Etapy

| Etap | Dozwolone wybory |
|---|---|
| I Politeizm | Kulty kananejskie regionu, 6 epitetów Ela, Nechusztan (Juda, Symeon) i tylko 4 epitety Jahwe: Gibbor, Cewa'ot, Nissi, Jire |
| II Jahwizm | 10 epitetów Jahwe, 6 Ela, Nechusztan. Po reformie Jahwe ma ponad połowę udziałów wierzeń |
| III Monolatria | Tylko epitety Jahwe. Nechusztan znika |
| IV Judaizm | Cztery błogosławieństwa |

Przejście wymienia w panteonie tylko kulty, których nowy etap nie dopuszcza.

## Odnowienie przymierza

Decyzja lub przycisk panelu. Wymaga wierności i centralizacji (45/20, potem 65/50 i 80/70), arcykapłana, własnego sanktuarium, pokoju, stabilności 40 i 50 wpływów. Trwa 50 miesięcy i stoi w miejscu przy wakacie arcykapłana. Na końcu wydarzenie pozwala przyjąć nowy etap (−5 stabilności) albo odłożyć go do połowy postępu. AI może zaczynać kolejne reformy dopiero od 1040, 750 i 500 p.n.e. Gracza data nie ogranicza.

## Zmiany miesięczne

Wierność rośnie dzięki arcykapłanowi, sanktuarium, Arce, miastom lewickim i epitetom Jahwe w panteonie, a spada przez kulty kananejskie. Centralizację wspierają sanktuarium, Szilo i wierność, a osłabiają wyżyny. Każdy etap ma górny limit. Udziały przesuwają się parami, więc suma zostaje równa 100. Wartości na razie tylko sterują reformami, nie dają własnych premii.

## Dane wspólne

Arka zaczyna w Szilo. Właściciel prowincji decyduje, czy jest u czcicieli Jahwe. Transferu wojennego jeszcze nie ma. Lewici nie są państwem. Ich pozycja zależy od 7 miast lewickich i Arki i jest taka sama dla wszystkich plemion.

## Źródła i interpretacja

- Nechusztan: 2 Krl 18,4 łączy go z kultem w Judzie do czasów Ezechiasza. Miedziany wąż z Timny (XIII–XII w. p.n.e.) pokazuje podobny symbol w regionie, nie ten sam przedmiot. Obecność u Symeona i start w jego panteonie to interpretacja (Negew, Lb 21).
- Dagan w ekonomii Judy: nazwa Bet-Dagon w Joz 15,41, dla Asera Joz 19,27. Lokalny kult jest wnioskiem z nazwy.
- Szilo: warstwa Iron I jest potwierdzona, jej charakter kultowy jest dyskutowany. Obecność Arki to tradycja biblijna.
- Nebo jako sanktuarium Rubena: stela Meszy (IX w. p.n.e.) wymienia tam naczynia Jahwe. Dla 1207 p.n.e. to ekstrapolacja.
- Miasta lewickie: lista z Joz 21 i 1 Krn 6 jest późniejsza niż 1207 p.n.e.
- Każde sanktuarium ma w katalogu pole sanctuary_basis: tradycja, epigrafika lub interpretacja.
- Profile, liczby i daty AI to propozycje do balansu, nie dane historyczne.

## Testy

    python -B -X utf8 -m unittest test_religion
    python -X utf8 stage_lab.py SCIEZKA_DO_BUDOWY NOWY_KATALOG

Druga komenda uruchamia grę bez grafiki na kopii moda z wymuszonymi przejściami do etapów II–IV i sprawdza każdy miesięczny zapis.

Wynik z 2027-01-02, Imperator 2.0.5 bez grafiki: siedem miesięcznych zapisów bez różnic i bez wpisów ny_rel w error.log. Juda przeszła do etapu II przez warunki, reformę i wydarzenie. Symeon doszedł do III i stracił Nechusztana, Efraim do IV. Państwo spoza N01–N12 po zmianie religii dostało dane i mogło wybierać bóstwa. Arcykapłan zmieniony przez AI w N11 zgadzał się z urzędem.

Wierność, centralizację i postęp Judy test ustawiał ręcznie, a Symeona i Efraima przesuwał efektem. Nie sprawdzono tempa zmian w długiej kampanii, decyzji AI, rzeczywistego buntu ani ekranu gry.

## Ograniczenia

Kampania uruchomiona parametrem -play (tak działa NY_Test) pomija on_game_initialized, więc dane pojawiają się dopiero po pierwszym miesiącu, a asercje religii dla zapisu 1693.2.1 są wtedy pomijane z adnotacją. Zwykły start z lobby wywołuje ten sam efekt pierwszego dnia, co pokazują inne zmienne startowe w zapisach gracza. Samej religii w starcie z lobby jeszcze nie sprawdzono.

Ikona Nechusztana to przebarwiona ikona Eszmuna, a Dagan korzysta z ikony BAR. Obie czekają na grafikę. W Monolatrii jest jedno bóstwo ekonomii i jedno płodności.
