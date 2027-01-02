## [Etap 10 • Szilo i starszyzna plemion](STAGE_10.md)

## [Etap 09 • Profile społeczne świata](STAGE_09.md)

## [Etap 08 • Codex • rozmieszczenie ludności i klasy POP](STAGE_08.md)

## [Etap 07 • Codex • drugi przegląd świata](STAGE_07.md)

## [Etap 06 • Codex • świat, 119 regionów i 720 prowincji](STAGE_06.md)

## [Etap 05 • Codex • Kanaan, 6 regionów i 37 prowincji](STAGE_05.md)

## [Etap 03 • Codex • audyt kultur i pilotaż Judy](STAGE_03.md)

Kompilacja i testy statyczne 6/6. Test w silniku pozostaje do wykonania. Poniżej historia projektu.

# Historical Atlas 1207 p.n.e. • Codex • etap 01

Gałąź ny-historical-atlas startuje z ny-genesis-1.0-rc 8d673c5. Muse rozwija warstwy genesis_zzm_* na dotychczasowej gałęzi. Codex utrzymuje katalog atlas i genesis_zzh_atlas_*.json. Instalator ładuje zzh przed normalizacją i przed zzm. Nie dodawać tu plików przejętych przez Muse. Sprawdzić wynik obu kompilacji przed integracją. Brak zmian w aktywnej instalacji i głównym changelogu Muse.

Aktualne zmiany, wyniki i polecenia zawiera [etap 02](STAGE_02.md). Poniżej archiwalny stan pierwszej iteracji.

## Egipt i południowy Lewant

| Ośrodek | Stan scenariusza | Decyzja dla etapu 01 |
|---|---|---|
| WAS, 4564 Per-Ramesses | 478 terytoriów, stolica już prawidłowa | Zachować stolicę. Zastąpić anachroniczny opis Intefa I w WASETINTRO. Wybór chronologii Merneptaha 1213–1203 według [1], rezydencja i droga na Synaj według [2]. Liczba terytoriów nie potwierdza historyczności granic. |
| ALN, 4216 Aszkelon | trybut WAS | Zachować roboczo. Inskrypcja [3] poświadcza roszczenie do zwycięstwa, nie stawkę ani ciągłość trybutu. |
| GZR, 4267 Gezer | bez zwierzchnika w setup | REVIEW. Również wymieniony w [3]. Sprawdzić chronologię lokalnych warstw zniszczeń przed zmianą zależności. |
| BYT, 4103 Bet-Szean | trybut WAS | REVIEW. Publikacja o garnizonie [4] wskazuje kierunek badań. Rozróżnić obecność załogi od bezpośredniej administracji całym obszarem. |
| GZA, 4218 Gaza i MGD, 4193 Megiddo | trybut WAS | REVIEW. Następny etap obejmuje lokalne świadectwa i powiązania komunikacyjne. |
| N01–N12 | 44 chronione terytoria | LOCKED. Stela [3] nie wyznacza granic dwunastu plemion. Obowiązuje konwencja scenariusza. |

## Źródła

1. Metropolitan Museum of Art, [List of Rulers of Ancient Egypt and Nubia](https://www.metmuseum.org/zh/toah/hd/phar/hd_phar.htm?hl=en-US), Dynasty 19. Istnieje inne datowanie w [karcie zabytku](https://www.metmuseum.org/art/collection/search/548352). Przyjęto jedną chronologię dla kampanii.
2. Österreichisches Archäologisches Institut, [Tell el-Dabʿa / Avaris](https://www.oeaw.ac.at/en/oeai/institute/branches/cairo/excavations-projects/tell-el-dab%CA%BFa), położenie rezydencji i droga Horusa.
3. University of Michigan, [Luxor: Merneptah Stele – overview](https://image-database.nes.lsa.umich.edu/items/show/45), identyfikacja miast i wzmianka o Izraelu.
4. Penn Museum, [katalog znaleziska z Bet-Szean](https://collections.penn.museum/collections/object/318208), odsyłacz bibliograficzny do The Late Bronze Egyptian Garrison at Beth Shan. Do dalszej lektury.

## Reprodukcja i testy

Uruchomić z genesis-rc po kompilacji bazowej RC i osobnej kompilacji Atlasu. Dane BAR pozostają lokalne.

```
python atlas/atlas.py <mod_atlas> <BAR_territories.csv> <katalog_wyników> --base <mod_RC>
```

Od etapu 02 generatorem warstwy jest model.py. Eksport countries.csv obejmuje państwa terytorialne z own_control_core, territories.csv porównuje setup_owner BAR z RC, protected.csv oznacza ziemie plemion. UNREVIEWED oznacza brak pełnego audytu w Atlasie, zachowujemy wcześniejsze oceny Genesis w osobnych danych.

Wynik statyczny dla 8d673c5 i etapu 01: 665 państw, 5396 przypisanych terytoriów, 17 zależności bez cykli i brakujących państw, wszystkie stolice u właścicieli. 231 plików identycznych, jedna nowa lokalizacja. Nie wykonano testu graficznego lobby ani symulacji. docs/DESIGN_BIBLE.md wskazany w AGENTS.md nie występuje w bazowej rewizji.
