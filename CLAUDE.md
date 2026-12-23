# Stau-Melder: Hinweise für die Entwicklung

Mod für Transport Fever 2 (Lua 5.2, Spielversion 35924). Meldet Fahrzeuge, die unterwegs zu lange stehen, mit Verursacher und Wartenden. Was er für Spieler tut und welche Ursachen erkennbar sind, steht in der README.

**Stand 23.12.2026: noch nie im Spiel gelaufen.** Alles beruht auf der offiziellen API-Dokumentation, den Texten in der Spieldatei und Tests gegen eine nachgebaute API.

## Was dem Nutzer wichtig ist

- Funktioniert in laufenden Spielständen ohne Handarbeit.
- Sparsam: große Karte mit rund 75 Mods. Pro Bild nur wenige Fahrzeuge, nie alle auf einmal.
- Den eigentlichen Verursacher zeigen, nicht jeden Wartenden einzeln.
- Melden, wenn die Zeit wirklich ungewöhnlich ist, statt nach fester Frist (3 Minuten fand der Nutzer zu lang). Deshalb misst der Mod ab Werk selbst.
- Kurze, neutrale Texte in allen 13 Sprachen.
- Nur in einer Spielstand-Kopie oder auf einer Testkarte testen, nie im echten Spielstand. Vor einem Test im Spiel fragen.
- Nicht veröffentlichen ohne ausdrückliches OK.

## Aufbau (`stau_melder_1/`)

| Datei | Aufgabe |
|---|---|
| `mod.lua` | Einstellungen, legt sie in `game.config.stauMelder` ab |
| `strings.lua` | **erzeugt** von `tools/make_strings.py`, nur dort ändern |
| `image_00.tga` | **erzeugt** von `tools/make_icon.py` |
| `res/config/game_script/stau_melder.lua` | Einstieg, nur `guiUpdate`; schaltet sich nach 5 Fehlern ab |
| `res/config/style_sheet/stau_melder.lua` | Farbe des Knopfs |
| `res/scripts/stau_melder/scan.lua` | Fahrzeuge reihum prüfen, Vordermann und Ursache bestimmen |
| `.../chains.lua` | Wartende zu Ketten zusammenfassen, reine Rechnung |
| `.../patience.lua` | lernt je Linie die übliche Wartezeit und daraus die Meldegrenze |
| `.../window.lua` | Knopf und Fenster |

Der Mod läuft **nur in der Oberfläche**. Sie darf die Engine lesen, deshalb braucht es weder `save`/`load` noch Script-Events, und der Spielstand bleibt unberührt. Standzeiten und gelernte Wartezeiten beginnen nach dem Laden neu.

## Was die Spiel-API hergibt

Quellen: [API-Dokumentation](https://transportfever2.com/wiki/api/index.html), Zeichenketten in `TransportFever2.exe`.

- `transportVehicleSystem.getVehiclesWithState(state)`: `EN_ROUTE` und `GOING_TO_DEPOT` lassen Station und Depot von selbst weg. Die Liste der Fahrzeugnummern wird einmal pro Runde geholt, die Fahrzeuge selbst werden verteilt gelesen.
- `TRANSPORT_VEHICLE`: `state`, `noPath`, `userStopped`, `carrier`, `line`.
- `MOVE_PATH`: `dyn.speed`, `dyn.pathPos`, `dyn.approachingStation`, `path.edges`. Außerdem `blocked` und `dyn.timeStanding`, deren Bedeutung nicht dokumentiert ist. Der Mod misst die Standzeit deshalb selbst über `GAME_TIME.gameTime` und schreibt beide Werte nur ins Log.
- Schiffe und Flugzeuge haben `MOVE_PATH_AIRCRAFT` statt `MOVE_PATH`.
- `trainMoveSystem.getBlockedTrains()`: welcher Zug von welchem blockiert wird. Dokumentiert als `{[Entity,Entity],...}`; angenommen ist `[Wartender] = Blockierender`, eine Liste von Paaren wird auch gelesen.
- Für die Straße wurde nichts Vergleichbares gefunden. Der Vordermann wird über gleiche oder die zwei folgenden Wegstücke geschätzt.
- **Eingebaute Hinweise:** Knopf `menu.warningsButton`, Fenster `warningsWindow`. In der API-Dokumentation steht keine Funktion, um dort Einträge hinzuzufügen, deshalb der eigene Knopf daneben. Für Fahrzeuge finden sich in der Spieldatei nur die Hinweise „No path“ und „Trains mutually blocked“.

## Vorhandene Mods (Suche am 23.12.2026)

Beschreibungen von rund 680 Workshop-Einträgen durchsucht, keiner beschreibt eine Meldung für festsitzende Fahrzeuge. Am nächsten: „Statistics++“ (3238328414, Angaben zu Zügen, die am Signal warten) und „Advanced Statistics“ (2454731512, Anzahl wartender Fahrzeuge). Beide wurden nur anhand der Beschreibung beurteilt. Die Filebase von transportfever.net wurde nicht durchsucht.

## Im Spiel noch zu prüfen

1. Erscheint der Knopf neben dem Ausrufezeichen, ohne das Menü zu verschieben? Im Log steht `Knopf eingesetzt: Hinweise` oder `Infoleiste`.
2. Stimmt die Richtung von `getBlockedTrains()`? Zwei Züge hintereinander, der vordere von Hand angehalten: Er muss als Verursacher dastehen. Falls verkehrt herum, in `railBlockers` a und b tauschen.
3. Enthält `getBlockedTrains()` auch Züge, die an einem Signal auf einen anderen warten?
4. Zählt `gameTime` wie erwartet in Millisekunden? Im Log steht die selbst gemessene Zeit neben `timeStanding`.
5. Stimmt `approachingStation`, also „wartet auf einen freien Platz an der Station“?
6. Straße: Wird der richtige Vordermann gefunden? Fraglich ist, ob `pos01` in Fahrtrichtung zählt.
7. Bleibt ein fertig beladener Zug ohne freie Ausfahrt im Zustand `AT_TERMINAL`? Dann fehlt dieser Fall in den Meldungen.
8. Klick springt zum Fahrzeug und öffnet sein Fenster; Zeilenumbruch und Fensterbreite passen.
9. Passen die Werte der Automatik (90 s am Anfang, Faktor 2,5, 1 bis 5 min), oder kommen zu viele oder zu späte Meldungen?
10. Bildrate auf einer Kopie der großen Karte, mit und ohne Mod.

## Arbeitsweise

1. Belegen statt raten: Spieldateien, API-Dokumentation oder Log.
2. Ändern, Tests anpassen, `tests/run.sh` ausführen. Die nachgebaute API bricht bei unbekannten Feldern ab.
3. Im Spiel prüfen, im Log (`crash_dump/stdout.txt`) nach `[Stau-Melder]` suchen.

Zum Installieren TF2 beenden und `stau_melder_1` nach `<Steam>/userdata/<ID>/1066780/local/mods/` kopieren. Nie überschreiben, während das Spiel läuft.

## Regeln

- Kommentare und Log-Meldungen auf Deutsch, im Lua-Quelltext ohne Umlaute.
- API-Ergebnisse nicht über mehrere Bilder aufheben, Nummern sofort kopieren.
- Komponenten nur abfragen, wenn das Objekt noch existiert und zur Fahrzeugart passt.
- Fensterteile einmal anlegen und danach nur beschriften, nicht laufend löschen.
