# Nachalat Yahweh — Genesis 1.0 RC, changelog

Wspólny changelog projektu. Zasady: każdy autor dopisuje wpisy na górze, pod najnowszą datą, w sekcji podpisanej swoim imieniem; nie edytujemy cudzych sekcji.

## 2027-01-02 — Claude Code · Panel religii, dopracowanie (punkty 14–21)

- Zakładki mają własne ikony, a aktywna złotą linię. Etapy I–IV mają medaliony na pasku i w Reforms (genesis_zzr_ui_04, gfx/interface/icons/ny_rel_gui).
- Panel czyta zmienne z religion_core/DANE_PANELU.md: wierność, centralizację, arcykapłana, sanktuarium, Arkę, Lewitów, wierzenia, praktyki i postęp etapu. Brak zmiennej to kreska. Reforms uruchamia ny_rel_renew_covenant_sgui.
- Holy Sites pokazuje sanktuarium i Arkę w osobnych wierszach oraz komunikat przy pustej liście. „Open offices” nazywa się teraz „Open government”.
- Nazwy bóstw z tłumaczeniem zajmują do dwóch wierszy. Omens i Reforms mają przewijanie na niskie ekrany.
- genesis_zzr_ui_03 zmienia gui/select_pantheon_deity.gui z BAR. U czcicieli Jahwe lista bóstw otwiera się na prawo od potwierdzenia omenu. U innych państw w 1920×1080 zostaje w tym samym miejscu, w innych rozdzielczościach jest liczona od środka ekranu.
- Próba na ny-claude-religion-core a49d30b5: Juda 1920×1080, Efraim i Egipt 1600×900. Egipt ma niezmieniony panel Better UI.

## 2027-01-02 — Claude Code · Zakładki panelu religii

- Warstwy genesis_zzr_ui_01 (gui/religion_view.gui jako różnica względem Better UI) i genesis_zzr_ui_02 (ny_rel_gui_*). Dla N01–N12 pod paskiem etapu jest rząd Deities, Omens, Holy Sites, Priesthood, Reforms. Poprzednie zakładki miały position wewnątrz vbox, co silnik zgłasza jako „Widget cannot have a position in a layout”.
- Deities i Holy Sites to natywne widoki Better UI. Omeny wywołuje się portretem, wymiana bóstwa pozostaje w Deities. Wybór zakładki jest stanem GUI i nie trafia do zapisu. Wartości bez danych w core mają kreskę.
- Wymaga religion_core z ny-religion-core (triggery ny_rel_tribe i ny_rel_stage_1–4). Kompilacja na 5d95eb2 przechodzi, gra ładuje kampanię bez błędów tych plików. Panel nie był jeszcze otwierany w grze, test graficzny 1920×1080 i 1600×900 pozostaje do wykonania.

## 2027-01-02 — Codex · Micpa i NY_Test

- ny_mizpah_convene i ny_mizpah_accept zapisują wartości po ny_era_join. Usunięto nadpisanie 50/50 oraz 55/50. Wymuszone przyjęcie nadal daje 20/40.
- Warstwa genesis_zzn_mizpah_v2 uzupełnia brakujący efekt inicjalizacji Muse na bazie test34. Instalator pomija uzupełnienie, gdy test38 już dostarcza ny_seed_v2. Pozostałych zmian test38 nie przeniesiono. Dotychczasowe warstwy Muse bez zmian.
- NY_Test integruje scenariusze, ścieżki, historię CSV oraz Micpa.csv. Pięć testów jednostkowych, kompilacje RC i RC z test38, ponowna analiza zapisu 1693.3.1 z wymuszoną akceptacją 12/12. Nie testowano naturalnej decyzji AI.
- Kod diagnostyki w diagnostics. Pliki EXE budujemy lokalnie.

## 2027-01-01 — Codex · integracja Muse test34

- Muse AI dostarczył 23 warstwy genesis_zzm_*, dwa DDS i dzienniki CHANGELOG_konfederacja.md oraz CHANGELOG_shevet.md. Zachowane bajt w bajt. Instalator kończy normalizację Codexa przed zzm. Poprawki zgodności są w genesis_zzn_test34_compat.json i genesis_zzn_test34_engine.json. Po zmianie powiązanych plików trzeba sprawdzić kontekst i odnowić PREV po porównaniu treści.
- Zachowano miesięczny pulse Muse. Korekty obejmują wymuszanie religii i rządu WAS, lokalizację Micpy (300 p.n.e.), duplikaty tekstów, znaczniki obrony, modyfikatory Meroz i rejestrację opinii. Warunek Leave w ny_conf_tab_leave sprawdza udział po stronie obrońców także w innych wojnach. Do próby w aktywnej wojnie.
- Zabulon otrzymuje starszego Abdi-Balu (83, Yahleel) zamiast Ili-ramu (81). Obaj pozostają w obsadzie. Spójna nominacja w źródle edytora World Forge. Poprawiono odwołanie do dziedzictwa Egiptu w decyzji zjednoczenia.
- NY_Test integruje scenariusze i znaczniki Muse NY_EventTester, raport logu i CSV dla pojedynczego zapisu. Brak wartości nie oznacza zera.
- genesis_zzn_test34_runtime.json zabezpiecza odczyt Trust, inicjuje licznik przed zwiększeniem i ogranicza obserwację obrony do plemion z inicjalizacją ny_era_seed. NY_EventTester.bat obsługuje --scenariusze przed odczytem zapisu.
- NY_Test z grafiką, N10, autozapis 1693.2.1. Abdi-Balu 83 potwierdzony, 36/36 urzędów, 19/19 tronów, 130/130 postaci, 108/108 rodów i 24/24 powiązań. W drugiej próbie 0 zamiast 2178 błędów linii 166–168 panelu. Brak Trust/Ready i ny_bg_checked na pierwszym zapisie N01–N12. Sprawdzić kolejny pulse i ny_conf_seat poza Izraelem (F9K) oraz raise_legion w sumerian_revolt_start_effect. Nie potwierdzono pełnego przebiegu konfederacji.
- TAG_LIMIT nadal otwarty. Próba kontrolna 2.0.5 bez modów również dała asercję. Podnoszenie limitu nie usunęło błędu. Pozostawiono 4096 i raportowanie.
- Kolejny etap Historical Atlas obejmie historyczność mapy 1207 p.n.e., pozycje REVIEW i balans Egiptu. Do weryfikacji pozostają punktacja Covenant Vassalage, podwójna kategoria akcji, wojny, głosowania i przebiegi 5–10 lat.

## 2027-01-01 — Codex · automatyczna kampania i menu (lokalnie)

- NY_Test_Auto.exe otwiera launcher przez Steam i uruchamia własną kampanię. Analiza pierwszego autozapisu, zamknięcie testowej gry, raport i zachowanie ścieżki ręcznej.
- Graficzna próba N01 1693.2.1 w Imperator 2.0.5 potwierdziła 19/19 tronów i 35/36 urzędów. Pozostają N10 i TAG_LIMIT.
- Przywrócono scenę z pasterzem w load_9.dds. Instalator pomija ten slot podczas rotacji.

## 2027-01-01 — Codex · izolacja obsady i NY Test + AutoTest

- Zapis NY_TEST_1.rome potwierdził 1/19 prawidłowych tronów i 4/24 poprawne relacje. W logach występowały starsze pliki ANH, MAU, NBT, PAR i PON. Deskryptor izoluje setup/characters, a instalator przesłania te pięć plików i odrzuca obcą aktywną obsadę. ID pozostają sekwencyjne. Walidator sprawdza imię źródłowe i datę urodzenia niezależnie od ID.
- WAS korzysta z ny_nineteenth_dynasty_heritage. Instalator pobiera modyfikatory z lokalnego BAR. THE_WORLD na ekranie wyboru wyświetla 1207 BCE. Plemiona zaczynają z ny_shevet bez ponownego ustawiania identycznego ustroju.
- NY Test łączy wykrywanie archiwów Muse, instalację z kopią, uruchomienie Steam i sprawdzenie nowego ręcznego zapisu. Kod paczki nie jest wykonywany. NY AutoTest odczytuje monarch, rody, ojców, matki, małżeństwa i office_job. Raporty tekstowe i JSON. Instrukcja w diagnostics/README.md.
- Testy silnika 2.0.5 bez grafiki dla N01, WAS, N10 oraz N11 z dodatkowym modem zawierającym konfliktowy 00_PON.txt. Zero przesunięć ID w próbie konfliktowej. W każdym zapisie 1693.2.1 zgodne 19/19 tronów, 130/130 postaci, 108/108 przypisań rodowych, 24/24 relacje, 12/12 ustrojów i dziedzictw plemion oraz XIX dynastia. 35/36 urzędów. W N10 zamiast Ili-ramu urząd starszego otrzymuje inna postać. Eksperymentalne wymuszanie nominacji nie jest aktywne. AI później zmienia urzędy i przynależność rodową. Asercje TAG_LIMIT nadal występują.
- Nie sprawdzono graficznie lobby ani działania Steam od kliknięcia do zapisu. Starych zapisów nie migrujemy. Wymagana nowa kampania.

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
