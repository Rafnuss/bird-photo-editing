# Lightroom MCP: what it can and cannot do for bird editing

Server: `@mskalski/lightroom-mcp` 0.27.0 (source github.com/Automaat/lightroom-mcp), toolsets `all`.
Tested here on Lightroom Classic 15.5.1, process version 15.4, Nikon NEF.

## Step → tool map
| Step | Tool / keys | Notes |
|---|---|---|
| Safety point before editing a photo | `create_develop_snapshot` (name e.g. `before-claude-v2`) | Restore with `apply_develop_snapshot`. Cheaper and more exact than a CSV backup. |
| Test without touching the original | `create_virtual_copies` (copy_name) | Copy inherits the Pick flag: unflag it (`set_rating_and_flag flag:none`) so it is not uploaded twice. Removing a copy needs `remove_photos_from_catalog` → ask first. |
| Crop / rotate / straighten | `set_develop_settings` CropLeft/Top/Right/Bottom (0–1), **CropAngle** (degrees, + = clockwise), PerspectiveUpright | Horizon: water lines, distant shore. |
| Lens corrections | LensProfileEnable (1) | Chromatic aberration / defringe: only local `local_Defringe` on a mask. |
| Profile, Calibration, Color Grading, global Point Color | **not in the allowlist** | Workaround: the user makes a Lightroom preset with those settings in the UI; apply it with `apply_develop_preset` by name. |
| White balance | WhiteBalance ("As Shot"/"Custom"), Temperature, Tint | Set Custom + absolute K. Never bulk `apply_auto_adjustments` white_balance. **As Shot raws often store Temperature = −999999 (a placeholder): never compute a relative change from it.** That bug pinned 14 photos at 1500 K / Tint −150 (neon green). Setting WhiteBalance "As Shot" (or an As Shot preset) via the SDK does **not** reset bad Temperature/Tint. Recover the real as-shot values from a frame with identical camera `WB_RBLevels` (exiftool) and set them explicitly. After any WB write, render a preview and scan the catalog for `Temperature = 1500` / `Tint = -150`. |
| Flags (selection) | `set_rating_and_flag` flag pick / none (up to 1000 ids) | Pick = upload. Use none, never reject, to drop a duplicate. See selection.md. |
| Global tone | Exposure2012, Contrast2012, Highlights2012, Shadows2012, Whites2012, Blacks2012; ParametricShadows/Darks/Lights/Highlights (+split points); ToneCurvePV2012 (+R/G/B) point curves | Values are absolute, one photo per call. |
| Presence | Texture, Clarity2012, Dehaze, Vibrance, Saturation | |
| Colour mixer | Hue/Saturation/LuminanceAdjustment{Red,Orange,Yellow,Green,Aqua,Blue,Purple,Magenta} | Main tool for removing a cast that WB cannot fix. |
| AI Denoise | `apply_denoise` (amount 1–100, max 100 photos, LrC 15+) | **The user wants it on every photo** (see detail.md). It can't be turned off through the MCP: only via Sync in Lightroom. Applied in place on the raw (no DNG); the amount can be changed later. Adds ~5 MB per photo to `.lrcat-data`, which can't be purged. Runs in the background; verify with a render. |
| Manual NR | LuminanceSmoothing, LuminanceNoiseReductionDetail/Contrast, ColorNoiseReduction(+Detail/Smoothness) | |
| Sharpening | Sharpness, SharpenRadius, SharpenDetail, **SharpenEdgeMasking** | |
| Vignette, grain | PostCropVignetteAmount/Midpoint/Roundness/Feather/Style, Grain* | |
| AI masks: bird, background, sky | `create_mask` type subject / background / sky, with `adjustments` (exposure, contrast, highlights, shadows, whites, blacks, texture, clarity, dehaze, saturation, sharpness, noise, temperature, tint) | Works on 15.5.1. Background mask shows up as aiSelection/object. "No sky detected" leaves a modal alert in Lightroom: the user must click OK. |
| Refine a mask | `combine_mask` add/subtract/intersect subject/sky/background; `invert_mask`; `set_mask_adjustments` (local_* incl. Defringe, Moire, LuminanceNoise); `set_mask_curves` (local tone curve); `edit_mask_point_colors` (local Point Color, e.g. remove a green cast only on the bird) | Mask ids can change after writes: re-read with `list_masks`. |
| Eye / gradient / brush / colour-range masks | `create_gradient_mask`, `create_brush_mask`, `create_range_mask` | **Need LrC 15.6** + PV 15.4 ("guarded"). On 15.5.1 they fail unchanged. The MCP is tested on 15.6, so don't assume a newer version works. |
| Remove / heal / Generative Remove (erase) | only `list_spots`, `update_spot` (opacity), `delete_spot` | **Cannot create spots.** Erasing must be done by the user. Mark candidates with a colour label and a note. |
| Lens Blur | `set_lens_blur` | Fakes depth of field. Don't use for documentation photos. |
| Series consistency | `copy_develop_settings` with an explicit `settings` whitelist. **On LrC 15.5.1 it refuses to copy masks** ("not tested for writing mask geometry"; nothing changed): copy the global style keys, then `create_mask` subject/background per photo with `adjustments` (≈12 s per mask, measured 2026-12-07). On 15.6 masks copy and are recomputed per target; `match_photo_style` (global tone/colour/detail from a reference; makes a snapshot first; excludes crop, WB, masks) | Always pass a whitelist: without it the crop and everything else are copied too. |
| Check the result | `export_photos` (true render) or `get_photo_preview` (fast, region= zoom) | Previews can be stale right after a change: if it looks unchanged, export. |
| Objective checks | `get_photo_stats`: 64-bin histogram, mean luminance, shadow_fraction (≤1) and highlight_fraction (≥254), sharpness | Measured on the JPEG preview, not raw clipping. |
| Notes per photo | `set_ai_metadata` (private score + reason) | Store the photo description / what was done. |

## Quirks
- Develop calls run one at a time. A second call is rejected until the first one finishes.
- `apply_develop_preset` times out above ~230 ids: use chunks of ~115.
- `apply_auto_adjustments` sometimes reports a false "unchanged". Re-run it.
- `get_photo_previews` (plural) is slow after develop changes. For many photos, use `export_photos` at 480–1000 px into a new empty folder and build a contact sheet.
- `export_photos` takes ~4 s per photo and times out at 300 s but keeps running.
- One photo can keep failing to export ("canceled", then 300 s timeouts) while every other call on it works; seen on a virtual copy with AI masks, Lightroom idle. Workaround: `get_photo_preview` at size 1400–2048 returns the current render and saves it under the session's `tool-results/` folder (`mcp-lightroom-blob-*.jpg`); copy that file. A `set_mask_adjustments` call that times out may still have been applied: re-run it and check `unchanged`.
- Synced AI masks in LrC 15 can show a yellow "Update AI" badge instead of recomputing. `copy_develop_settings` reports `ai_updated` / `ai_update_failed`: check them. In the UI the fix is Photo › Develop Settings › Update AI Settings.
- To see what a mask covers: temporarily set its `local_Exposure` to +3, render, then set it back.
- Catalog audit: copy `.lrcat` + `-wal` + `-shm` and read `Adobe_imageDevelopSettings.text` with sqlite. Match keys at line start: `^Key = value`.

## Possible upstream feature requests (Automaat/lightroom-mcp)
- Create Remove/Heal spots and Generative Remove.
- Profile, Calibration, Color Grading and global Point Color in the `set_develop_settings` allowlist.
- Return exported file names.
Posting an issue is public: ask the user first.

## Lightroom Classic 16.0.1 (tested 2026-12-07, MCP 0.27.0)
- Works: `set_develop_settings`, `list_masks`, `set_mask_adjustments`, `create_mask` subject/background/sky, export.
- Refused like on 15.5.1: `copy_develop_settings` with masks ("16.0 is not a version this tool has been tested on for writing mask geometry (tested: 15.6)"). Gradient/brush/range/copy-mask stay unavailable until the MCP supports 16. Carry masks over by `create_mask` per photo.
- First calls after the update are slower (AI models and caches reloading): ~20 s per mask, export ~20 s per photo.
- Exports can hang while Lightroom is idle (CPU ~1%). This is a modal dialog in Lightroom (e.g. AI Updates for masks made in an older version, or an export warning). Ask the user to look at the Lightroom window and dismiss it before retrying, and don't queue more exports.
- `create_mask subject` on a small or non-bird subject (e.g. a butterfly on a branch) can fail with "No subject detected" and leave a modal alert that blocks every Develop call until the user clicks OK. Skip the subject mask for tiny or camouflaged subjects and non-birds, or do them last in a batch.
- Batch 2 (2026-12-07): Select Subject failed on 6 of 20 small birds in foliage or backlit against the sky, even clear ones. A retry right after a failure also fails while the alert is open. Do the masks in one pass, list the failures, ask the user once to clear the alerts, and accept global-only edits for those photos.
