# Noise, sharpening, texture

## AI Denoise (`apply_denoise`): ON for every photo
**The user's rule (2026-12-08):** this user wants AI Denoise on all their bird photos. They usually run it themselves in Lightroom; never tell them to turn it off and never remove it. (A "no Denoise" rule written earlier that day was a mistake: plumage looked smoothed on a before/after page only because the two sides were different render sizes and qualities. See "Fair comparisons" below.)
- What they care about is sharp feather pattern. So with Denoise on, add **no** extra Luminance NR on the bird (Lightroom resets it to 0 when Denoise is enabled anyway). Local `noise` only on a background mask.
- Check at 100% on the head that barbs and scalloping are still there; if a photo looks waxy, tell the user and let them lower its amount.
- The MCP can enable Denoise or change its amount (1–100) but can't turn it off (only Sync in Lightroom can). A catalog audit shows a `Name = "Enhance"` block in `Adobe_imageDevelopSettings.text` when Denoise is on. On the Mexico 2026 shoot all 888 picks have it.

- Amount: the user's default is about 50; at ISO 12800 they raised it to 56–67. The more a high-ISO photo is brightened, the higher the amount. Table used in pass 3 (2026-12-08), the user approved the direction:

| ISO | Brightening | Denoise | Texture |
|---|---|---|---|
| ≥ 10000 | strong: Exposure ≥ +1.5 or Shadows ≥ 90 (night, deep shade) | **75** | **0** |
| ≥ 10000 | normal | **65** | ≤ 4 |
| 6400–10000 | strong lift | **65** | ≤ 4 |
| < 6400, or 6400–10000 without a strong lift | — | keep ~50 | as usual |

  Never lower an amount the user set. A mask that lifts a dark head (+0.3…+0.5 EV) counts as brightening: use the higher row.
- `apply_denoise` takes ≤ 100 ids, stops near 240 s and returns `remaining_ids` **as strings**: compare ids as strings when re-queuing, or the remainder is silently dropped (happened in pass 3). Re-sending ids is safe: already-set ones come back `unchanged`.
- Sharpening: Sharpness 40 with **SharpenEdgeMasking 40–45** (the user's fix on the cormorant), so background noise is not sharpened.

## Fair comparisons
A before/after must use the same kind of render on both sides: both `export_photos` at the same pixel size (or both `get_photo_preview` at the same size), same JPEG quality. A small cached preview next to an export looks smoothed and soft, and the user will blame a setting for it.
Background, kept for reference:
- In LrC ≥ 14.4, Denoise is applied in place on the raw (no DNG). The amount can be changed later. Raw Details is included.
- **Cost:** the pixel data goes into `<catalog>.lrcat-data`, ~5 MB per photo for Denoise and more with Raw Details/Super Resolution. It can't be purged. For 700 photos, expect several GB: tell the user before running it on a whole shoot.
- **Order:** run it before Remove/heal and before masks, and wait until Lightroom's background Denoise compute is finished. An AI mask (subject/sky/background) made before Denoise, or before its amount changes, becomes outdated: the next export opens a modal **"AI Updates Recommended"** dialog that blocks every MCP call until someone clicks it (pass 3, 2026-12-08). If masks were already made, ask the user to click Export with "Update affected photos" ticked (that recomputes the mask on the denoised image), or to update the masks in Develop before exporting. AI masks work better on a clean image, and Remove has to be regenerated after Denoise. Denoise can shift the shadow tones, so re-check Shadows, Clarity and Dehaze afterwards.
- **Amount:** use the table above, then look at the head at 100%.

- If a head looks waxy at 100%, lower that photo's amount by 10 and tell the user; never turn Denoise off.
- Manual Luminance NR also smooths feathers: keep it at 0–10 on the bird; Color NR 25 is harmless.

## Sharpening (capture sharpening, global)
Lightroom's raw defaults are Amount 25, Radius 1.0, Detail 25, Masking 0. Starting points for birds (birdphotography.com):

| Setting | Value |
|---|---|
| Amount | 40–60 (≤ 40 on noisy files) |
| Radius | 0.8–0.9 (0.6–0.7 for fine feathers and small birds, ~1.0 for large birds) |
| Detail | 25–50 (≥ 50 only with high Masking) |
| **Masking** | 60–90, so plain sky and smooth bokeh get no sharpening and no amplified noise |

More sharpening on the bird only: use the subject mask's `sharpness` +10…+25, not more global Amount. Masked sharpening can leave a faint halo at the edge, so check it.

## Texture vs Clarity vs Sharpening
- **Sharpening**: the finest edges (feather barbs).
- **Texture**: mid-size detail (feather structure). Subtle, and mostly affects in-focus areas. Main tool for feathers: +8…+20 on the bird (mask), 0…+10 globally.
- **Clarity**: larger local contrast; it also shifts brightness and saturation. Halo risk. ≤ +10 on the bird, rarely +15; globally 0…+5.
- Pushing all three together gives "artifacts, not detail". Pick one main tool, usually Texture.
- On the background mask, negative Texture/Clarity (−10…−30) smooths a busy background. Very negative Clarity (≤ −40) gives an unnatural glow and a cut-out edge.

## Checks
- Head at 100% (`get_photo_preview` region on the head, size 1024+): the eye is sharp, barbs are visible, no white outline, no crunch.
- Plain sky/bokeh at 100%: no grain made worse by sharpening.
- Never sharpen to "rescue" a missed focus: say the photo is soft instead.
