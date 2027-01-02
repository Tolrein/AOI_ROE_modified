# Nachalat Yahweh — Claude Code, zadanie 001

Pracuj lokalnie na ny-claude-diagnostics od cc4a2f3. Przeczytaj AGENTS.md i dostępne zasady projektu. Codex rozwija religię, Muse panel i konfederację. Twoim zadaniem jest wyjaśnienie rozbieżności rodów i urzędów w Imperator 2.0.5 oraz dodanie powtarzalnej diagnostyki do NY_Test.

## Odtworzenie w PowerShell z katalogu tego pliku

    python -B -X utf8 genesis-rc/diagnostics/audit.py "../OfficeFix/seed38d/save games/autosave.rome" "../Micpa38/sync_git/NY_Genesis_RC"
    python -B -X utf8 genesis-rc/diagnostics/audit.py "../OfficeFix/religion02/save games/autosave.rome" "../OfficeFix/religion02-build/NY_Genesis_RC"

Kod wyjścia 1 przy JSON z issues oznacza wykryte różnice. Wyniki referencyjne znajdziesz w ../ClaudeEvidence/control.json i core.json. Obie próby z 1693.3.1 Y.F.F. (1207 p.n.e.) dają 98/108 rodów, 19/19 tronów i odpowiednio 32/36 oraz 29/36 urzędów. Wcześniejszy odczyt core z lutego dał 108/108 i 36/36. Nie zakładaj dostępności lutowego zapisu. Sprawdź zgodność każdej bazy z zapisem. To niezależne kampanie, więc różnica nie dowodzi wpływu religii.

## Kryteria odbioru

1. Zweryfikuj surowe bloki postaci, krajów, rodów i urzędów względem parsera. Porównuj trwałe klucze i TAG, nie same numery silnika między kampaniami. Sprawdź szczególnie starszego Zabulona N10.
2. Dodaj do genesis-rc/diagnostics osobny skrypt porównawczy zgodny z NY_Test. Wypisz CSV i JSON per TAG, osoba, urząd lub ród, wartość oczekiwana, odczytana, dowód, klasyfikacja. Rozróżnij błąd parsowania, brak danych, wadliwy setup, potwierdzoną zmianę w kampanii i przyczynę nieustaloną. Nie przypisuj zmiany AI bez dowodu.
3. Nie osłabiaj dotychczasowych asercji. Dodaj małe testy syntetyczne zmiany ID, wakatu, zmiany rodu i braku sekcji. Jeżeli wykryjesz błąd diagnostyki, popraw go minimalnie i pokaż wynik przed i po. Przy błędzie scenariusza zaproponuj poprawkę do osobnej akceptacji.
4. Przygotuj raport CLAUDE_001.md z komendami, listą rozbieżności wspólnych i unikalnych, ograniczeniami i potrzebnymi dalszymi próbami. Oddziel analizę zapisów od testów w grze. Podpisz zmiany w genesis-rc/CHANGELOG.md jako Claude Code. Zakończ lokalnym commitem i podaj hash.

## Granice zadania

Czytaj istniejące zapisy i instalacje bez modyfikacji. Nie uruchamiaj gry w aktywnym profilu. Nie zmieniaj BAR, Better UI, generatora, GUI, warstw Muse, religii, mapy, demografii, kultur, mechanik ani dat. Nie dodawaj do Git zapisów gry ani prywatnych ścieżek. Bez push, merge, Workshop i zmian innych gałęzi.
