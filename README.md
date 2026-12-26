# Stuck Vehicle Alert

A mod for **Transport Fever 2** that tells you when vehicles are stuck, why, and who is waiting behind them.

> **Status:** tested in the game on a small map and on a large one (95,000 residents, 494 vehicles). See the open points in [CLAUDE.md](CLAUDE.md).

If a vehicle stands still outside a station for an unusually long time, a red button "Stuck: 2" appears at the top next to the game's warnings. Click it for the list, click the symbol in a row to jump to the vehicle.

With the [Notification Center](https://github.com/martincodes-transport-fever-2-mods/tpf2-notifier) mod active, the jams appear there as important messages instead of the own button and window.

- **Chains instead of single reports:** if three trains are standing and two of them only wait for the first, you get one entry: the first train, its cause, and the two behind it.
- **Not reported:** stops at stations, vehicles in the depot, vehicles you stopped yourself (unless they block others).
- Works in running savegames, stores nothing in them and changes nothing in the simulation.
- Checks at most 4 vehicles per frame, however large the map is.
- 13 languages.

| Setting | Values | Default |
|---|---|---|
| Report after | Automatic, or 1 / 2 / 3 / 5 / 10 minutes of game time at normal speed | Automatic |
| Vehicles | All / Trains only | All |

**Automatic** measures how long the vehicles of each line usually wait and notices a vehicle once it has been standing for two and a half times as long, but never before 1 minute and always after 5. Lines without enough measurements use 90 seconds. Reported right away is what does not clear up by itself: vehicles blocking each other or without a path. Everything else, such as queues at signals, at stations or behind a train held by a timetable, is reported after 10 minutes. A single road vehicle waiting for a free place at a station is never reported; choose a fixed time to see those too. Measuring starts again after loading a game.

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

## Development

Internals and findings about the game: see [CLAUDE.md](CLAUDE.md).

```bash
pip install lupa
tests/run.sh
```
