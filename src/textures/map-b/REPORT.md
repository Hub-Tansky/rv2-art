# Round B sprite sheets

Generated B01–B09 with built-in ImageGen using the [Round B prompts](../PROMPTS-MAPB.md) and the approved references in [handoff order](../HANDOFF-MAPB.md). Each first pass used its source prompt. Second passes reinforced the margins, transparency, or palette where the first pass drifted.

The PNGs are the original generator outputs, measuring 1254–1263 pixels wide and 1245–1254 pixels high. All four prop requests produced RGBA and all five glow and particle requests produced opaque RGB. The visual review confirmed sixteen sprites per prop or glow sheet and four in the particle sheet, in the intended order. Take the recommended versions into export for slicing, seam and alpha cleanup, and colour correction.

| Request | Files | Use for export | Review |
| --- | --- | --- | --- |
| B01 Wasteland props | [v1](B01-wasteland-wall-props-v1.png), [v2](B01-wasteland-wall-props-v2.png) | v2 | Passes prop colour and brightness limits. The runs reach both edges more cleanly in v2. The rebar enters the side gutter, and the cutouts have low-alpha fringe. |
| B02 Wasteland glows | [v1](B02-wasteland-glows-v1.png), [v2](B02-wasteland-glows-v2.png) | v2 | Passes colour limits at 0.05% of lit pixels over the general chroma cap (0.5% allowed). The wall spill extends three pixels below the nominal first-row cut. |
| B03 Foundry props | [v1](B03-foundry-wall-props-v1.png), [v2](B03-foundry-wall-props-v2.png) | v2 | V2 removes the broad translucent backing and passes colour and brightness limits. Check the left edge of the pipe run and the right gutter of the riveted junction box when slicing. |
| B04 Foundry glows | [v1](B04-foundry-glows-v1.png), [v2](B04-foundry-glows-v2.png) | v2 | V2 retains the two distinct lava patterns and reduces high-chroma amber from 53.83% to 41.04% of lit pixels. The cap is 30%. Correct the amber in export and align the spill with its cell edge. |
| B05 Winter Coming props | [v1](B05-winter-coming-wall-props-v1.png), [v2](B05-winter-coming-wall-props-v2.png) | v2 | V2 restores edge-reaching runs and passes colour and brightness limits. Low-alpha fringe remains around the frost and snow, and the pipe end reaches into the gutter below it. |
| B06 Winter Coming glows | [v1](B06-winter-coming-glows-v1.png), [v2](B06-winter-coming-glows-v2.png) | v2 | Both pass colour limits. V1 has less wall-spill carryover into the cell below. |
| B07 Scrap Deck props | [v1](B07-scrap-deck-wall-props-v1.png), [v2](B07-scrap-deck-wall-props-v2.png) | v1 | Both pass colour and brightness limits. V1 has a cleaner matte and a clearer gutter below the pipe end. The tyre and drum have tight shadow margins. |
| B08 Scrap Deck glows | [v1](B08-scrap-deck-glows-v1.png), [v2](B08-scrap-deck-glows-v2.png) | v2 | V2 reduces pixels over the general chroma cap from 6.61% to 3.55% of lit pixels. The cap is 0.5%. The sodium glows still need desaturation at export. |
| B09 Shared particles | [v1](B09-particles-v1.png) | v1 | The four effects are distinct and in order. The smoke has a faint tail in its margin. A few ember pixels fall outside the specified hue and the opaque background has a low RGB noise floor. |

## Open questions

Check pipe and cable repeat seams after the exact cuts. Clean the low RGB noise floor on the additive sheets, and verify prop alpha gutters on the actual wall textures. The in-game readability check follows export.
