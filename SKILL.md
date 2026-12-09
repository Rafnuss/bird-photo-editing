---
name: bird-photo-editing
description: Select and edit bird and wildlife photos in Lightroom Classic through the lightroom MCP, to a natural high-quality look that stays within eBird/Macaulay rules. Use when asked to choose which photos to keep or upload, find or remove near-duplicates, cull a series, or set Pick flags for eBird; and when asked to edit, tone, colour-correct, mask, denoise, sharpen, crop/straighten or "make nicer" bird photos, calibrate an editing style, or review edits on a batch of bird pictures.
---

# Bird photo selection and editing (Lightroom Classic + lightroom MCP)

## 1. Selection first (references/selection.md)
Only picks are edited and uploaded, so choose before editing.
- **Flags**: Pick = upload to eBird. Unflagged = not chosen (not a reject). Never set Reject or delete: that is the user's pass.
- **Keep**: every species on every checklist with at least one photo (poor is fine for scarce species). Add more only when a frame adds something: another view, sex or age, behaviour, an ID feature, habitat. Usually 1–3 per species per checklist; eBird allows at most 10, and only if sufficiently different.
- **Near-duplicates** (same pose and framing): keep one. Choose by sharp eye, then head angle, then nothing over the bird, then whole bird, then light, then composition.
- **Series** = one species within one checklist (time-sorted bursts, corrected camera clock, species tagged by eye).
- **Review with the user** on the interactive page (`scripts/selection_review.py serve <workdir>`), with a full-resolution, side-by-side viewer. They toggle keep/drop and submit. Then apply `set_rating_and_flag`: pick for the keepers, none for the dropped ones. Back up the flags first and report what changed.

## 2. Editing: the look to aim for
In order of importance:
1. **The eye** is sharp and readable, with a natural catchlight if there is one. Never lost in black.
2. **The bird is the brightest, sharpest, most saturated thing** in the frame. The background supports it and never competes.
3. **Plumage has detail in every tone**: dark feathers show edges and scalloping, white feathers show structure, nothing clipped.
4. **True colour.** Neutral greys read grey, the light stays as it was (golden hour stays warm), ID colours (bill, legs, eye, plumage) are untouched, no neon greens.
5. **Depth without hardness.** Some near-black and near-white, smooth transitions, no HDR look.
6. **Clean.** No halos or cut-out edges, no gritty background, no waxy feathers.
7. **Honest.** Within the eBird rules (references/ethics.md): nothing added or removed except dust.

Final test (from the guides): pull every adjustment back by 10–20% and see if it looks better. If it does, keep the pulled-back version.

## Before editing
- **Purpose**: eBird upload (documentation) or a "nice" version? Nice versions go on a virtual copy that is never uploaded (references/ethics.md).
- **Safety**: `create_develop_snapshot` on each photo before the first change. Ask before deleting or resetting anything.
- **Style**: if there is no style profile for this user or project yet, run the calibration first (references/style-calibration.md). Use the stored profile otherwise.
- **Group into series** (same bird, ≤ 90 s gaps, same light) and **describe each photo**: bird, light, background, main challenge, purpose (references/workflow.md §A).

## Editing order (one representative per series, then carry over)
1. **Crop & rotate**: CropAngle for horizons; space in front of the bird; vary the crops within a series; don't over-crop (eBird wants "plenty of canvas"; the user widens tight crops). **Standard 3:2 / 2:3 for ordinary photos**; square or panorama only for the few best. Never cut feet, perch, tail or a bird of a flock.
2. **Lens & base**: LensProfileEnable. Profile, Calibration and Color Grading only via a user-made preset (not in the MCP allowlist).
3. **AI Denoise on every photo** (the user's default; they often run it themselves), amount scaled to ISO and how much the photo is brightened (table in references/detail.md). Add no extra Luminance NR on the bird; check the head at 100%. Black birds: the head and eye must read (subject-mask table in references/recipes.md).
4. **White balance**: As Shot is usually right. Change it per photo only for a real cast, never bulk Auto.
5. **Global tone**: expose for the bird; protect white plumage; open dark plumage: this user wants **Shadows +70…+80** and enough Exposure that belly and dark feathers read (black birds stay black through low Blacks, not low Shadows); contrast according to the style profile. **Read the camera's exposure compensation first** (exiftool ExposureCompensation): at +2 EV or more against sky, take Exposure down (−0.5…−0.7), Whites −25…−30 and Shadows only +35…+45 so the sky keeps tone; at −1 EV in shade, Exposure goes up about +1.5. Never stack Shadows +80…+90 and positive Whites on an already bright frame.
6. **Colour clean-up**: HSL on the background hues; casts WB can't fix (references/recipes.md).
7. **Masks**: Subject (bird), Background, optionally Sky. Moderate, dodge-and-burn level. Check the edges and what the mask covers.
8. **Presence & detail**: Texture is the main feather tool; little Clarity; sharpening 40 with **Edge Masking 40–45** (references/detail.md).
9. **Finishing (optional)**: light vignette; eye mask (LrC 15.6+); distraction removal only on non-eBird copies, and done by the user (the MCP can't create spots).
10. **Check**: Fit view plus head at 100%; `get_photo_stats` for clipping; compare with the series; the 10–20% pull-back test.

**Loop inside steps 4–9.** Name the single biggest problem in words. Change 2–5 controls. Render through Lightroom. Compare. Stop when a round no longer clearly improves the photo: about 2–3 rounds per photo, at most ~8 renders for a representative. Don't mix problems in one round.

Then **carry over to the series** (the same bird must look the same in every frame, even if the camera exposure changed): `copy_develop_settings` with an explicit whitelist (tone, HSL, detail, masks; no crop; WB only if the light is the same), fine-tune each photo's exposure, WB and mask strength, then check the series on one contact sheet for consistency.

**Large shoots** (hundreds of photos): follow references/workflow.md §E. Confirm series by eye, use tiers (representative / carry-over / singleton / favourite), one contact sheet per batch and a progress log. Budget about 30 s of Lightroom time per photo with masks.

## Showing work to the user
- Batches of ~24 in capture order. Show before/after as Lightroom exports on one HTML page, with one line per photo: problem → what changed.
- Previews are recompressed JPEGs: say so, and let the user judge sharpness in Lightroom.
- Record the user's corrections. A correction that repeats goes into the style profile.
- Keep a list of manual jobs for the user: erase dust, eye masks before 15.6, difficult masks.

## References
- references/selection.md: flag strategy, what to keep, near-duplicates, building series, the interactive review page and how to apply it.
- scripts/selection_review.py: the review page plus a localhost server that saves `decisions.json` on submit (standard library only).
- scripts/crop_cut_sheets.py: contact sheets with each crop drawn on the frame, to find cut birds before export (Pillow).
- references/workflow.md: full process (prepare, calibrate, series, review), step table with goals and done criteria.
- references/recipes.md: diagnosis → fix table (global and masked) and starting points per situation.
- references/detail.md: Denoise, sharpening, Texture vs Clarity, noise checks.
- references/style-calibration.md: how to calibrate taste, and the current user's style profile.
- references/ethics.md: eBird/Macaulay and Audubon rules.
- references/lightroom-mcp.md: step → tool map, keys, quirks, version limits, gaps.

## Sources
Bird-editing guides: birdphotography.com (essential editing; sharpening guide), Journal of Wildlife Photography (Kloskowski, masking), Fstoppers (Vander Heiden, Möhrle, Talia, Evans), Australian Photography (Toon, parts 2–3), Audubon (dos and don'ts; white birds; contest rules), Adobe (Denoise demystified; Texture; Point Color; Remove tool), Lightroom Queen (2025-06 release), vernonchalmers.photography checklist, itechguides, naturewalkswithcarol, blog.shawnthomas.art; eBird Help Center (AI modification and editing policy; photo guidelines). Plus the closed-loop ideas in the lightroom-mcp package's own skill, and tests on the Mexico 2023 picks (2026-12-07).
