# NY Test • pełny test automatyczny

Uruchom NY_Test_Auto.exe. Zamknij wcześniej grę i poprzednie testery. Steam ma być zalogowany. Wybierz kraj (domyślnie N01, Juda) i pozostaw opcję „Z grafiką” albo odznacz ją dla szybszego testu.

- „Pełny test • obecny mod” rozpoczyna test bez reinstalacji.
- „Instaluj ZIP i wykonaj pełny test” najpierw sprawdza i instaluje paczkę Muse.
- Nie klikaj Play. Launcher Paradox otwiera się przez Steam, chyba że jest już uruchomiony. Tester uruchamia grę bezpośrednio z parametrami kampanii, osobną konfiguracją i miesięcznym autozapisem. Używa Better UI, BAR i Genesis RC.
- Po pierwszym autozapisie tester analizuje kampanię, kończy własny proces gry i wyświetla raport. Launcher zostaje otwarty. STOP kończy próbę. Limit oczekiwania na autozapis wynosi 8 minut.
- Raporty, logi i zapisy każdej próby pozostają w Dokumenty/NY_AutoTest_logi/NY_*. Jedna próba może zajmować ponad 50 MB. Wyniki porównują stan po miesiącu z obsadą startową. Nie jest to analiza wizualna.
- Ręczne tryby opisano poniżej.

# NY Test + AutoTest

Na Windows uruchom NY_Test.exe. Potrzebujesz lokalnego instalatora genesis-rc w folderze mod, NY_Tribes_preview, gry, BAR i Better UI oraz Pythona 3.10+ dostępnego jako python. Instalacja nie zmienia oryginałów gry. Przed podmianą zamknij grę.

1. Wybierz „Graj na obecnej wersji” dla już zainstalowanego Genesis albo „Instaluj i testuj” dla najnowszego NY_paczka*.zip z Pobranych. Możesz wskazać inny ZIP ręcznie. Sprawdź nazwę przed instalacją.
2. Instalator czyta warstwy genesis*.json i obsługiwane pliki DDS. Stare, rozpoznane po SHA-256 warstwy Muse są już zawarte w RC. Nowe warstwy muszą być zgodne z bazą. Nie uruchamia skryptów BAT ani programów z archiwum. W razie konfliktu porównaj zmiany z aktualną gałęzią. Kopie moda i deskryptora są w Imperator/NY_backups.
3. W launcherze kliknij Play i rozpocznij nową kampanię. Pozostaw NY Test otwarty. Na pauzie wykonaj ręczny zapis tekstowy .rome w trybie debug. Po ustabilizowaniu pliku program automatycznie analizuje pierwszy nowy ręczny zapis. Nie zamyka gry w tym trybie. Nie używaj zapisów binarnych ani chmurowych.
4. W Dokumenty/NY_AutoTest_logi znajdziesz NY_raport_codex.txt i NY_audit.json. Późniejsze sukcesje i zmiany w AI mogą odbiegać od obsady startowej. Bieżący error.log może pochodzić z innego uruchomienia.
5. Możesz też wybrać istniejący zapis. Opcjonalny tryb zapisu kliknięciami wymaga kalibracji. Po uruchomieniu tego trybu przełącz się do gry w ciągu 5 sekund. Tylko ten tryb zamyka grę po analizie.

Przywrócenie wersji wymaga zamknięcia gry i przeniesienia bieżącego katalogu NY_Genesis_RC oraz pliku NY_Genesis_RC.mod poza mod. Skopiuj oba elementy z wybranej kopii do mod.

## Kompilacja z katalogu diagnostics

    python -m pip install pyinstaller psutil pillow
    python -m PyInstaller --onefile --windowed --name NY_Test_Auto NY_Test.py
    python -m PyInstaller --onefile --windowed NY_AutoTest.py

## Test tekstowego zapisu

    python audit.py SCIEZKA_DO_ZAPISU SCIEZKA_DO_NY_Genesis_RC

Kod wyjścia 1 oznacza różnice względem startu. Obsługiwany jest zapis tekstowy 2.0.5 i archiwum z tekstowym gamestate. Dla modów zmieniających obsadę zaktualizuj bazę odniesienia. Nie wstawiaj do repo zapisów, pełnych logów ani prywatnych konfiguracji.

## Kontrola pojemności TAG

Raport z pełnego testu pokazuje osobno liczbę asercji TAG_LIMIT, liczbę państw z bazy zapisu, maksymalny ID i limit ustawiony przez NY. Ostatnie trzy liczby opisują zapis, a nie wszystkie tymczasowe identyfikatory użyte przez silnik. Asercja pozostaje widoczna nawet przy pełnej zgodności obsady.

### NY_EventTester w NY_Test • Muse AI i Codex

Otwórz Scenariusze. Sprawdź najnowszy zapis lub wskaż własny. Wybierz plemię i scenariusz, wklej skopiowaną komendę do konsoli debug na kopii kampanii. Wykonaj opisane kroki. Zapisz grę, kliknij Po i wskaż późniejszy zapis tej samej kampanii. Potwierdź wykonanie i obserwację oddzielnie. Tester odrzuca ten sam stan oraz cofnięcie daty. Nie potrafi zagwarantować wspólnego pochodzenia dwóch różnych zapisów.

- Dla ny_def.20 oczekuje +2 Cohesion, dla ny_def.22 −10 Trust. Zapisz od razu po zdarzeniu, bo inne zmiany liczą się do różnicy. Brak liczb daje BRAK DANYCH.
- ny_def.21 ma wyłącznie potwierdzenie wizualne. Wymuszenie wydarzenia nie sprawdza jego naturalnego wyzwalacza.
- Próby 4 i 5 wymagają nowego znacznika zwołania u Judy lub siedziby. Próba 5 wymaga również mandatu. To test znaczników i obserwacji, bez oceny uczestnictwa wszystkich sojuszników.
- W Dokumentach w NY_AutoTest_logi znajduje się wspólny NY_balans.csv, a w scenario_* porównanie, oba stany i trafienia logu. Puste komórki oznaczają brak zmiennej. Zero typu value jest odrębną wartością. Historia głosowania zawiera ostatni wynik i liczniki, nie wszystkie głosowania między zapisami.
- Log pochodzi z profilu zapisu i może dotyczyć innej sesji. Dla luźnego pliku poza save games tester nie dobiera obcego logu. Możesz wskazać pliki przez python NY_EventTester.py zapis.rome error.log.
- Dla niestandardowego profilu ustaw NY_USERDIR na katalog z save games i logs. Przy wielu instalacjach ustaw NY_IMPERATOR_EXE na pełną ścieżkę do imperator.exe. Scenariusze nie wymagają uruchamiania gry przez tester.

### Micpa • Codex

Po przyjęciu plemion przeanalizuj zapis ręcznie. Pierwszy automatyczny zapis może poprzedzać Micpę. Micpa.csv pokazuje osobno stan bieżący, flagę ny_seed_v2 oraz migawkę startową. PASS wymaga poprawnej migawki i flagi. FAIL oznacza niezgodność, OUT brak członkostwa, MISSING brak kraju, NO_SNAPSHOT brak obu wartości początkowych, np. przy starszym zapisie lub innej drodze przyjęcia. Nie resetuj istniejących kampanii. W katalogu diagnostics uruchom `python -B -m unittest test_events test_mizpah`. Budowa aplikacji Windows z zainstalowanymi zależnościami odbywa się przez `python -m PyInstaller --onefile --windowed --name NY_Test_Auto NY_Test.py`.

### Rody i urzędy • Claude Code

`python -X utf8 roster_diff.py ZAPIS BAZA [--porownaj ZAPIS2 BAZA2] [--out KATALOG]` wyjaśnia różnice, które audit.py tylko zlicza. Osoby dopasowuje po kluczu ny_bg i dacie urodzenia, państwa po TAG, więc numery silnika mogą się różnić między kampaniami. NY_Test zapisuje ten sam wynik jako rody_urzedy.csv i rody_urzedy.json w katalogu próby.

- ZMIANA_W_KAMPANII: zapis zawiera datowany ślad zmiany. Kolumna przyczyna podaje family_events.7, śmierć poprzednika albo „nieustalona”.
- PRZYCZYNA_NIEUSTALONA: wartość jest inna, ale brakuje datowanego śladu.
- BRAK_DANYCH: brak sekcji, państwa lub osoby. BLAD_PARSOWANIA: uszkodzone albo sprzeczne odwołania w zapisie. WADLIWY_SETUP: sprzeczność w plikach bazy.
- „FAIL parserów” oznacza inny wynik niż w audit.py i wymaga sprawdzenia przed użyciem raportu.

Testy: `python -B -X utf8 -m unittest test_events test_mizpah test_roster`.
