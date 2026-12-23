# Winter Coming • Ice Crust with snow on props

[Wall preview](review/Snow-on-wall.png) · [Prop comparison](review/Prop-comparison.png) · [Atlas on light and dark](review/wall_props.png)

The top row of the prop comparison shows the first Ice Crust pack. The bottom row shows this revision. The doorway is an offline test layout using the game's placement rules. The only texture changed since the first Ice Crust pack is [wall_props.png](main/textures/themes/winter-coming/wall_props.png).

**For an existing Ice Crust installation**, check the earlier files from the pack root against previous-ice-crust.sha256 and replace just that atlas in main/textures/themes/winter-coming/. The other 18 textures are identical. For a fresh installation over pack 22, use the full overlay below.

[Corner comparison](review/Corner-comparison.png) · [DM-CyberLab](review/DM-CyberLab-compare.png) · [DM-RebelBunker](review/DM-RebelBunker-compare.png) · [RuinDome](review/RuinDome-compare.png)

Left is installed pack 22. Right is the proposed replacement. The [side comparison](review/Side-joins.png) shows the original above the update. These are offline previews using the current map rules. The corner view approximates a raised wall with an oblique camera. Full maps are overhead and omit wall faces, players, additive sprites, weather and GPU filtering.

## Apply to a private art pack copy

1. From this folder, run `shasum -a 256 -c SHA256SUMS`. Check the destination against [baseline-wall.sha256](baseline-wall.sha256) from its pack root before merging. Conflicts mean the art has changed since this handoff.
2. Merge only the 19 files under [main/textures/themes/winter-coming](main/textures/themes/winter-coming/) into the same path in a copy of the complete private art pack. Preserve all other files and manifest IDs. For release, update provenance for these rows using [manifest-rows.tsv](manifest-rows.tsv). This is a partial overlay, so keep the full pack manifest.
3. In the game checkout, run `python3 tools/check-pack.py /path/to/copy/main --base content/base-pack.tsv`. Preview the three maps at normal and editor zoom. Check L turns, single cells and pillars with map lighting both on and off.

The shared folder covers theme IDs 1, 9 and 21. No map migration, floor replacement, new light source or animation is needed. The hatch that used to get sliced by quarter selection has been removed from fill B. A whole hatch remains in the props atlas. The original alpha masks and pipe and cable connectors are unchanged.

## Optional renderer correction

The [join report](joins.txt) compares raw RGB pixels across matching cuts. All 815,360 tested pairs on the three shipped maps match, as do the automatic neighbourhood tests. Artificially forcing pillars onto inner corners can cover the corner rim. The separate [winter-pillar.patch](winter-pillar.patch) keeps the rim exposed by insetting the pillar on that side for Winter Coming. It is not required for the bundled maps. Its [simulated UV test](optional-patch.txt) passes all 256 neighbourhoods. Git apply --check passed against 5fe8b91. The patch has not been installed, compiled in the game or playtested.

[Validation](validation.txt) · [Map coverage](coverage.txt) · [Pack check](pack-check.txt) · [Art selection](AUTHORITATIVE.md)
