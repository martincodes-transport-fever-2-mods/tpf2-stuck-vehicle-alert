# Stau-Melder: Hinweise für die Entwicklung

Mod für Transport Fever 2 (Lua 5.2, Spielversion 35924). Meldet Fahrzeuge, die unterwegs zu lange stehen, mit Verursacher und Wartenden. Was er für Spieler tut und welche Ursachen erkennbar sind, steht in der README.

**Stand 23.12.2026:** auf einer kleinen Testkarte und einer Kopie der großen Karte im Spiel geprüft, dort in den Industrie-Arbeiter eingebunden, noch nicht als eigener Mod.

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
- `transportVehicleSystem.getVehicles(gleise, false)`: welche Fahrzeuge gerade auf diesen Gleisstücken sind. Damit findet der Mod den Vordermann eines Zugs.
- Für die Straße wurde nichts Vergleichbares gefunden. Der Vordermann wird über gleiche oder die zwei folgenden Wegstücke geschätzt.
- **Eingebaute Hinweise:** Knopf `menu.warningsButton`, Fenster `warningsWindow`. In der API-Dokumentation steht keine Funktion, um dort Einträge hinzuzufügen, deshalb der eigene Knopf daneben. Für Fahrzeuge finden sich in der Spieldatei nur die Hinweise „No path“ und „Trains mutually blocked“.

## Vorhandene Mods (Suche am 23.12.2026)

Beschreibungen von rund 680 Workshop-Einträgen durchsucht, keiner beschreibt eine Meldung für festsitzende Fahrzeuge. Am nächsten: „Statistics++“ (3238328414, Angaben zu Zügen, die am Signal warten) und „Advanced Statistics“ (2454731512, Anzahl wartender Fahrzeuge). Beide wurden nur anhand der Beschreibung beurteilt. Die Filebase von transportfever.net wurde nicht durchsucht.

## Im Spiel geprüft (23.12.2026, Testkarte mit 3 Bussen und 2 Zügen)

- Knopf sitzt rechts neben dem Ausrufezeichen, Liste, Sprung und Fahrzeugfenster funktionieren.
- `gameTime` zählt Millisekunden. `timeStanding` springt zurück und `blocked` war immer 0, beide sind unbrauchbar.
- Straße: `pos01` zählt in Fahrtrichtung. Wartende Busse überholen sich manchmal über die Nebenspur, der später Gekommene kann also vorne stehen.
- In einer Schlange rücken Fahrzeuge immer wieder ein paar Meter vor. Die Standzeit beginnt deshalb erst nach 30 m neu.
- **`getBlockedTrains()` ist unbrauchbar:** Ein Zug am Signal hinter einem anderen fehlt dort, nur gegenseitig blockierte Züge erscheinen (als einfache Liste von Zügen). Stattdessen sucht der Mod mit `transportVehicleSystem.getVehicles({ Gleis }, false)` den ersten Zug auf dem eigenen Weg, etwa 0,06 ms je Abfrage.
- `approachingStation` ist bei Zügen auch am Signal auf der Strecke wahr und zählt deshalb nur auf der Straße.
- `menu.warningsButton` liegt in einem frei positionierenden Layout: `addItem` legt in die Bildmitte, erst `layout:setAlignment(nummer, x, y)` schiebt an den Platz. Links daneben sitzt der Knopf des Industrie-Arbeiters.
- `openWindow(id, false, 0)` braucht alle drei Angaben.
- Texte nie im Klick übersetzen, sondern im nächsten Bild (`window.settle`).

## Große Karte (23.12.2026, 95.000 Einwohner, 494 Fahrzeuge)

- Bildrate mit und ohne beide Mods gleich (45 und 44 Bilder/s, je 16 s gemessen).
- `getVehicles` kostet dort 1 bis 2 ms je Abfrage, egal wie viele Gleisstücke. Deshalb ein Zug pro Bild und Halbieren statt Stück für Stück, vorher gab es einen Ruckler von 0,9 s. Danach 0,2 ms im Mittel, höchstens 13 ms.
- `userStopped` setzt auch der Fahrplan-Mod (Timetables), wenn er Fahrzeuge in der Station hält. Darum heißt der Text „angehalten (von dir oder einem Mod)“.
- Einzelne Lkw vor einer Ladestation sind der Normalfall und machten fast alle Meldungen aus.

## Im Spiel noch zu prüfen

1. Zug, der fertig beladen nicht aus der Station kommt (`AT_TERMINAL`): Er meldet sich selbst nicht, erscheint aber als Verursacher, wenn andere auf ihn warten.
2. Weichen und Kreuzungen: Steht der Blockierende nicht auf dem eigenen Weg, nennt der Mod nur „wartet auf freie Strecke“.
3. Fühlen sich die Zeiten der Automatik über mehrere Stunden Spiel richtig an?
4. Schiffe und Flugzeuge.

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
