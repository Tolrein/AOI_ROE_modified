# Engine Lab 0.2 — sesja MAM

Uruchom grę 2.0.5 z lokalną gałęzią ny-engine-lab i -debug_mode. Włącz wyłącznie lokalny mod. Rozpocznij nową kampanię Judą (MAM), zatrzymaj czas, sprawdź istnienie niezależnej Samarii (MAN) i zapisz stan wyjściowy. Otwórz konsolę i wpisz `event ny_lab.1`. Kategorie i przyciski powrotu prowadzą do wszystkich testów. Wyniki pokazują ostatnią asercję w danej kategorii. Zrób zrzut po każdym podteście.

| ID | Czynność | Co sprawdzić |
|---|---|---|
| E01 | Utwórz, obejrzyj w dyplomacji, rozwiąż sojusz laboratoryjny | Obustronny traktat pojawia się i znika. Istniejący wcześniej sojusz blokuje próbę tworzenia. |
| E02 | Zaproś, odmów, zaproś ponownie, zaakceptuj, wystąp | Po odmowie oba państwa pozostają poza związkiem. Po akceptacji oba mają członkostwo. |
| E10 | Po wystąpieniu wyślij niski poziom zaufania i zagrożenia, następnie wysoki poziom zaufania. Powtórz po wystąpieniu dla wysokiego zagrożenia | MAN odrzuca pierwszy wariant i przyjmuje drugi. Członek potwierdza udział. Odczekaj na odpowiedź SI. |
| E05 | Przy dwóch członkach potwierdź mobilizację | Po jednej rzeczywistej jednostce w każdej stolicy. Porównaj stan obu armii przed i po. |
| E07/E08 | Wpisz i sprawdź oba znaczniki | Władca i stolica przechowują wartość 42 we własnych zakresach. |
| E06 | Włącz panel, zamknij zdarzenie, otwórz wojsko i kliknij licznik | Kliknięcie zwiększa wartość i otwiera ponownie E06. Wybierz sprawdzenie. |
| E09 | Włącz zegar, puść grę na co najmniej 31 dni, sprawdź licznik i zatrzymaj zegar | Oczekiwany dodatni licznik. Po zatrzymaniu kolejna zaplanowana aktualizacja wygasa. |
| E04 | Powołaj sędziego, odwołaj go, powołaj ponownie i sprawdź po ponad 30 dniach | Osoba musi być dorosła i różna od władcy. Ostatnie sprawdzenie wykrywa brak aktualnego mandatu. |
| E12 | Mając członkostwo, znaczniki E07/E08 i tego samego władcę oraz stolicę, uzbrój test. Zapisz grę, wczytaj ten zapis i wybierz weryfikację | Asercja odczytuje zapisane dane MAM, MAN, osoby i terytorium. Do menu wróć przez licznik panelu i powrót lub ponownie wpisz komendę. |
| E03/E11 | Zrób oddzielny zapis. Przyjmij nowy ustrój, obejrzyj prawa, urzędy i pobór. Następnie wybierz E11 | Oczekiwany typ tribal, następnie niezależna monarchia z zachowanymi terytoriami i wartością kontrolną. |

Na końcu otwórz Results. Zapisz widoczne PASS/FAIL, tag, datę, wersję, stan przed/po i error.log przed kolejnym uruchomieniem. Reset usuwa dane testowe w aktualnych zakresach. Aby cofnąć armię, zmianę ustroju i skutki upływu czasu, wczytaj stan wyjściowy.
