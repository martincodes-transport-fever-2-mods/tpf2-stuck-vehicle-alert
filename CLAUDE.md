# Stuck Vehicle Alert: development notes

Mod for Transport Fever 2 (Lua 5.2, game build 35924). Reports vehicles that stand too long on the way, with the culprit and those waiting behind it. What it does for players and which causes can be recognised is in the README.

**As of 2026-12-23:** verified in the game on a small test map and a copy of the large map, also as a standalone mod.

## What matters to the user

- Works in running savegames without manual steps.
- Lightweight: large map with about 75 mods. Only a few vehicles per frame, never all at once.
- Show the actual culprit, not every waiting vehicle separately.
- Report when the time really is unusual, not after a fixed limit (the user found 3 minutes too long). That is why the mod measures by itself by default.
- Short, neutral texts in all 13 languages.
- Test only in a copy of a savegame or on a test map, never in the real savegame. Ask before testing in the game.
- Do not publish without explicit approval.

## Layout (`stau_melder_1/`)

The folder name and the `stau_melder` identifiers are the mod's ID in savegames. Do not rename them.

| File | Purpose |
|---|---|
| `mod.lua` | settings, stored in `game.config.stauMelder` |
| `strings.lua` | **generated** by `tools/make_strings.py`, edit only there |
| `image_00.tga` | **generated** by `tools/make_icon.py` |
| `res/config/game_script/stau_melder.lua` | entry point, `guiUpdate` only; switches off after 5 errors |
| `res/config/style_sheet/stau_melder.lua` | button colour |
| `res/scripts/stau_melder/scan.lua` | checks vehicles in turn, finds the one in front and the cause |
| `.../chains.lua` | groups waiting vehicles into chains, pure computation |
| `.../patience.lua` | learns the usual waiting time per line and derives the report limit |
| `.../window.lua` | button and window |
| `.../notify.lua` | sends the jams to the Notifier mod, if active |

The mod runs **in the UI only**. The UI may read the engine, so it needs neither `save`/`load` nor script events, and the savegame stays untouched. Standing times and learned waiting times start over after loading.

## What the game API offers

Sources: [API documentation](https://transportfever2.com/wiki/api/index.html), strings in `TransportFever2.exe`.

- `transportVehicleSystem.getVehiclesWithState(state)`: `EN_ROUTE` and `GOING_TO_DEPOT` leave out station and depot by themselves. The list of vehicle ids is fetched once per round, the vehicles themselves are read spread out.
- `TRANSPORT_VEHICLE`: `state`, `noPath`, `userStopped`, `carrier`, `line`.
- `MOVE_PATH`: `dyn.speed`, `dyn.pathPos`, `dyn.approachingStation`, `path.edges`. Also `blocked` and `dyn.timeStanding`, whose meaning is undocumented. The mod therefore measures the standing time itself via `GAME_TIME.gameTime` and only writes both values to the log.
- Ships and aircraft have `MOVE_PATH_AIRCRAFT` instead of `MOVE_PATH`.
- `transportVehicleSystem.getVehicles(tracks, false)`: which vehicles are currently on these track pieces. This is how the mod finds the train in front.
- Nothing comparable was found for roads. The vehicle in front is estimated from the same or the two following path edges.
- **Built-in warnings:** button `menu.warningsButton`, window `warningsWindow`. The API documentation lists no function to add entries there, hence the separate button next to it. For vehicles the game binary only contains the warnings "No path" and "Trains mutually blocked".

## Existing mods (searched 2026-12-23)

Searched the descriptions of about 680 Workshop entries, none describes a report for stuck vehicles. Closest: "Statistics++" (3238328414, information on trains waiting at signals) and "Advanced Statistics" (2454731512, number of waiting vehicles). Both were judged by their description only. The transportfever.net filebase was not searched.

## Verified in the game (2026-12-23, test map with 3 buses and 2 trains)

- The button sits right of the exclamation mark; list, jump and vehicle window work.
- `gameTime` counts milliseconds. `timeStanding` jumps back and `blocked` was always 0, both are useless.
- Road: `pos01` counts in driving direction. Waiting buses sometimes overtake each other on the side lane, so a later arrival can be in front.
- In a queue vehicles keep creeping a few metres. The standing time therefore only restarts after 30 m.
- **`getBlockedTrains()` is useless:** a train at a signal behind another one is missing, only mutually blocked trains appear (as a flat list of trains). Instead the mod uses `transportVehicleSystem.getVehicles({ track }, false)` to find the first train on its own path, about 0.06 ms per query.
- `approachingStation` is also true for trains at a signal out on the line and therefore only counts on roads.
- `menu.warningsButton` sits in a free-positioning layout: `addItem` puts things in the middle of the screen, only `layout:setAlignment(index, x, y)` moves them into place. Left of it sits the Industrie-Arbeiter button.
- `openWindow(id, false, 0)` needs all three arguments.
- Never translate texts inside a click, do it in the next frame (`window.settle`).

## Large map (2026-12-23, population 95,000, 494 vehicles)

- Same frame rate with and without both mods (45 and 44 fps, 16 s each).
- `getVehicles` costs 1 to 2 ms per query there, no matter how many track pieces. Hence one train per frame and halving instead of piece by piece; before that there was a 0.9 s stutter. Afterwards 0.2 ms on average, 13 ms at most.
- `userStopped` is also set by the Timetables mod when it holds vehicles in a station. Hence the text "stopped (by you or a mod)".
- Single trucks at a loading station are the normal case and made up almost all reports.

## Still to verify in the game

1. A train that is fully loaded but cannot leave the station (`AT_TERMINAL`): it does not report itself, but appears as the culprit when others wait for it.
2. Switches and crossings: if the blocking train is not on its own path, the mod only says "waiting for a clear track".
3. Do the automatic times feel right over several hours of play?
4. Ships and aircraft.

## How to work

1. Verify instead of guessing: game files, API documentation or log.
2. Test first: adjust the tests, then change the code, then run `tests/run.sh`. The fake API aborts on unknown fields.
3. Check in the game and search the log (`crash_dump/stdout.txt`) for `[Stau-Melder]`.

To install, quit TF2 and copy `stau_melder_1` to `<Steam>/userdata/<ID>/1066780/local/mods/`. Never overwrite it while the game is running.

## Rules

- Code, comments, log messages and docs in English. Game texts stay translated in `strings.lua`.
- Do not keep API results across frames, copy numbers right away.
- Query components only if the entity still exists and matches the vehicle type.
- Create window parts once and only relabel them afterwards, do not delete them continuously.
