# Atlas 09 • Codex • klasy społeczne w 1207 p.n.e.

Role w societies.csv są propozycją interpretacji gry. Klasy i ikony silnika bez zmian. 15 profili obejmuje wszystkie 134 regiony, a profil ISR ma pierwszeństwo na 44 polach N01–N12. Określenie obywatele oznacza w tym modelu gospodarstwa wyspecjalizowane, nie status prawny. Kapłan zarządzający dużymi dobrami może reprezentować elitę, lokalny specjalista kultowy obywateli. Plemienni to forma organizacji, nie synonim ubóstwa. Praca przymusowa, zawód lub pochodzenie same nie wystarczają do przypisania niewolnictwa.

## Reguły
W societies.csv rural_min oznacza minimalną wielkość osady dla korekty. Kwalifikuje się stolica, wybrany dwór lub największa kwalifikująca się osada danego właściciela w prowincji, z pierwszeństwem stolicy i co najmniej dwiema osadami do wyboru. Pozostałe osady kwalifikują się od progu +3. Celem jest 1 obywatel, w większych ośrodkach do 2. city_pct wyznacza roboczy odsetek obywateli w mieście. Jednorazowy krok o jeden POP między wolnymi i obywatelami. W dół tylko poza stolicami i dworami, powyżej celu +1. elite_min to próg dla miasta będącego stolicą lub dworem z co najmniej trzema obywatelami i bez elity. Można wtedy wydzielić jedną elitę z obywateli. Wszystkie progi eksperymentalne. Pominięte pola mieszane, bez właściciela i chronione. Nie przenoszono ludzi, nie zmieniono rang, religii, kultur, plemiennych ani niewolników.

## Wynik
441 pól w 85 państwach i 82 regionach. 327 osad i 114 miast. Obywatele 3017 → 3274, w tym w osadach 56 → 383. Arystokracja 48 → 86. Wolni 22948 → 22653. Plemienni 11106, niewolnicy 6608. Łącznie 43727. Największa zmiana w Egipcie, 379 → 521 obywateli. Sprawdzić konsekwencje dla gospodarki i badań oraz zachowanie proporcji po roku. Kompilacja 344 plików i porównanie pól statyczne, mapa HTML w Chrome. Bez testu gry.

## Kanaan
W zakresie sześciu regionów z canaan.csv 2156 POP, zmiany na 10 polach. Elity 2 → 7, obywatele 185 → 183, wolni 1108 → 1105. Izrael 383 POP bez zmian. Tylko Juda ma arystokrację i obywateli. Priorytet do konsultacji to starszyzna i specjaliści w pozostałych plemionach bez zmiany liczebności. Nie utożsamiać braku klasy POP z brakiem przywódców w mechanice postaci.

## Kontekst i odtworzenie
Materiały kontekstowe, bez przeliczania źródeł na procenty: [UCL • rolnictwo egipskie](https://www.ucl.ac.uk/museums-static/digitalegypt/social/farmer.html), [The Met • świat mykeński](https://www.metmuseum.org/essays/mycenaean-civilization), [BSOAS • własność ziemi w Asyrii](https://www.cambridge.org/core/journals/bulletin-of-the-school-of-oriental-and-african-studies/article/abs/land-tenure-in-the-middle-assyrian-period-a-reconstruction1/4C35B5F460C152A8FAF1257FD6A446B3). Profile wymagają weryfikacji regionalnej. Z genesis-rc, BEFORE to wynik 08, AFTER to nowy folder. Pierwsze polecenie tylko do regeneracji.

    python atlas/societies.py BEFORE/NY_Genesis_RC BAR
    python install.py --base BASE --dest AFTER
    python atlas/societies.py BEFORE/NY_Genesis_RC BAR AFTER/NY_Genesis_RC
    python -m unittest discover -s atlas
