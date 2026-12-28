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

## Automatyczny E02

Na pauzie jako MAM wpisz raz `event ny_lab.202` albo wybierz automatyczny test w menu E02. Wymaga dwóch niezależnych państw bez członkostwa i zaproszenia. SKIP zachowuje wcześniejszy wynik. Wpisy NYLAB_E02 w logach obejmują zaproszenie, odmowę, ponowienie, przyjęcie i wystąpienie. END PASS wymaga przejścia wszystkich pięciu kontroli. Test korzysta z tych samych efektów co opcje ręczne. W przypadku FAIL wczytaj zapis sprzed próby. Przed zamknięciem gry uruchom tools/Collect-E02.ps1, aby zachować oznaczone wpisy i cały error.log.

## Wspólny przebieg E01–E12

Zrób osobny zapis przed startem. W menu wybierz Run all E01-E12 / resume albo wpisz `event ny_lab_run.1`. Start wykonuje nieodwracalne dla bieżącej sesji czynności, w tym mobilizację i dwie zmiany ustroju. Pakiet obsługuje także istniejące obustronne członkostwo. Przy istniejącym sojuszu pomija E01, przy wcześniej oznaczonych kontyngentach pomija E05. Zamknij inne okna zdarzeń laboratoryjnych przed startem. W trakcie przebiegu korzystaj wyłącznie z jego instrukcji.
1. Otwórz okno wojskowe i kliknij licznik. Uruchamia rzeczywisty test GUI, zegar i głosowania SI Samarii.
2. Zamknij instrukcję i odblokuj czas na 35 dni. Wyniki obejmują powołanie, odwołanie i wygaśnięcie mandatu, impuls 30-dniowy i serię odpowiedzi MAN. Niekompletna odpowiedź SI w terminie daje FAIL.
3. Na ekranie zapisu zamknij okno, zapisz, rzeczywiście wczytaj ten zapis i ponownie otwórz Run all / resume. Wybierz weryfikację E12. Stan przebiegu jest zapisany w kraju. Gra polega na potwierdzeniu gracza, że wczytał zapis.
4. Results zawiera wyniki według kategorii. Jedno wykonanie na kopię kampanii. Aby powtórzyć całość lub cofnąć skutki, wczytaj zapis sprzed startu. Po zakończeniu uruchom tools/Collect-EngineLab.ps1, aby zebrać wpisy NYLAB_ALL i error.log. Jeśli gra po wczytaniu utworzyła nowy log, wcześniejsze wpisy mogą być niedostępne. Podsumowanie wyników w kraju przetrwa wczytanie.
