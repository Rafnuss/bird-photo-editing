# Workflow: from a folder of picks to finished bird photos

## Overview
```
A. Prepare     0 safety  ─ 1 group into series ─ 2 describe each photo
B. Calibrate   3 style calibration (once per project, see style-calibration.md)
C. Per series  4 edit the representative fully (steps 4.1–4.10, iterative)
               5 carry it over to the rest of the series, then fine-tune each photo
D. Review      6 contact sheet of the batch → user → fix → log what was learned
```

## A. Prepare
**0. Safety.** Before the first write to a photo, call `create_develop_snapshot` (e.g. `before-claude-v2`). Check that a catalog backup exists. Keep the user's own edits as the starting point unless they ask for a full redo.

**1. Group into series.** Sort by capture time. A series is the same bird or encounter with gaps of ≤90 s, in the same light. Within a series:
- The tone and colour should look consistent. The same bird must not change colour from frame to frame.
- The crops should vary (tight, medium, wide with context).

**2. Describe each photo** in one or two lines before touching a slider, and store it (`set_ai_metadata` reason, or a notes file):
- **Bird**: species, plumage tone (dark, mid, light, white, high-contrast pied), size in frame, pose, whether the eye is visible, sharpness.
- **Light**: front, side or back light; harsh sun, golden, overcast, shade, dusk or night; colour cast.
- **Background and foreground**: sky (blue, white, grey), foliage (bright or dark, busy or smooth), water, distracting objects.
- **Main challenge**: e.g. "black bird on a bright lime background", "white egret clipping in sun", "backlit flight shot", "ISO 6400 in shade".
- **Purpose**: ID record (detail and true colour first) or a nice image (more freedom).

## C. Edit one representative per series
Work in this order. Each step has a goal, and there is a look–change–look loop inside steps 4.4–4.9.

| # | Step | Goal | Main controls | Done when |
|---|---|---|---|---|
| 4.1 | **Crop & rotate** | Composition; level horizon; space in front of the bird; series variety; **standard 3:2 / 2:3 unless the photo is one of the best** | Crop*, CropAngle | Horizon level (water, shore); eye near a third; nothing cut (feet, perch, tail, reflection, any bird of a flock); not cramped |
| 4.2 | **Lens & base** | Clean technical base | LensProfileEnable; profile via a user preset if wanted | |
| 4.3 | **AI Denoise** (user default: on every photo) | Clean image, feather pattern kept | Usually already applied by the user in Lightroom; `apply_denoise` otherwise (see detail.md) | Head at 100% shows barbs and pattern |
| 4.4 | **White balance** | Neutral greys look grey; natural light kept | WhiteBalance/Temperature/Tint | White/grey feathers neutral; golden light still golden |
| 4.5 | **Global tone** | Exposure right **for the bird**; no clipping on white plumage; overall contrast per style | Exposure, Highlights, Whites, Shadows, Blacks, Contrast, parametric curve | Bird exposed; histogram not clipped on the bird (get_photo_stats) |
| 4.6 | **Colour clean-up** | Remove casts WB can't fix; calm loud background colours | HSL per hue; masked temperature/tint; local Point Color | Bird's true colours; background not neon |
| 4.7 | **Masks: bird vs rest** | The bird brightest, sharpest and most saturated; background calm | Subject mask (exposure, shadows, texture, clarity, saturation); Background mask (exposure −, saturation −, texture/clarity −); Sky mask | Bird pops without a cut-out look; no halo at edges |
| 4.8 | **Presence & detail** | Feather structure without crunch | Texture, Clarity (global, small), Sharpening + Masking, NR | Head at 100%: crisp, clean, no halos |
| 4.9 | **Finishing (optional)** | Guide the eye | Vignette; eye mask (LrC 15.6); distraction removal only on a non-eBird virtual copy, done manually by the user (eBird allows dust removal only) | |
| 4.10 | **Final check** | Fit view + 100% head; compare with the series | export_photos, get_photo_stats | The checklist in SKILL.md passes |

Why this order:
- Crop comes first, so every later judgement (histogram, vignette, what counts as background) is made on the final frame.
- WB comes before tone, because colour casts change perceived brightness.
- Masks come after the global edit, so they only correct what the global settings can't do.
- Sharpening comes last, on the final tones.

**Iteration rule:** in each loop say the single biggest problem, change 2–5 controls, and render. Stop when a round no longer clearly improves the photo: typically 2–3 rounds per photo, and at most ~8 renders for a representative. Each new problem gets its own round. Don't fix the colour while you are still fixing the exposure.

## C5. Carry over to the rest of the series
1. `copy_develop_settings` from the representative, with an explicit whitelist: tone, HSL, detail, masks. Leave out the crop, which is per photo, and the WB if the light changed. AI masks are recomputed per target.
2. Per photo, fine-tune only what differs: exposure (±0.3), WB if the light changed, and mask strength if the bird is bigger or smaller.
3. Contact sheet of the series. Look for frames that stand out (brighter, warmer, different contrast) and fix them. **Same bird in the same light must look the same** even when the camera settings changed between frames: compare the bird's brightness side by side and even out Exposure, Shadows and WB (the user caught 0.75–1.3 EV differences between frames of one bird).

## D. Review batch
- About 24 photos per batch in capture order. Show before/after (Lightroom renders) with one line per photo: what was wrong and what changed.
- After the user's feedback, update the style profile with repeated corrections only.
- Keep a list of photos that need manual work in Lightroom (erase a distraction, an eye mask before LrC 15.6, a difficult mask).

## E. Scaling to hundreds of photos
Measured on the Mexico picks (2026-12-07, LrC 15.5.1, M-series Mac): `create_mask` takes about 12 s per mask, `set_develop_settings` and `copy_develop_settings` take about 1 s, and `export_photos` at 900 px takes about 4.5 s per photo. Lightroom runs one develop call at a time, so budget **≈ 30 s of Lightroom time per photo** with 2 masks. That is about 6 h for 734 photos, plus Denoise if used. Run it in batches of ~24 and log the progress.

1. **Group by time, then confirm by eye.** A ≤90 s gap does not mean the same bird. In one test series of 5 frames, 2 were a vulture between heron frames. Export a contact sheet of the batch at 400–600 px, then split or merge series by species and light. Re-group series separated only by short gaps (≤5 min) when it is the same bird.
2. **Use tiers. Do not iterate every photo.**
   - *Representative per series* (≈ 1 in 3 photos): full loop, 2–3 renders.
   - *Rest of the series*: copy the style keys (Contrast, Vibrance, Clarity, Texture, HSL, sharpening, NR, vignette) from the representative. Set exposure, highlights, shadows and WB per photo from the contact sheet. Create the 2 masks with the representative's mask values. No individual render: they are checked on the batch sheet.
   - *Singletons*: start from the situation recipe in the style profile; one render.
   - *Favourites* (the user's 4–5 stars, or ones they name): more rounds, optional nicer virtual copy.
3. **One contact sheet per batch** (before | after, ~24 photos in 1–2 images) is the main check, for me and for the user. Re-render only the frames that stand out.
4. **Progress log.** Append one JSON line per photo to `edit-log.jsonl` in the work folder: id, series, tier, recipe, settings written, mask ids, status. It lets a crashed or new session resume. Lightroom crashed once on `create_mask` and stalled once on an export. After a timeout, re-read before re-writing: the call may have been applied.
5. **Safety at scale.** Before a batch, `create_develop_snapshot` on each photo (`before-claude-v2`) and keep the backup CSV of the settings that will change.
6. **Context budget.** Use 'cull'-size previews (≈650 tokens) for representatives, and contact sheets for everything else. Keep the session going with this file plus the log. Start a fresh session every ~10 batches if the context is long.

## F. Bulk pass with group presets (used for the last 662 Mexico picks, 2026-12-07)
When the user wants everything done cheaply, without per-photo reports:
1. Back up the develop settings text of every target from a catalog copy (sqlite, Adobe_imageDevelopSettings).
2. Build crop-aware contact sheets (48 per sheet) from the NEF embedded JPEGs, and have a subagent tag each photo:
   - D default
   - R rich/wetland
   - Y small colourful
   - S shade/backlit
   - K black bird
   - W white bird
   - N skip
3. Make one plugin preset per group with `create_develop_preset` from an unflagged test virtual copy. Capture only global keys: Contrast, Texture, Clarity, Dehaze, Vibrance, Saturation, HSL, Parametric Shadows/Darks, Blacks, plus Highlights/Shadows/Whites for S/K/W only. Never capture Exposure, WB or crop.
4. `apply_develop_preset` per group: one call each, ≤200 ids. No masks.
5. Spot-check 4 random photos per group on one sheet, and fix misfiled photos. The tagger put white terns in K, so check K and W on a sheet of their own.
Preset values (v1; K v2): see batches/rest-groups.json in the Mexico session and the BirdMX-* presets under Plugin Develop Presets/com.lightroom.mcp.

## G. Before the final export (Mexico 2026-12-08)
1. **Crop check for cut birds**, on all picks: sheets with each crop drawn as a red rectangle over the frame with ~18 % context around it, the outside darkened (`scripts/crop_cut_sheets.py`), 20 per sheet, split across subagents. Flag any bird (or bird of a group) whose bill, tail, wing tip or feet cross the line, and tight edges. 35 of 888 were cut or cramped, mostly crops made in a quick bulk pass. Fix by widening on the cut side by 15 % (then 30 %), keeping the aspect ratio and staying inside the frame; snapshot `before-cutfix` first; check before/after by eye. If the bird runs past the edge of the photo itself, the full frame is the best possible.
2. **Duplicates**: strict rule in selection.md; review page → the user submits → unflag the drops (never reject).
3. **Export per checklist**: full resolution, JPEG q90 (lower only if > 19.5 MB; eBird/Macaulay limit 20 MB), sRGB, one folder per checklist `YYYY-MM-DD HHMM <location> (<subId>)`, plus `_no checklist` and `_not birds`. If the camera clock was wrong and the catalog still has it, write the corrected local time into each file with exiftool (`DateTimeOriginal`, `CreateDate`, `OffsetTimeOriginal` = the region's UTC offset) and name files `YYYYMMDD_HHMMSS_<original>.jpg`. One `export_photos` per photo into a temp folder, then tag and move: ≈4.5 s per photo.
4. **AI masks and Denoise**: make sure no AI mask is outdated (Denoise changed after the mask), or exports stop on the "AI Updates Recommended" dialog (detail.md).

