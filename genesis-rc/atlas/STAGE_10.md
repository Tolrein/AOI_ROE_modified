# Atlas 10 • Codex • starszyzna i sanktuarium Szilo

Warstwa 10 działa po 09. Jedyny wyjątek od blokady klas to konkretne gospodarstwa ny_early_israelite / ny_yahweh na 11 polach w tribal_roles.csv. Bez zmian terytoriów, stolic, rangi, wielkości osad, kultury, wiary i ludności kananejskiej. Nie zmieniono ikon, nazewnictwa klas, zasad wyboru Szofeta ani funkcji religijnych.

Punktem odniesienia dla Szilo jest tradycja biblijna Joz 18,1, Joz 19,51 oraz Joz 22,9–32. To konwencja kampanii, nie datowanie Arki na 1207 p.n.e. ani spis kapłanów. W Szilo jeden wolny POP reprezentuje teraz elitę kapłańską, a jeden plemienny gospodarstwa obsługujące sanktuarium jako obywatele. Razem nadal 8 izraelskich i 4 miejscowe. W pozostałych 10 zmienianych plemionach jeden plemienny POP przechodzi do obywateli jako reprezentacja organizatorów wspólnoty i starszyzny. Nie jest to automatyczna nominacja postaci. Juda zachowuje wcześniejszy pilotaż. Przy Gebie (2 POP) i Beer-Szebie (3 POP) przyjęto większe ośrodki w granicach tych samych plemion, Rimmon i Gilat. Wybór to założenie projektowe.

Izrael 383 POP. Arystokracja 1 → 2, obywatele 3 → 14, wolni 140 → 139, plemienni 234 → 223, niewolnicy 5 → 5. Bez przenoszenia ludności. Jednostki reprezentują grupy gospodarstw. Nie wyliczać liczby kapłanów z mnożnika 50.

Kontrola skompilowanych grup obejmuje cały świat. Kompilacja w Atlas10Lab, 344 pliki. Pierwszą próbę przerwała odmowa zmiany nazwy katalogu w Atlas10after. Nie używać tej próby do instalacji. Weryfikacja statyczna i wizualizacja w Chrome, bez uruchomienia gry. W nowej kampanii sprawdzić migrację i degradację klas w osadach, rekrutację oraz dochody. Istnienie POP arystokracji nie ustanawia mechaniki Arki.

Z genesis-rc, BEFORE to izolowana kompilacja 09. Pierwszy krok tylko do regeneracji.

    python atlas/tribal_roles.py BEFORE/NY_Genesis_RC BAR
    python install.py --base BASE --dest AFTER
    python atlas/tribal_roles.py BEFORE/NY_Genesis_RC BAR AFTER/NY_Genesis_RC
    python -m unittest discover -s atlas
