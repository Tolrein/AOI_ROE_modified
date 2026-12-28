# Brit ha-Szewatim w dyplomacji i oknie państwa

**Stan grywalnej rady:** użytkownik potwierdził zachowanie członkostwa Judy i Samarii po zapisaniu i wczytaniu. Nowe widoki korzystają z istniejącego ny_conf_compact, zaproszeń i przerwy dyplomatycznej. Odczyt GUI nie inicjalizuje stanu.

W dyplomacji korzeniem jest oglądany kraj (DiplomaticView.GetTargetCountry), a player to kraj gracza. Foreign Relations pokazuje własny związek, obcy związek z perspektywy obserwatora albo Unaffiliated. Pieczęć otwiera okno rady gracza; obserwator ma tylko podgląd. Confederation Actions znajduje się wewnątrz przewijanej kolumny. Dołączanie przechodzi przez wspólny efekt ny_conf_send_envoy oraz dotychczasowe zdarzenie odpowiedzi SI. W Nation Overview trzecia zakładka Confederation pokazuje stan paktu, herby, urząd oraz dostępne działania. Wystąpienie wymaga potwierdzenia.

## Granice obecnej implementacji

- Kolekcje GetDiplomaticRelations i GetActions zwracają natywne obiekty gry. Panel dokłada kontrolki obok tych kolekcji. Ikona nie tworzy traktatu, kosztu slotu ani wezwania do wojny.
- Jest jeden grywalny statut dwustronny. Reguły strony statutu, uczestnictwa i adresata znajdują się w common/scripted_triggers/ny_confederation.txt. Nowy statut potrzebuje własnego źródła członkostwa i porównania identyfikatora związku obu stron. Sama zakładka nie umożliwia dziś zaproszenia dowolnego państwa ani tworzenia kolejnych konfederacji. Przy rozbudowie na większy skład zastąpić parę herbów i opis członków kolekcją oraz tekstem generowanym z modelu rady.
- Pole ny_conf_shofet na siedzibie rady jest zarezerwowane dla odwołania do żywej postaci. Obecna grywalna rada nie powołuje Szofeta. Dlatego widoczny jest wakat, a analizator gry zgłasza użycie zmiennej bez zapisu. Mandat z laboratorium nie przechodzi do kampanii.
- Sprawy rady mają stan pusty. Nie dodano fikcyjnego głosowania, nominacji ani głosów z makiety. Pieczęć jest osobnym zasobem DDS. Ikony państw pochodzą z aktywnych herbów gry.
- Mod nadpisuje gui/diplomatic_view.gui i gui/overview_view.gui z wersji 2.0.5. Inne mody zmieniające te same pliki wymagają ręcznego połączenia.

## Weryfikacja

python tools/check_conf_diplomacy.py sprawdza reguły z faktycznych plików scripted GUI dla stanu początkowego, zaproszenia, członkostwa, kraju trzeciego, odtworzenia tych samych danych i wystąpienia. Weryfikuje powiązania widoków i teksturę. To test offline.

Uruchomiono grę 2.0.5 z osobnym profilem. game.log zarejestrował 6 wydarzeń ny_conf. Przy rozruchu error.log zgłosił oczekiwane ostrzeżenie o ny_conf_shofet. Dostęp do interaktywnego pulpitu zakończył się błędem 0x80070005. Odświeżenie widżetów i kliknięcia w tej kompilacji wymagają próby w kampanii.

1. Uruchom ponownie grę. Jako Juda obejrzyj niezrzeszoną Samarię. Rozwiń Confederation Actions, wyślij zaproszenie i sprawdź stan oczekujący w zakładce państwa.
2. Po akceptacji sprawdź pieczęć, nazwę, skład i wakat w podpowiedzi. Kliknij pieczęć. Otwórz dyplomację trzeciego państwa i sprawdź zmianę etykiety.
3. Na osobnym zapisie jako obserwator obejrzyj członka. Oczekiwane Foreign confederation i podgląd rady bez prawa wystąpienia.
4. Zapisz aktywny pakt i wczytaj. Otwórz oba widoki. Sprawdź herby i skład. Potwierdź wystąpienie i sprawdź usunięcie pieczęci oraz niedostępność nowego zaproszenia podczas przerwy.
