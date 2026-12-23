# Stuck Vehicle Alert / Stau-Melder

A mod for **Transport Fever 2** that tells you when vehicles are stuck, why, and who is waiting behind them.

[English](#english) · [Deutsch](#deutsch) · [Development](#development)

> **Status:** tested in the game on a small map and on a large one (95,000 residents, 494 vehicles). See the open points in [CLAUDE.md](CLAUDE.md).

## English

If a vehicle stands still outside a station for an unusually long time, a red button "Stuck: 2" appears at the top next to the game's warnings. Click it for the list, click the symbol in a row to jump to the vehicle.

- **Chains instead of single reports:** if three trains are standing and two of them only wait for the first, you get one entry: the first train, its cause, and the two behind it.
- **Not reported:** stops at stations, vehicles in the depot, vehicles you stopped yourself (unless they block others).
- Works in running savegames, stores nothing in them and changes nothing in the simulation.
- Checks at most 4 vehicles per frame, however large the map is.
- 13 languages.

| Setting | Values | Default |
|---|---|---|
| Report after | Automatic, or 1 / 2 / 3 / 5 / 10 minutes of game time at normal speed | Automatic |
| Vehicles | All / Trains only | All |

**Automatic** measures how long the vehicles of each line usually wait and reports a vehicle once it has been standing for two and a half times as long, but never before 1 minute and always after 5. Lines without enough measurements use 90 seconds. A single road vehicle waiting for a free place at a station is normal and only reported when others are stuck behind it; choose a fixed time to see those too. Measuring starts again after loading a game.

**Which causes can be recognised**

| Shown | Trains | Buses, trucks, trams | Ships, aircraft |
|---|---|---|---|
| Cannot find a path | yes | yes | yes |
| Waiting behind another vehicle | yes, if the other train is on its route | estimated, only close behind | no |
| Blocking each other | yes | rarely | no |
| Blocked by a vehicle stopped by you or a mod (e.g. a timetable) | yes | yes, only close behind | no |
| Blocked by a vehicle at a station | yes | no | no |
| Waiting for a free place at the station | no | yes | no |
| Waiting for a clear track | whenever none of the others applies | – | – |

Not recognisable: which signal is red, and jams caused by private cars, traffic lights or level crossings. These show "cause not known". A vehicle that has finished loading but cannot leave the station may not be reported by itself.

**Manual installation:** copy `stau_melder_1` to `<Steam>/userdata/<ID>/1066780/local/mods/` and activate the mod when loading a game.

## Deutsch

Steht ein Fahrzeug außerhalb einer Station ungewöhnlich lange, erscheint oben neben den Hinweisen des Spiels ein roter Knopf „Stau: 2“. Ein Klick öffnet die Liste, das Symbol in einer Zeile springt zum Fahrzeug.

- **Ketten statt Einzelmeldungen:** Stehen drei Züge und zwei davon nur wegen des ersten, gibt es einen Eintrag: den ersten Zug, seine Ursache und die beiden dahinter.
- **Nicht gemeldet:** Halte an Stationen, Fahrzeuge im Depot, selbst angehaltene Fahrzeuge (außer sie blockieren andere).
- Funktioniert in laufenden Spielständen, speichert dort nichts und ändert nichts an der Simulation.
- Prüft höchstens 4 Fahrzeuge pro Bild, egal wie groß die Karte ist.
- 13 Sprachen.

| Einstellung | Werte | Ab Werk |
|---|---|---|
| Melden nach | Automatisch oder 1 / 2 / 3 / 5 / 10 Minuten Spielzeit bei normaler Geschwindigkeit | Automatisch |
| Fahrzeuge | Alle / Nur Züge | Alle |

**Automatisch** misst je Linie, wie lange Fahrzeuge üblicherweise warten, und meldet ab dem Zweieinhalbfachen, frühestens nach 1 und spätestens nach 5 Minuten. Solange eine Linie noch kaum gemessen ist, gelten 90 Sekunden. Wartet ein einzelnes Straßenfahrzeug auf einen freien Platz an der Station, ist das normal und wird nur gemeldet, wenn dahinter andere festhängen. Mit einer festen Zeit siehst du auch diese. Nach dem Laden beginnt die Messung neu.

**Welche Ursachen erkennbar sind**

| Anzeige | Züge | Busse, Lkw, Straßenbahnen | Schiffe, Flugzeuge |
|---|---|---|---|
| Findet keinen Weg | ja | ja | ja |
| Wartet hinter einem anderen Fahrzeug | ja, wenn der andere Zug auf seinem Weg steht | geschätzt, nur dicht dahinter | nein |
| Blockieren sich gegenseitig | ja | selten | nein |
| Von dir angehaltenes Fahrzeug blockiert | ja | ja, nur dicht dahinter | nein |
| Fahrzeug an einer Station blockiert | ja | nein | nein |
| Wartet auf freien Platz an der Station | nein | ja | nein |
| Wartet auf freie Strecke | immer dann, wenn nichts anderes zutrifft | – | – |

Nicht erkennbar: welches Signal rot ist, und Staus durch Privatautos, Ampeln oder Bahnübergänge. Dort steht „Grund nicht erkennbar“. Ein Fahrzeug, das fertig geladen hat, aber nicht aus der Station kommt, wird möglicherweise nicht von sich aus gemeldet.

**Installation von Hand:** den Ordner `stau_melder_1` nach `<Steam>/userdata/<ID>/1066780/local/mods/` kopieren und den Mod beim Laden aktivieren.

## Development

Internals and findings about the game: see [CLAUDE.md](CLAUDE.md) (German).

```bash
pip install lupa
tests/run.sh
```
