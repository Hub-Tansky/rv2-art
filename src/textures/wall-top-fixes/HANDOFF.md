# Implement the approved wall-top prop fixes

The owner selected **B · Staggered sandbags**, **the frost-rimmed shovel**, **A · Cross lash on one crate**, and **the faint exhaust smoke loop**. Use the corrected overhead exhaust pipe shown in the approved smoke preview. The shovel takes the snow cap’s slot. The separate winter snow drift stays in its current slot.

This export is built against installed **rv2-art 17**. The game source reference is **RoboViolence2 `6585ea1`** (PR #234, pack 17). The local `RoboViolence2-main` working tree was older than that reference when this export was built. Start the implementation from current upstream code that includes PR #234.

## Install the art in the private pack

| Look | 4 × 4 atlas cell, zero-based | Approved change |
| --- | --- | --- |
| Winter Coming | 8 · row 3, column 1 | Replace the snow cap with the frost-rimmed shovel |
| Winter Coming | 11 · row 3, column 4 | Replace the tarp over two crates with one cross-lashed crate |
| Winter Coming | 14 · row 4, column 3 | Replace the old sandbags with B · Staggered |
| Scrap Deck | 5 · row 2, column 2 | Replace the freestanding exhaust stack with the overhead pipe |

1. From this folder, run `shasum -a 256 -c SHA256SUMS`. Compare the target pack’s two current atlases to the `base_sha256` values in [atlas-baseline.tsv](atlas-baseline.tsv). If both match, copy the two provided `wall_props.png` files from [main/textures/themes](main/textures/themes). If either differs, check the cell roles in the current pack and use [tools/build-atlases.py](tools/build-atlases.py) with the current pack root and a separate output directory. The tool replaces only the listed cells. The fitted [cell PNGs](cells) and the [approved masters](src) are also included.
2. Add [exhaust_smoke_atlas.png](main/textures/effects/exhaust_smoke_atlas.png) under `main/textures/effects/`. Merge [pack-rows.tsv](pack-rows.tsv) into `main/pack.tsv` by ID. The two theme IDs already exist and the smoke gets its own ID.
3. Validate with the game checkout’s `python3 tools/check-pack.py <art-pack>/main --base content/base-pack.tsv`. Follow the existing private art-pack release process. The overlay contains proprietary art under [LICENSE-ART.txt](LICENSE-ART.txt). Keep its PNG files in the private art pack and leave the public repository’s fallback assets available.

The game's pack checker passed on an isolated copy of Art Pack 17 with this overlay applied. The pixel comparison found exactly the four listed atlas cells changed. The art changes use the existing placement path. The smoke needs the client rendering change below.

## Animate the Scrap Deck exhaust in the client

1. Register `textures/effects/exhaust_smoke_atlas` as an optional texture. The supplied [base manifest row](game-base-pack-row.tsv) uses `source=missing`, the same convention as the existing decorative textures. Resolve through `bv2::assetPath`. Load and free a client-side texture alongside `tex_props` in `Map::loadMapPieces()` and `Map::deleteMapPieces()` in `game/src/MapRender.cpp`. Initialise its handle alongside `tex_props` in `Map::Map()`. A missing asset leaves the static pipe available.
2. Use the existing `props` list. Emit one smoke quad per `LOOK_SCRAP_DECK` prop at cell 5, gated by the same `r_mapProps` setting and atlas availability. Run and end-cap cells remain in their normal static pass. Use the client-side visual clock. `Map::updateLights(delay)` already increments `lightTime` before its enable check. Use `floor(elapsedSeconds * 16) % 32` to select the frame. A stable offset from the tile coordinates can stagger multiple pipes.
3. Use a horizontal quad at the centre of the pipe opening, `(P.x + 0.5, P.y + 0.5)`. Start with a side length around `0.57 * P.size`, aligned to the approved preview’s pipe-to-smoke ratio. Draw just above the prop plane and below the wall-light plane. At the reference revision those planes are `P.z + 0.005` and `P.z + 0.006`. Draw after the static props and before `renderLightWalls()`. Use straight-alpha blending, keep depth testing, disable depth writes and the static props’ alpha test for the smoke pass, and restore GL state. The alpha test clips the faint wisps at its usual 0.05 threshold. The art already caps peak opacity at 34/255.
4. The atlas is **1024 × 512**, with **8 columns × 4 rows** of **128 × 128 px** cells, row-major from the top left. The existing 4 × 4 `atlasUV()` is specific to wall-prop atlases. Use the PNG row orientation it documents when dividing by 8 and 4 for smoke. For bottom-origin local UV `(u, v)`, use `((frame % 8 + u) / 8, 1 - (frame / 8 + 1 - v) / 4)` with integer division for the frame row. Keep filtering within the padded cells. The [metadata](src/exhaust_smoke_atlas.json) records the (64, 64) anchor. The [APNG](review/Exhaust-smoke.apng) and [GIF](review/Exhaust-smoke-preview.gif) are review assets. The game texture is the PNG atlas.
5. The base fixture generator currently gives all declared textures a flat opaque color. Skip the smoke atlas in the generic fixture, or give it a transparent or small generated alpha mask. This preserves realistic fallback behavior and avoids rendering opaque smoke squares in the fixture.

## Verify the integration

- Run `map_props`, `asset_registry` and `autotest_art_pack_looks` in the normal test build. The existing look script uses **RuinDome** for Winter Coming and **Rig** for Scrap Deck. If those map seeds skip one of the target cells, use a test layout that exercises it.
- On the approved private art pack, check the shovel, single crate, and staggered sandbags on Winter Coming wall tops. Check Scrap Deck from normal play and editor views. The bore should look circular, the smoke should hug the opening and loop smoothly at game scale, and `r_mapProps 0` should hide both layers.
- Reload and change themes. Check the fallback pack, confirm Wasteland and Foundry render their existing static stacks, and inspect the Art Pack 17 joint collars on Scrap Deck pipe/cable runs of at least three cells.
- Client smoke rendering, a live match check and editor verification are the remaining implementation work.

## Reference files

[Approved cell preview](review/Approved-props.png) · [Approved smoke preview](review/Exhaust-smoke-preview.gif)

- `game/src/MapProps.h` defines the existing seeded placement and calls cell 5 the stack.
- `game/src/MapRender.cpp` handles texture life cycle, `atlasUV()`, `renderProps()` and `renderWalls()`.
- `game/src/MapThemes.h` defines `LOOK_SCRAP_DECK` and the look folders.
- `tests/autotest/art-pack-looks.txt` records the four reference maps.
