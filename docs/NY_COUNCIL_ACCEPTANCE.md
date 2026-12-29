# Nachalat Yahweh — odbiór konfederacji

Punkt wyjścia to ny-representation po pobraniu 60aeedd. Wykonaj osobne próby w Imperator: Rome 2.0.5 z lokalnym modem. Rozpocznij jako Juda na pauzie, wpisz **event ny_sandbox.1** i zapisz stan A. Oczekuj 7 państw i 21 mandatów (2, 3, 2, 1, 4, 6, 3). Wracaj do A przed każdym niezależnym testem. Używaj osobnej kampanii, ponieważ inicjalizacja zwalnia Hamat z zależności, a komendy 9 i 11 zabijają postać. W razie blokady sprawdź NYSB w logach. Każdy wariant 4–13 wymaga flagi Sandboxa na siedzibie MAM oraz braku zwykłej uchwały.

| Próba | Czynność i oczekiwany wynik |
|---|---|
| 1. Pierwsza tura | event ny_sandbox.4 daje MAI wszystkie głosy. Sprawdź 21/21, 7/7 i turę 1. Zapisz stan B po zamknięciu powiadomienia. |
| 2. Dogrywka | event ny_sandbox.5 rozkłada głosy 9 do 9. Finaliści to MAF i MAI. Sprawdź listę, oddaj głos i sprawdź blokadę powtórnego wyboru. event ny_sandbox.2 uruchamia rozliczenie z AI. |
| 3. Wyeliminowany kandydat | event ny_sandbox.8 wstawia nieprawidłowe głosy na MAN. Sprawdź wpis NYSB eliminated MAN received zero i brak MAN na liście. Wróć do A. |
| 4. Remis mandatów | event ny_sandbox.6 rozstrzyga kontrolowane 9:9. MAF ma trzy popierające państwa wobec dwóch dla MAI. Oczekiwany MAF. |
| 5. Równa liczba państw | event ny_sandbox.7 daje finalistom po 3 mandaty od jednego państwa. Oczekiwany MAI (29 terytoriów wobec 15). |
| 6. Śmierć finalisty | event ny_sandbox.5, następnie event ny_sandbox.9 jeden raz i event ny_sandbox.2. Sprawdź objęcie urzędu przez pozostałego finalistę. |
| 7. Obaj nieuprawnieni | event ny_sandbox.5 i event ny_sandbox.10 symulują utratę obu rejestracji. event ny_sandbox.2 powinien otworzyć nową pierwszą turę. |
| 8. Śmierć Szofeta | Ze stanu B event ny_sandbox.11. Sprawdź wakat, wybory i brak automatycznego dziedziczenia. event ny_sandbox.3 symuluje sam wakat. |
| 9. Zmiana składu | Ze stanu A event ny_sandbox.12. Sprawdź wyjście MAP, anulowanie tury, sześciu członków i 18 mandatów. Wznów na miesiąc i sprawdź nową listę. |
| 10. Uchwała | Z B wybierz Propose a resolution i Common defence. Sprawdź sponsora, termin i sumę czterech kategorii równą 21. Zgłaszający popiera automatycznie. Odczekaj 31 dni. |
| 11. Reforma | Z B event ny_sandbox.13 ustawia poziom 2. W Laws zaproponuj równe mandaty. Przed zamknięciem pozostaje 21 mandatów. Zmiana wymaga co najmniej 14 mandatów i 4 państw. Po przyjęciu sprawdź 7 mandatów. |
| 12. Trwałość | Zapisz osobno dogrywkę po oddaniu głosu, aktywną uchwałę i obsadzony urząd. Po wczytaniu porównaj finalistów, wagi, licznik, możliwość głosowania i tożsamość Szofeta. |
| 13. Alerty | Z A kliknij alert, oddaj głos. Przez event ny_sandbox.5 rozpocznij kontrolowaną dogrywkę, sprawdź powrót alertu i zniknięcie po głosie. Przy uchwale innego państwa sprawdź przejście do Voting i wygaśnięcie po wstrzymaniu. Wakat sprawdź po oddaniu głosu przed instalacją. |
| 14. Ilustracja | Z A event ny_sandbox.4. Sprawdź jedno okno ny_era.61, autorskie tło, portret, imię, państwo, mandaty, państwa i turę. Wczytanie B nie powinno ponowić okna. |
| 15. Kronika | Z B sprawdź komunikat pustej historii. Rozstrzygnij kolejno sześć uchwał, w tym odrzuconą. Sprawdź pięć ostatnich wpisów od najnowszego, nazwy, wynik i sumy. |

## Zasady i ograniczenia

Wybory wymagają w I turze ponad połowy wszystkich państw i ponad połowy mandatów. Przy pełnej równości trzech kryteriów w kwalifikacji rozstrzyga kolejność zapisana w ny_conf_roll. W finale pierwszeństwo zachowuje finalista A. Przy braku drugiego kandydata i braku większości nominacje wracają w nowym cyklu. Brak uprawnionych osób może więc przedłużyć wakat. Siła to terytoria zapisane w chwili otwarcia. Nie potwierdzono porównywalnego miernika trwałego potencjału gospodarczego. AI preferuje siebie, potem najsilniejszego dostępnego władcę.

Zwykła większość to ponad połowa państw przy równych mandatach. Przy reprezentacji terytorialnej do poziomu 2 wymagana jest podwójna większość, na poziomie 3 większość mandatów. Kwalifikowana to co najmniej 2/3 mandatów z dodatkową większością państw przy prawie terytorialnym. Jednomyślność wymaga wszystkich państw. Kadencja dożywotnia kończy się również przy utracie uprawnień lub odwołaniu. Kronika obejmuje pięć uchwał. Wybory mają osobny wynik, ponieważ dwóch kandydatów nie da się opisać kategoriami za i przeciw bez utraty informacji.

Licznik dni korzysta z czasowych zmiennych i pokazuje czas przyjmowania głosów. Rozliczenie następuje przy przeglądzie lub zdarzeniu po 31 dniach. Stara otwarta tura bez nowego indeksu kandydatów i znaczników czasu wymaga ponownego zliczenia lub nowego cyklu. Lista odświeża się po przeliczeniu; po śmierci kandydata trzeba sprawdzić również opóźnienie do następnego przeglądu.

## Dowody przed odbiorem

Na izolowanym profilu gra załadowała 16 wydarzeń ny_era i 13 ny_sandbox. Po tej próbie poprawiono paski postępu, czyszczenie starych zmiennych i drobne elementy GUI. W logu były ostrzeżenia o ny_era_election_last_* użytych w lokalizacji, pozostałościach migracji i kodowaniu starszych plików Core. Potwierdzenia użytkownika dotyczą wcześniejszych wersji. Wszystkie 15 prób powyżej oczekuje na wykonanie w kampanii.
