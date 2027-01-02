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

## Kto ma reformy

Reformy działają tylko dla religii ny_yahweh („El and Early Yahweh”). Inne religie zostają bez zmian. BAR usunął decyzje o zmianie religii z podstawowej gry, dlatego core dodaje jedną: `ny_rel_embrace_yahweh`, z warunkami z oryginału (200 wpływów, poparcie władzy, dorosły wyznawca w państwie i odpowiedni udział ludności). AI bierze ją pod uwagę, gdy religia Jahwe dominuje w stolicy.

- Nowe państwo, także po buncie, wybiera etap w wydarzeniu `ny_rel.10`, najwyżej do etapu, na którym jest teraz któreś żyjące plemię Izraela. Gdy żadne nie wyszło poza etap I, wydarzenia nie ma i państwo zaczyna od I. Judaizm jest więc zamknięty, dopóki nie przyjmie go plemię.
- AI przyjmuje etap plemienia, które jest jego zwierzchnikiem, sojusznikiem albo ma o nim opinię co najmniej 50. Bez takiego plemienia wybiera etap I.
- Ten sam limit obejmuje późniejsze reformy. Gdy plemię na danym etapie zniknie w trakcie, reforma stoi w miejscu. Państwo nie traci etapu, który już przyjęło.
- Plemię Izraela, które porzuci religię, traci trwającą reformę, a po powrocie wraca do swojego etapu. Inne państwo po powrocie wybiera od nowa.
- Izrael to N01–N12 oraz państwo, które powstało z plemienia przez zmianę tagu (1IR, 1JU). Trzyma to zmienna `ny_rel_israel`.

Zasadę limitu ustalił Michał. Wybór AI, limit późniejszych reform i powrót są propozycją.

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

Próba nawróceń z 2027-01-02: dziewięć zapisów bez różnic i bez wpisów ny_rel w error.log. Przed wejściem Efraima w etap IV judaizm był zamknięty dla innych, potem się otworzył. Q41, zrobione poddanym Efraima, po nawróceniu samo wybrało etap IV. Aser po porzuceniu religii i powrocie odzyskał etap II. Dan po zmianie tagu na 1IR zachował znacznik Izraela. Efekt decyzji wywołał test, więc jej warunków i decyzji AI nie sprawdzono.

Wierność, centralizację i postęp Judy test ustawiał ręcznie, a Symeona i Efraima przesuwał efektem. Nie sprawdzono tempa zmian w długiej kampanii, decyzji AI, rzeczywistego buntu ani ekranu gry.

## Ograniczenia

Kampania uruchomiona parametrem -play (tak działa NY_Test) pomija on_game_initialized, więc dane pojawiają się dopiero po pierwszym miesiącu, a asercje religii dla zapisu 1693.2.1 są wtedy pomijane z adnotacją. Zwykły start z lobby wywołuje ten sam efekt pierwszego dnia, co pokazują inne zmienne startowe w zapisach gracza. Samej religii w starcie z lobby jeszcze nie sprawdzono.

Ikona Nechusztana to przebarwiona ikona Eszmuna, a Dagan korzysta z ikony BAR. Obie czekają na grafikę. W Monolatrii jest jedno bóstwo ekonomii i jedno płodności.
