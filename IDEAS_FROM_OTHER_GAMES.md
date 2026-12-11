# Ideas from Thief 2, The Dark Mod and System Shock 2

Collected 8 December 2026 from read-only reviews of the three games and one in-game test session on Bafford. Co-op is tracked separately (see the end of this file). Nothing here is built yet.

Status words used below:

- Tested: seen working in the remaster.
- Found: the engine pieces exist (names in the exe, scripts in the DLLs), but nobody has run it.
- Idea: a design only; it needs our own Squirrel code.

## Already proven in the remaster

| What | Status | Notes |
|---|---|---|
| Thief 2 "new sky" (gradient, cloud deck, moon, stars) | Built (Night Skies) | A mission DML such as `dbmods/miss2.mis/sky.dml` with `TagBlock "SKYOBJVAR"`, `STAROBJVAR`, `CLOUDOBJVAR` and `CELOBJVAR1` blocks. Textures go in `fam/skyhw/`. It replaces the painted sky completely and only applies when a mission starts fresh, not when a save loads. Working values were copied from The Tarnished Mirror's miss23 (decoder: `scratchpad qt/skydec.py`, re-create it if the scratchpad is gone). |
| Tilting the view from a script | Tested | `Camera.StaticAttach` to a marker teleported with facing `(0, -60, heading)` points the view up; `Camera.CameraReturn` gives it back. Useful for keyhole peeks or short scripted looks. |
| Thief 2 zoom commands (`zoominsome` etc.) | Tested, not there | "Unknown command". A spyglass would need another route. |
| `Engine.SetFog` and `Engine.SetWeather` from Squirrel | Tested, no effect | Rain and fog need DromEd room flags (see Rain below). |

## Night Skies (built 2026-12-10)

Built as the first part of Taffer's Visuals (tfvis.kpf, source tpvisuals + nightsky). It doesn't use a mission DML: `Engine.SetTagBlock(block, field, value)` writes the sky blocks from a script on every load, so a settings file can switch it per mission. Colours must be passed as text ("r, g, b"); a vector keeps only its first number. Our own moon, cloud and star files (nightsky/make_sky_textures.py). The remaster ships no `fam/skyhw/stars.bin`, which is why no stars showed in the first test.

## Guard evidence (biggest gameplay idea)

Thief 1 already has a native evidence system that the original missions barely use. Scripts `WatchMe`, `GoMissing` and `SecureDoor` are in `gen-windows-x86_64.dll`. The gamesys has AI watch responses on `MissingLoot`, `bloodstain`, `M-SecureDoor` and `Door`, and the guards have the voice lines for them (small find, breach, missing item, large find). Finding evidence adds `M-FoundEvidence`, which keeps a guard's alert at 2 or above.

| Idea | How | Effort | Status |
|---|---|---|---|
| Guards notice missing loot | Put `GoMissing` on loot in plain view (or spawn a `MissingLoot` marker when loot is taken). Roll a chance so loot-heavy levels don't stay on alert. Some missing-item lines name mission items; filter them. | S-M | Found. One test was inconclusive: moving a purse into the inventory by script did not create the marker. Retry with a real pick-up. |
| Guards notice doors left open, and close doors behind themselves | `SecureDoor` on doors that start closed. Door closing is new Squirrel. | S / M | Found |
| Doused torches noticed and relit | Mark the torch suspicious, then send a guard over (Dark Mod uses a 40% chance) and relight it. No relight animation or line exists. | M | Idea |
| Blood stains from sword and arrow hits | Spawn the native `bloodstain` object, which already carries the watch response. | S | Found |
| Hanging rope and vine arrows noticed | Skip the Climbing Routes ropes. | S-M | Idea |
| Pickpocketing noticed | Half the time, 5 to 25 s later (Dark Mod numbers). No matching voice line. | S-M | Idea |
| Servants fetch a guard | Walk the servant to the nearest awake guard, then send that guard to the spot. | M | Idea |

New guard speech is not possible without a rebuilt gamesys.

## New tools and actions

| Idea | Source | Notes | Effort |
|---|---|---|---|
| Pinch out candles | The Dark Mod | Frob a lit candle to put it out. Pairs with guards relighting. | S |
| Hand-thrown flare | Thief 2 | BUILT 2026-12-11 as Flares (tftools 1.3.0). The native `LightFlare` works (tested) but ours is Squirrel: lit in hand (bodiless light attached to Garrett), thrown as a grenade. | S |
| Flash mine | Thief 2, The Dark Mod | BUILT 2026-12-11 as Flash Mines (tftools 1.3.0): drops a real Flash Bomb on the spot (native blinding, tested). | S |
| Invisibility Potion (the Shadow Draught idea, dropped 2026-12-11 as the same thing) | Thief 2, The Dark Mod | BUILT 2026-12-11 as the Invisibility Potion (tftools 1.3.0), with Thief 2's own trick: AI_Visibility held at 0 and its "Last update time" kept ahead of now. | S |
| Magpie's Eye draught | System Shock 2 (psi radar) | Loot within about 40 ft glints on screen for 20 s (`DarkOverlay.WorldToScreen`). | S |
| Hooded lantern | The Dark Mod | Carried light that also raises the light gem. Reuse the flare-arrow light. | S-M |
| Disarm mines with lockpicks | The Dark Mod | Gives the mine back as an item. | S |
| Auto-search bodies | The Dark Mod | Frob a knocked-out guard to take keys and items. | S |
| Snare Arrow | System Shock 2 (telekinesis) | Pulls a loose valuable into the inventory. Unknown whether arrows report small objects they hit. | S-M |
| Keyhole peek | The Dark Mod | Part of the Listening Cone. Uses the camera tilt found above. | M |
| Combination safes | The Dark Mod, System Shock 2 | Number dials placed with the DromEd pipeline. Codes hidden in Treasure Notes. | M-L |
| Spyglass | Thief 2, The Dark Mod | The zoom commands don't exist, so this needs another way to zoom. | ? |

## Campaign systems

| Idea | Source | Notes | Effort |
|---|---|---|---|
| Guild training ranks | System Shock 2 stats | Buy rising ranks in the shop (Vitality: more health, Shadowcraft: harder to see, Light Feet: speed, Deft Fingers: faster picks) at escalating prices, like the rope upgrades. After some missions, pick one permanent perk (cheaper prices, stronger potions). | M |
| Stealth ledger | The Dark Mod | Count times seen, suspicions and searches. This is the scoring the Contracts idea needs. | M |
| Secrets counter | Thief 2 | "Secrets found X of Y". Could link the treasure notes, map fragments and route caches. | M |
| More pickpocketing | Thief 2 | Purses and keys on guards' belts. The engine and stats screen already support it. | S-M |
| Gong alarm countdown | System Shock 2 | Ringing a gong starts a timer; the watch arrives unless the bell rope is cut. | M |
| Randomised container loot | System Shock 2 | Changes the gold balance, so check it against the campaign gold totals. | M |
| Fence's dead-drop | System Shock 2 replicators | A mid-mission vendor paid from the purse. A password in a note unlocks a cheaper list. | M |
| Per-difficulty shop stock and starting gold | The Dark Mod | Small change to the black market and shop. | S |
| Charms, bestiary studies, respawn shrines | System Shock 2 | Lower value. | M-L |

## Changes to mods we already have

- Slow-Fall: a warning sound 1.5 s before it ends and more steering in the air (The Dark Mod does both).
- Vine arrows: a water arrow on a vine makes it longer (The Dark Mod).
- Glass Eye: the Thief 2 scouting-orb frosted-lens overlay (`RES/camera.crf`); the engine seems to have the code for it. (The Scouting Orb, built 2026-12-11, draws its own lens as an overlay picture.)
- Music boxes: Thief 2's `Victrola` script is in the remaster's DLL; Thief 2 and The Dark Mod both have phonograph or music-box models and tunes.

## Rain, snow and fog

The renderer supports them (The Tarnished Mirror has rain), but rain and fog only appear in rooms flagged "Local Weather" when the level is portalized. That means the DromEd rebuild used for Climbing Routes, plus our own rain texture and sound. Effort M-L.

## Bigger jobs

- Security cameras and alarms: Thief 1 already has a `SecCamera2` type, placed only in Cragscleft. The alarm logic is a Squirrel rewrite of Thief 2's `CameraAlert`. Mechanist technology may not fit Thief 1's setting.
- Turrets: large.
- Robots and Mechanists: not recommended. Their animations need a merged motion database and their voices need a rebuilt gamesys.

## Art and sound sources

| Source | Formats | Licence |
|---|---|---|
| Thief 2 (D:\SteamLibrary\steamapps\common\thief_2) | Same as Thief 1: .bin models v3/v4, GIF textures, 22 kHz ADPCM wav. Drop-in, but ship under new names (14 texture names clash). | Eidos/Square Enix. Fine on your own PC. Shipping it in a public Thief 1 mod is redistribution; the safer route is a mod that copies files from the player's own Thief 2 install. |
| The Dark Mod (D:\Games\The Dark Mod) | LWO/ASE models, DDS textures, OGG sounds. Converter in the scratchpad (`tdm_assets\scripts\tdm2bin.py`); nine sample models converted. Max about 2100 triangles per model with our .bin writer. | CC BY-NC-SA 3.0. Credit the Dark Mod team, keep it free, keep converted files in their own folder with a licence file. About 90 cgtextures files may not be redistributed. Steam Workshop terms conflict with "non-commercial". |
| System Shock 2 | Sci-fi art, little use. | Same position as Thief 2. |

Useful Dark Mod assets: music box with lid and figurine, music-box tunes, smoke-puff textures, hand bell and chimes, a slow-fall potion bottle, vine arrow, parchment art, about 150 inventory icons.

## Engine leads from System Shock 2 Remastered

- The Thief remaster is the newer engine build. System Shock 2's overlay and game script services (`ShockOverlay` and others) are names only in Thief, which is why they crash. No script can fix that.
- Console commands: Nightdive's own System Shock 2 scripts put the whole command in one string, e.g. `Debug.Command("set x 1")`. The NewDark API is `Debug.Command(cmd, arg)`, where `arg` is one string that can hold several words, so the "two-argument limit" is probably not a real limit. The earlier failures were binding variables such as `mouse_sensitivity`, which scripts can't set at all. Worth one quick test of both forms before relying on it.
- HUD layer limit: their scripts draw the whole UI fresh every frame in `DrawHUD` (DrawLine, DrawBitmap, DrawString) instead of using TOverlay layers, which avoids the limit of about 15 layers per frame. From the wheel work we know `DrawBitmap` scales with the 853x480 canvas and looks blurry at high resolution, so this suits lines, text and simple shapes rather than item pictures. The limit of about 128 bitmaps per session still applies.
- Cursor control might be possible with the `g_nativeMouse` and `g_nativeMouseCustomCursors` cvars or by replacing `gfx/cursor_ss2.png` / `gfx/cursor_none.png` in `base.kpf`. That might finally let the weapon wheel hide or change its cursor. Untested; needs a human eye because screenshots don't capture the Windows cursor.
- Optional features: a mod can switch a feature on by checking for a small flag file, with no menu needed, e.g. `Engine.FindFileInPath("resname_base", "scriptdata\\" + name, out)` as System Shock 2's SCP mod does. A tiny add-on package containing only the flag file could turn features on.
- Short scripted camera moments: their cutscene script uses `Camera.DynamicAttach(cameraObj)`, then `Camera.DynamicAttach(player)` to return. Our test with `StaticAttach` (see the top of this file) worked.

## Co-op

Separate investigation, still running. Code and scripts are in `mods-src/_coop/` (`dxgi_proxy.c`, `coop_run.ps1`, `mp2.ps1`). Short version as of 8 December 2026:

- Launch options `-multiplayer -lg-unset no_network -lg-set net_media=lan` give a working LAN host on UDP 5069.
- A proxy `dxgi.dll` (only in the game folder during tests) sets the network player limit, and a second copy can join.
- Both copies can load the same Quick Save. On its own that leaves both paused, because Thief never starts the network sync step (System Shock 2 starts it from its loading screen).
- Proxy v3 hooks the game's per-frame network code and starts the sync itself. With it, both copies unpause and play in the same mission (tested 8 December 2026).
- With "Default Avatar" archetypes added by DML and the proxy flushing the network message queues, each copy now shows the other player as a moving Hammerite statue (positions sent by script). See `mods-src/_coop/README.md`.
- Real co-op still means months of reverse-engineering (AI, doors, loot and saves would all need syncing).
