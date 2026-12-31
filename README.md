# Robo Violence 2 art pack

The art of [Robo Violence 2](https://github.com/Hub-Tansky/RoboViolence2): textures, skins, models, fonts and sounds that
the game downloads on first run and stacks over its free placeholder pack (ADR 0069, ADR ROBO-260).

**This is not free software.** The game is GPL-3.0-or-later; this pack is a separate work under
[LICENSE-ART.txt](LICENSE-ART.txt) (`LicenseRef-RV2-Art`). See [NOTICE.txt](NOTICE.txt) and
[TRADEMARKS.md](TRADEMARKS.md). The game runs without it.

## Layout

- `pack/main/pack.tsv`: one row per file (id, file, type, format, author, tool, licence, source), checked by the
  game repo's `tools/check-pack.py --base content/base-pack.tsv`.
- `pack/main/textures/...`: files at the same ids as the base pack.
- `pack/main/models/<name>.DKO` with their PNG textures beside them: CTF flags (10 frames, a 1 s loop) and flag pods,
  converted with the game repo's `tools/gltf-to-dko.py` (ADR ROBO-247). Batch 2 adds the 14 weapon models plus
  Hand, Rocket, Douille, Gib, LifePack and Antena, exported straight from Blender. The DKO loads its texture by file
  name from its own folder, so the batch 2 texture rows use `<name>-texture` ids that override nothing.
- `pack/main/models/shells/<name>-free`, `-blue`, `-red` and `pack/main/models/mounts/<gun>` (game ROBO-465): 28 of the 29 ball bodies v2 (without Vortex) and
  the eight guns with their shoe and grip, additive ids. Copied from the owner's handoff `Assets/20261230-ball-bodies-v2` (sources, catalog
  and `tools/build.py` are there); its picker icons are left out, because the game draws the cards in 3D.
- `pack/main/fonts/Teko-Medium.ttf` at id `fonts/babo`: the game font, baked at load (game ADR 0067, ROBO-265).
  Teko is under the SIL Open Font License 1.1 (`fonts/OFL.txt`), not the art licence.
- `pack/main/fonts/` Teko SemiBold and Bold (`fonts/title`, `fonts/title-bold`) and Barlow Semi Condensed Medium and SemiBold
  (`fonts/body`, `fonts/body-strong`, OFL-1.1, `fonts/OFL-Barlow.txt`): the interface fonts (game ROBO-263).
- `textures/ui/`: interface art from GUI round 7 (weapon and counter icons at 128, inset tiles, menu
  background), exported with `src/ui/export_ui.py`, which also draws `textures/snowflake`.
- `src/ui/glyphs/*.svg`: the 15 interface glyphs as vectors; the pack has them as 128 px PNGs (game ROBO-442). They need a game that draws them with mipmaps, so a client older than game PR #401 keeps an older pack.
- `textures/ui/mouse-left`, `mouse-right`, `mouse-middle` (64 px, white on transparent, by the owner with Codex and Python): the mouse
  button pictograms the Welcome screen's key chips draw for Mouse1, Mouse2 and Mouse3 (game ROBO-314); review sheet `src/ui/mouse-glyphs-review.png`.
- `textures/ui/report-player`, `player-rules`, `report-copy`, `report-email` (64 px, white, tinted by the game) and the match menu's Team icons
  `team-auto-assign`, `team-spectate` (64 px, white) and `team-join-blue`, `team-join-red` (128 px, full colour, drawn untinted; the Carbide shell):
  game ROBO-150. SVG sources and the ball renderer (it reads the owner's private Carbide GLBs) in `src/ui/reporting/`.
- `fonts/RubikIso-Regular.ttf` (`fonts/spray`, OFL-1.1, `fonts/OFL-RubikIso.txt`) and `textures/effects/spray_paint`, `spray_wear`,
  `spray_marks`: wall sprays (game ROBO-297). Masters in `src/textures/map-c/`: C01 paint sheet v1, the owner's v2 handoff
  (sentences, marks atlas, manifest, preview), export contact sheet and report; cut by rv2-docs `map-art-round-c/tools/export_map_c.py`.
- `src/textures/batch3/`: HUD icon masters, contact sheets and the delivered rows; `delivered/` keeps glowTrail and Smoke2 as
  delivered, before they were turned to run along the trail (the game maps a trail's V along it).
- `textures/themes/<look>/floor_plate_*`, `floor_decals`, `wall_top_*`, `wall_side_*`, `wall_trim_*`, `wall_decals`: map pieces
  (round A, ROBO-291), new ids the game assembles by neighbours (ROBO-292, ROBO-293); `tex_*` stay. Sheets as generated,
  contact sheets and mock maps in `src/textures/map-a/`.
- `src/textures/floor-grime/` (ROBO-444): the owner's masters for `floor_decals` cells 11 (grime along a wall) and 12 (grime in a corner),
  and `wall_decals` cell 11 (grime at the foot of a wall face);
  `patch_decals.py` puts them into the atlases. Re-run it after any `export_map_a.py` re-export.
- `textures/themes/<look>/wall_props` (RGBA 4x4) and `glow_sprites` (RGB 4x4, light on black, drawn additively), and
  `textures/effects/ember`, `smoke_soft`, `steam`, `dust` (128): map art round B (ROBO-294), used by map lighting
  (ROBO-295; glow sprites draw only where the pack has them) and wall-top props (ROBO-296). Picked sheets, contact
  sheets and the export report in `src/textures/map-b/`. After export, `src/textures/map-b/join_runs.py <export themes> <pack themes>`
  fits the pipe and cable ends onto their runs and puts a collar over every joint (ROBO-308); `build-release.sh` checks it.
- `src/textures/wall-top-fixes/` (ROBO-311): owner-approved replacements in `wall_props` made after round B: Winter Coming
  cell 8 frost-rimmed shovel, 11 one cross-lashed crate, 14 staggered sandbags; Scrap Deck cell 5 an overhead exhaust pipe.
  Masters in `src/`, fitted cells in `cells/`; `tools/build-atlases.py` patches only those cells into a pack's atlases
  (re-run it after any `export_map_b.py` re-export). `textures/effects/exhaust_smoke_atlas` (1024x512, 8 x 4 frames of 128,
  16 fps, straight alpha, metadata `src/exhaust_smoke_atlas.json`) is the smoke loop the game draws over that pipe.
- `src/textures/winter-ice-crust/` (ROBO-367): the owner's Ice Crust v2 handoff for Winter Coming `wall_*` and `tex_wall_center`:
  snow masters, notes, checksums and an optional game patch (ROBO-368). It replaces those round A and B exports: copy the
  textures back after any `export_map_a.py`, `export_map_b.py` or `build-atlases.py` re-run.
- `src/models/<name>/`: Blender sources, glTF exports and top-down comparisons of those models. Not in the release.
  `src/models/batch2-README.md` lists the weapon attachment dummies (`flash<n>`, `eject<n>`) and animated frames.

- `pack/main/sounds/<name>.ogg` (OGG Vorbis mono 44100 Hz, the base pack's file names): the game sounds, batches 2 to 5 (game ROBO-312). They are **not** under the art licence: each keeps its source's
  Creative Commons licence (CC0-1.0, CC-BY-3.0, CC-BY-4.0 or CC-BY-SA-3.0), named in its `pack.tsv` row with author and
  source, and credited in `sounds/CREDITS.txt` (`check-licence-rows.py` requires the entry). Masters and the licence list
  stay on the owner's Mac (`Assets/sounds/new_sound_handpicked_try2/`, rv2-docs `20-product/game assets/New-sounds/sounds-licensing-try2.md`).
  `GrenadeRebond`, `overHeat`,
  `Button`, `ControlOver`, `Write`, `Chat` and `impact` are 0.05 s of silence (`sounds/<name>.ogg`) until their
  sounds arrive, so the base pack's placeholders don't play.

### Adding or replacing a sound

1. `tools/convert-sound.sh <source> pack/main/sounds/<name>.ogg` (any format ffmpeg reads; a third argument is an ffmpeg
   filter, e.g. `atrim=0.10:0.55`). Music is copied in as delivered, OGG stereo 44100 Hz, as `sounds/Menu.ogg` and `sounds/Music.ogg`.
2. In `pack/main/pack.tsv` add or edit the row: id `sounds/<name>` (the base pack's id), file, `sound`, format, author, tool,
   licence (SPDX id), source URL. For a silence row replace file, format, author, tool, licence and source.
3. In `pack/main/sounds/CREDITS.txt` add or edit the entry: file name, title and author, source, licence, changes.
4. `python3 tools/check-licence-rows.py pack/main/pack.tsv`, then release as below.

A new sound id the game doesn't load yet (`scrapdeck`, ROBO-277) also needs its row in the game's `content/base-pack.tsv`.

## Release

1. `tools/build-release.sh <n>` builds `rv2-art-<n>.tar.gz` (reproducible) and prints its SHA-256. Needs GNU tar, Python 3
   with numpy and Pillow (the wall_props join check).
2. `tools/publish.sh rv2-art-<n>.tar.gz <sha256>` asks for the title (also used as the release notes) and to submit, then publishes.
3. In the game repo, pin version, URL and SHA-256 in `game/src/ArtPack.cpp`.

Never delete or replace a published release: installed games keep using its URL and hash.

## Releases

| Version | Content |
|---|---|
| 1 | Four map looks (floor, floor dirt, wall), sky, crosshairs, menu cursor, HUD flags, minimap dots, halo, shadow, splash |
| 2 | Pack 1 plus 17 full-colour ball skins with team masks (faces 01-03, 05-07, 08 as `skin10`, 09, 14-16, 18, 20-23, 25) |
| 3 | Pack 2 plus CTF models: BlueFlag, RedFlag (animated), BlueFlagPod, RedFlagPod |
| 4 | Pack 3 plus the game font: Teko SemiBold (OFL-1.1) replaces `babo.tga` |
| 5 | Pack 4 plus batch 2: all 14 weapon models (Knifes, Shield and ShieldMagnet animated), Hand, Rocket, Douille, Gib, LifePack, Antena |
| 6 | Pack 5 with fixes from the owner's playtest: Hand gets the `flash1` dummy that grenade and molotov throws start from (without it the throw did nothing), and the font is Teko Medium (500), slimmer than SemiBold |
| 7 | Pack 6 plus batch 3 combat effects: 10 hit splatters (white, tinted by the game), drip, explosion and bomb marks, smoke, glows, muzzle flash, hit vignette and 3 HUD icons; Knifes is now a ring of 8 blades, and Hand is re-exported with its `flash1` from source |
| 8 | Pack 7 with a black ball shadow: `BaboShadow` was white, and the game draws the player shadow untinted, so balls had a white glow under them |
| 9 | Pack 8 with round fixes 1: Pineapple grenade with a matching HUD icon, Break Action shotgun, Caged Ceramic SMG (85% of the old size), Honed Steel menu cursor, and the ten blood splats at 70% radius (`blood05` is now a pooled shape; the game tints them red again) |
| 10 | Pack 9 with SMG, ShotGun and Grenade at the right size: their DKOs had been exported at 100 units per metre instead of 200, so the guns sat half size inside the ball; `check-dummies.py` now checks the rail position |
| 11 | Pack 10 with round fixes 2: Twin Red Shells shotgun ammo icon (`CartridgeIcon`), Olive Wrap Molotov icon, Lighter Brass casing texture (`Douille.png`; the casing mesh is unchanged) |
| 12 | Pack 11 plus map art round A: per map look 6 floor plates, floor and wall decal atlases, 6 wall-top pieces, 6 wall sides and 4 trims (96 new textures; the game uses them once ROBO-292 and ROBO-293 land) |
| 13 | Pack 12 with a red hit vignette: `screenHit` was still the oil and coolant green of pack 7, and the game draws it untinted, so taking a hit showed green splatter at the screen edges after pack 9 made blood red again |
| 14 | Pack 13 plus map art round B: per map look a glow sprite atlas (lamps, vents, lava cracks, light pools) and a wall-top prop atlas, and four particle textures (ember, soft smoke, steam, dust); the game draws glow sprites from this pack on, props once ROBO-296 lands |
| 15 | Pack 14 plus the new interface (GUI round 7): Teko SemiBold and Bold, Barlow Semi Condensed Medium and SemiBold, 15 weapon and 3 counter icons rendered from the shipped models (Minibot drawn), UI glyphs and inset tiles, menu background; and the snowflake |
| 16 | Pack 15 with readable ball skins (ROBO-309): each of the 17 faces re-projected over a whole hemisphere, the same face on the back, and the team mask a belt between them, so a rolling ball always shows a face and its team colour (before, the face was a small patch near the pole) |
| 17 | Pack 16 with wall-top pipe and cable ends joined onto their runs in all four map looks: the ends were drawn at another height, thickness and shading than the runs, so every run showed a step at its ends; now every joint sits under a collar, with no cross-fades (`join_runs.py`) |
| 18 | Pack 17 with approved wall-top replacements (ROBO-311): Winter Coming shovel, one cross-lashed crate and staggered sandbags; Scrap Deck overhead exhaust pipe and its smoke loop `textures/effects/exhaust_smoke_atlas` |
| 19 | Pack 18 plus 41 game sounds from batches 2 to 5 under their Creative Commons licences (`sounds/CREDITS.txt`), and silence for `GrenadeRebond`, `overHeat`, the five menu sounds and both music tracks until their sounds arrive (game ROBO-312) |
| 20 | Pack 19 plus mouse button pictograms for the key chips (game ROBO-314) |
| 21 | Pack 20 plus wall sprays (game ROBO-297): Rubik Iso font (`fonts/spray`, OFL-1.1), spray paint bands and drips, a wear mask, and the owner's 9 wall marks |
| 22 | Pack 21 with sound round 2: menu music `Menu.ogg` and in-game music `Music.ogg` (Alexandr Zhelanov, CC BY 3.0) replace their silence, a new `equip` pickup sound, a new `ftook` take, and both team cheers twice as loud |
| 23 | Pack 22 with new Winter Coming walls (ROBO-367): the owner's Ice Crust v2 snow on wall tops, sides, trims, decals and props, white instead of grey, with rims and corners that join; the roof vent light is gone, because it burned out to a white block on the snow |
| 24 | Pack 23 with gun and hit levels rebalanced (ROBO-412): `hit` and `hit1` louder, `hit2` starts at once (it had 0.24 s of silence), `SMG`, `Sniper`, `Shotgun` and `DualMachineGun` 5 to 8 dB quieter, `ChainGun` one shot instead of a whole burst per shot; same recordings |
| 25 | Pack 24 with new sounds (ROBO-415): a heavier `ChainGun`, a deeper `SMG` with a longer tail, a `Sniper` with a returning echo, metallic `hit1` and `hit2`, and three different `BaboCreve` deaths, all layered from CC0 recordings |
| 26 | Pack 25 with every sound as OGG instead of WAV (game ROBO-392, same recordings), without the unused `BombMark` texture (game ROBO-377) |
| 27 | Pack 26 with new wall-base grime on the floor (ROBO-444): the old strips ended in hard vertical edges and, in three looks, stopped short of the wall, so single floor plates looked like dark tiles; the new ones fade out and touch the wall |
| 28 | Pack 27 with the same new grime at the foot of the wall faces (ROBO-444): the old strips there also ended in hard vertical edges, so parts of a wall base looked like dark blocks |
| 29 | Pack 28 with three new ricochets (ROBO-460): `ric3` and its copy `ric5` were a distorted gunshot, about 10 dB louder than `ric1`, and `ric4` was a copy of `ric1`; now all five files are different ricochets at a similar level |
| 30 | Pack 29 with the 15 interface glyphs at 128 px instead of 32, same shapes (ROBO-442): sharp at 1440p and 4K |
| 31 | Pack 30 with 28 modelled ball bodies (free, blue and red) and eight guns with their mount (game ROBO-465), without the 17 painted faces they replace |
| 32 | Pack 31 plus eight interface icons (game ROBO-150): reporting a player by email, the player rules, and new Team icons in the match menu |
