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

### NY_EventTester (Muse AI i Codex)

W NY_Test wybierz Scenariusze. Przycisk kopiuje komendę do użycia na kopii zapisu w trybie debug. Oczekiwany efekt wymaga sprawdzenia w grze. Program nie wysyła poleceń do konsoli.
Analiza ręczna i automatyczna tworzą NY_events.txt i NY_balans.csv dla jednego zapisu. Puste komórki oznaczają brak odczytanej wartości. Trafienia w logu wymagają oceny. Sam znacznik nie dowodzi wykonania wydarzenia.
Samodzielnie uruchom `python NY_EventTester.py zapis.rome error.log` w katalogu przeznaczonym na wyniki. Powtórzenie nadpisuje oba pliki w tym katalogu.
