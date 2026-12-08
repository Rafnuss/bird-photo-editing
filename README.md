# bird-photo-editing

A [Claude Code](https://claude.com/claude-code) skill that selects and edits bird and wildlife
photos in Lightroom Classic through the
[lightroom MCP](https://github.com/Automaat/lightroom-mcp) (`@mskalski/lightroom-mcp`), for a
natural, high-quality look that stays within eBird / Macaulay Library rules.

It covers:

| Step | What it does | Reference |
|---|---|---|
| **Selection** | finds near-duplicates, culls each series, sets Pick flags for upload; an interactive review page to confirm keep/drop | `references/selection.md`, `scripts/selection_review.py` |
| **Style calibration** | renders Natural / Clean & bright / Rich / Moody options on a few photos and records the answers as a style profile | `references/style-calibration.md` |
| **Tone and colour** | diagnosis → fix table and starting points by situation (dark bird in shade, black bird in flight, white bird, waterbirds in soft light, head and eye of black birds) | `references/recipes.md` |
| **Detail** | AI Denoise scaled to ISO and brightening, sharpening with edge masking, Texture vs Clarity | `references/detail.md` |
| **Workflow** | snapshots before every batch write, review collections, fair before/after pages (same-size Lightroom exports), scripted bulk calls, crop check for cut birds, export per eBird checklist with corrected capture times | `references/workflow.md`, `references/lightroom-mcp.md`, `scripts/crop_cut_sheets.py` |
| **Ethics** | what eBird / Macaulay and photo contests allow (no adding or removing content that changes the record) | `references/ethics.md` |

Edits are non-destructive (develop settings, snapshots, virtual copies); the skill never
resets, deletes or runs whole-catalog writes without the user's approval.

`references/style-calibration.md` holds the author's own style profile (Mexico 2023 picks) as a
worked example; recalibrate for your own taste.

## Install

```bash
git clone https://github.com/rafnuss/bird-photo-editing.git ~/Documents/GitHub/bird-photo-editing
ln -sfn ~/Documents/GitHub/bird-photo-editing ~/.claude/skills/bird-photo-editing
```

Requirements: Lightroom Classic (masks need 15.6+, tested on 16.0.1) with the lightroom MCP
plugin installed and the MCP server configured in Claude Code; Python 3 for the review script
(standard library only).

Then ask Claude, for example: *"Pick the best photo of each bird in the Mexico folder for eBird
and make them nicer"*.

## License

MIT
