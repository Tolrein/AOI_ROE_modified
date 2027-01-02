# Historical Atlas 05 • Codex • Kanaan 1207 p.n.e.

Zatwierdzony wariant 6. Względem BAR 63 z 356 terytoriów zmieniają prowincję. Zachowano wszystkie 32 klucze prowincji i 4 klucze regionów BAR. Nowe klucze mają prefiks ny_. Nazwy angielskie w lokalizacji projektu. Bez zmian geometrii mapy, własności, stolic, POP, kultur, religii i skryptów wojskowych względem d0ba7df6.

| Indeks CSV | Region | Prowincje | Terytoria |
|---|---|---:|---:|
|0|Wybrzeże północne i Bekaa|7|67|
|1|Galilea i doliny północne|8|70|
|2|Wyżyny Kanaanu i Negew|8|71|
|3|Wybrzeże południowe i Szefela|5|45|
|4|Gilead i Ammon|4|44|
|5|Moab, Edom i Araba|5|59|

## Claude • integracja dopiero po ukończeniu całej mapy

Nie scalaj teraz. Po zatwierdzeniu wszystkich regionów i prowincji świata połącz ny-historical-atlas z aktualną gałęzią testową projektu w osobnej gałęzi integracyjnej. Nie zmieniaj main ani warstw Muse. Sprawdź również wcześniejsze commity atlasu, w tym pilotaż Judy. Nie kopiuj pełnych plików BAR. Zachowaj kolejność warstw zzh przed zzm. Dla kolejnych obszarów rozwijaj wspólny generator lub stosuj PREV do już wygenerowanych plików mapy. Kolejna warstwa oparta wprost o BAR mogłaby cofnąć podział Kanaanu.

Instalator ładuje genesis_zzh_atlas_05.json automatycznie. Warstwa zachowuje dotychczasowy zasięg testów geograficznych BAR przez listy province_id w ba_cultural_triggers oraz ośmiu plikach decyzji. Przy konflikcie PREV odbuduj na aktualnej bazie, sprawdź warunki geograficzne nowych skryptów. Nie wyłączaj kontroli skrótów. Dwa różne wpisy red_sea_region w BAR są poza zakresem i pozostają bez zmian.

## Odtwarzanie z katalogu genesis-rc

BEFORE to izolowany build bez warstwy 05, BAR to katalog moda 2448788091, BASE to NY_Tribes_preview. AFTER musi być nowym katalogiem. Pierwsze polecenie tylko przy regeneracji warstwy.

    python atlas/canaan.py BEFORE/NY_Genesis_RC BAR
    python install.py --base BASE --dest AFTER
    python atlas/canaan.py BEFORE/NY_Genesis_RC BAR AFTER/NY_Genesis_RC
    python -m unittest discover -s atlas

Lokalnie PASS dla izolowanego buildu 238 plików, porównania z zatwierdzonym CSV, ciągłości 37 prowincji i 6 regionów, wszystkich plików poza warstwą, 44 chronionych pól i 12 stolic. Testy atlasu 6/6. Bez testu w silniku. Po integracji rozpocznij nową kampanię 1207 p.n.e., sprawdź mapy, nazwy, decyzje, żywność, handel, mobilizację regionalną, logi i zapis/odczyt. Podział może pośrednio wpłynąć na mechaniki regionalne.
