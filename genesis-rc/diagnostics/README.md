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
    python -m PyInstaller --onefile --windowed NY_Test.py
    python -m PyInstaller --onefile --windowed NY_AutoTest.py

## Test tekstowego zapisu

    python audit.py SCIEZKA_DO_ZAPISU SCIEZKA_DO_NY_Genesis_RC

Kod wyjścia 1 oznacza różnice względem startu. Obsługiwany jest zapis tekstowy 2.0.5 i archiwum z tekstowym gamestate. Dla modów zmieniających obsadę zaktualizuj bazę odniesienia. Nie wstawiaj do repo zapisów, pełnych logów ani prywatnych konfiguracji.
