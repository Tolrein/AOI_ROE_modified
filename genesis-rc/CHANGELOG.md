# Nachalat Yahweh — Genesis 1.0 RC, changelog

Wspólny changelog projektu. Zasady: każdy autor dopisuje wpisy na górze, pod najnowszą datą, w sekcji podpisanej swoim imieniem; nie edytujemy cudzych sekcji.

## 2026-12-31 — Codex · obsada, daty i grafiki po b427c91

- Silnik przypisuje ID setup w kolejności ładowania. Plik 000_ny_genesis.txt zawiera ID 0–129, przeliczone odniesienia do rodziców, małżonków i władców. Nie pozostawiać starego ny_genesis.txt. Zmieniono też źródła eksportera World Forge. Usunięto błędne wymuszanie religii i kultury każdego kolejnego faraona. Merneptah ma je w setup.
- Przywrócono 20 oryginałów Muse i odwołania w ny_baza_pictures.txt. graphics_fallbacks.json jest pusty. Instalator po warstwach JSON uruchamia sync_rc.py. Cztery tła NY wypełniają sloty 0–10. Wyłączono drugi angielski słownik BAR, zachowano 400 kluczy NY i poprawiono podwójny nagłówek lokalizacji Micpy.
- Podpowiedź daty korzysta z kontekstu kraju gracza w InGameTopbar. Zakres 1693–2600 Y.F.F. pozostaje bez zmian.
- Imperator 2.0.5, nowa kampania N01 bez grafiki, zapis 1693.4.1. Wszystkie 19 wartości monarch zgodne z setup, w tym Kaleb 1 i Merneptah 113. Zero błędów should have id i set_as_ruler. Pozostały asercje TAG_LIMIT. Test nie obejmował graficznego podglądu tooltipu, rotacji ilustracji ani cytatów. Rozpocząć nową kampanię.

## 2026-12-31 — Codex · GitHub
- Test instalatora gałęzi odtworzył 179 plików. 178 identycznych z wersją lokalną. Ekran startowy pochodzi z lokalnej bazy NY. Źródła zmian edytora w world-forge/tools.

## 2026-12-31 — Codex · synchronizacja Genesis RC i World Forge
- Kampania 1693.1.1–2600.1.1 Y.F.F. (1207–300 p.n.e.). Jedna definicja zakresu, dynamiczny rok na pasku i w podpowiedzi. Zachowane daty urodzenia Muse.
- Przywrócono 130 kluczy lokalizacji postaci z zachowaniem Merneptaha i Setiego II. Wiek Setiego II (6 lat) oraz relacje dworu w danych Muse pozostają do weryfikacji historycznej.
- World Forge, Character Forge i Name Forge. Nowy projekt Genesis RC startuje bez konfederacji. N01–N12 zachowują ustrój i dziedzictwo Muse. Dodano opis Micpy, obsadę 5000–5129 i eksport z nowym kalendarzem. Dla 1207–1201 wykorzystano pulę podglądu z 1200 (283 imiona męskie, 52 żeńskie), bez automatycznych zatwierdzeń. Starsze zapisy pozostają oddzielne.
- 13 odzyskanych winiet DDS z gałęzi ny-genesis-1.0-rc (601b13d). Dla 20 brakujących oryginałów tymczasowe ilustracje z projektu. Mapowanie w graphics_fallbacks.json obok instalatora. Lokalny instalator stosuje genesis_zz_codex.json jako ostatnią nakładkę.
- Kontrole statyczne objęły 908 lat, 51 blokad mapy, 130 postaci, eksport 12 plemion i pule podglądu obu płci. Instalacja próbna zgodna z aktywnym modem dla wszystkich 179 odtworzonych plików. EXE przeszedł --verify. Nie testowano tej wersji w silniku Imperatora.

## 2026-12-31 — Muse
- Paczka pięciu poprawek: start silnika 1693.1.1 Y.F.F. = 1207 p.n.e. (defines, daty skryptowe i urodzenia postaci przesunięte o 7 lat, tooltip daty z BCE), heritage Izraela wymuszone na starcie, formable'y zmieniające tag zablokowane dla N01–N12, Covenant Vassalage w Influence Actions, susza startowa i eventy Gutium BAR wyłączone.
- Paczka poprawek: eventy startowe od razu przy starcie, heritage „Inheritance of the Tribes” dla 12 plemion, logo konfederacji bez tła, faraon Egiptu wymuszony na kulturę wasetan i religię egipską.
- Event startowy „The Stele of Merneptah” jako trzeci event powitalny; start fabularny 1207 p.n.e., po kampanii Merneptaha, Filistyni już w portach.
- Baza grafik eventowych powiększona do 39 winiet: sceny ogólne, sąsiedzi, wydarzenia kampanii, religia (stroje z epoki, żołnierze w różnych pozach).
- 21 grafik DDS wgranych do repozytorium GitHub (gałąź ny-genesis-1.0-rc).
- Ikona konfederacji zastąpiona złotym uskrzydlonym dyskiem, rozmiar dopasowany do ikon powiadomień gry (47×46).
- Usunięty wpis „Unaffiliated” z dyplomacji państw spoza konfederacji.
- Wymagania decyzji Micpy dopisane do jej opisu.
- Tytuł oferty Covenant Vassalage naprawiony.

## 2026-12-30 — Muse
- Herby dwunastu plemion jako tkane sztandary w stylu starożytnego Bliskiego Wschodu, wgrane do repo i działające w grze.
- Ekrany ładowania: Szilo, rada plemion, Ludy Morza + oryginalny; losowanie ekranów naprawione.
- Cytaty ładowania: biblijne z transliteracją hebrajską i ze stel sąsiadów (Merneptah, Mesza, Amarna, Ugarit), 400 kluczy.
- Zgromadzenie w Micpa: konfederacja nie istnieje na starcie, decyzja „Gather the Tribes of Israel” (Deut 33:5, Sdz 20:1), dobrowolne przystępowanie, odmowa daje casus belli każdemu członkowi (Sdz 21:5).
- Covenant Vassal: osobny typ wasala bez limitu dyplomatycznego, z głosem w radzie; wygrana wojna zmusza do wstąpienia, biały pokój oznacza obronę.
- Założyciel zostaje szofetem po pierwszym przystąpieniu.
- Ustrój Shevet dla plemion: bonusy do szczęścia plemieńców, konwersji i asymilacji.
- Grafiki eventów Micpy, odmowy, szofeta i rady jako malarskie winiety.
- Baza grafik z Księgi Sędziów: 12 scen w stylu malarstwa olejnego.
- Instalator jedną paczką: ZAINSTALUJ.bat sam znajduje ścieżkę i podmienia mod.
- Audyty: spójność dokumentacji, statyczny audyt gałęzi RC.
