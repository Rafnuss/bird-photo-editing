# Style calibration (do this once per user / project, then reuse)

Taste is subjective, so calibrate it before editing in bulk. Don't guess.

## 1. Pick 3–4 calibration photos
Cover the situations of the shoot: for example a dark bird on a bright background, a white or light bird, a bird in flight against the sky, and a small bird in foliage or a bird in shade. Prefer photos the user likes.

## 2. Render 3–4 style options of each
Make the options on virtual copies or with snapshots. Render them through Lightroom (`export_photos`) and show them side by side on one HTML page, each with its settings.

| Option | Intent | Typical global settings | Typical masks |
|---|---|---|---|
| **Natural / documentary** | Looks like it did. Neutral colour, soft contrast. | Contrast 0…+5, Vibrance +5, Texture +5…+10 | Bird +0.2 EV; background untouched |
| **Clean & bright** | Airy, light background, open shadows | Exposure +, Contrast −5…0, Blacks toward 0, Vibrance +10 | Bird +0.3 EV, shadows +20; background −10 saturation |
| **Rich / punchy** | Deep colour, strong separation | Contrast +10…+15, Blacks −15…−25, Vibrance +15, Clarity +5…+10 | Bird texture +15; background −0.3…−0.5 EV, −20 saturation |
| **Moody / low-key** | Dark background, spotlight on the bird | Exposure −, Highlights −, vignette −15…−25 | Bird +0.3…+0.5 EV; background −0.6…−1.0 EV, −30 saturation, −20 clarity |

## 3. Ask targeted questions, then record the answers
Ask "which one, and what is still missing", per photo. Record the answers as a **style profile** with targets, not just slider values:
- Overall contrast: soft / medium / strong
- Shadows on dark plumage: fully open / open with some depth / deep
- Background: natural / calmer and darker / strongly subdued
- Colour: neutral / slightly warm / rich
- Saturation and vibrance: restrained / moderate / vivid
- Feather detail (texture): subtle / visible / crisp
- Vignette: none / light / visible
- Distraction removal: never / small spots only / any distraction (and check the ethics rules for the use)

Then refine on the next 1–2 photos, and stop calibrating when the user's feedback becomes "fine".

## 4. Keep it up to date
Store the profile in memory or in this file. After each batch, add what the user corrected. When a correction repeats, it becomes part of the profile.

## Style profile: user, Mexico Nov 2023 eBird picks (2026-12-07)
- Overall contrast: **soft to medium**. Disliked Auto Tone + Contrast 15 / Texture 15 / Dehaze ("too much contrast").
- Dark plumage: **fully open, smooth**. The Green Heron wanted the softest option (C), then further brightening of the bird.
- Light birds: **keep contrast**. For the Boat-billed Heron, B or A was preferred over soft.
- Sky: **rich blue**, not pale. The vulture got B for the sky plus a strong lift on the bird.
- White balance: **As Shot unless a real cast**. Lightroom Auto WB was rejected as yellowish.
- Background: calmer and darker than the bird (approved on the Green Heron tuning).
- Crops: vary within a series and keep context; non-standard formats only where they earn it (open question).
- **Style calibration 2026-12-07** (4 photos × Natural / Clean & bright / Rich / Moody, with subject and background AI masks):
  - **Default: Clean & bright.** Rich where the scene has colour to tell (small colourful birds, dark bird on green: Green Heron, Yellowthroat). **Never Moody** as a default ("too much, for sure, in most cases").
  - **Variation per photo is wanted.** Each picture should tell its own story, so don't force one look on everything. Keep a series consistent.
  - **Saturation: moderate plus.** More than Natural on colourful birds. The Yellowthroat and the Green Heron wanted a bit more saturation than Clean & bright gives.
  - **White birds: brighter.** The white-morph Great Blue Heron looked "consistently quite dark" in all four styles. Expose white birds so the white is bright, with structure but no clipping. Don't let the background mask pull them down.
  - Vignette: light at most (−10), and only where it helps.
- **Batch 1 feedback (Spot-breasted Wren, green shade, high ISO):** the new soft version was a bit flat. The user preferred the earlier, more vibrant colour and contrast, **but without oversaturated "fake" blue** (blue/cyan casts in shade and in grey-white plumage). For birds in green shade use Contrast +8, Vibrance +18, and HSL Blue −25 / Aqua −15 saturation, so the colour is lively without blue casts.
- **Working defaults after batches 1–2 (apply from the start of each batch):**
  - Remove the old look: Contrast 15, Texture 15, Dehaze 3 and blacks below −25. Keep each photo's crop and exposure as the starting point.
  - Global: Contrast 4–8, Vibrance 15–20 (≤10 for birds in bright sun), Texture 6–8 (0–4 above ISO 6400), Clarity 0–3, HSL Blue −20…−25 and Aqua −10…−15 saturation on every photo (the user dislikes fake blue).
  - The bird must be clearly visible. Backlit or shaded birds: exposure up +0.25…+0.5 with Highlights −100, Shadows 85–100 and tone curve Shadows +25…+30 / Darks +15, whether or not a subject mask exists.
  - Masks (since batch 3): keep them mild. Subject mask +0.1…+0.2 EV only for mid or light birds in shade; about 0 in even light; darken it for black birds. Background mask at most −0.1 EV unless the background is brighter than the bird. Check: the bird must not look lighter than it would in that light.
  - Raptors and vultures against a pale or hazy sky: the recipe in recipes.md (exposure down, Dehaze, cut the blue, neutralise yellow on pale primaries).
  - Colour should be lively but believable: lift dull mid-tone birds (Contrast 12, Vibrance 22, Blacks −25); never push saturation on a sunlit yellow bird.
- Not yet calibrated: distraction removal, sharpening strength.
- ID care: check the species before naming a bird in notes or pages. I called the white-morph Great Blue Heron an egret.

### Batch 3 feedback (2026-12-07): masks must not change what the bird looks like
- **Black birds stay black** (frigatebirds, Glossy Ibis, vultures in flight). Never lift shadows or exposure on the bird mask; that turns black to grey and glossy-dark to brown. Subject mask instead: exposure −0.15 (frigatebird) to −0.35 (ibis), shadows −10…−20, blacks −30, contrast +15, saturation −10…−15.
- **Waterbirds in soft, even light** (stilts, yellowlegs, teal, jacanas): the old +0.25 EV bird / −0.25 EV background looked "super fake", a lit cut-out. Use at most bird +0.05 EV, shadows +8, no extra saturation; background −0.05 EV, saturation −5. In even light, prefer no exposure split at all.
- **Snowy Egret on a bright dock:** the user preferred their own original (Contrast 15, Texture 15), just whiter: exposure +0.1…+0.15, Whites +7, blue saturation −20. For white birds in flat light, start from the user's own edit rather than my default.
- **Bananaquit and other small yellow birds:** "lacks colour" at Vibrance 15. Use Vibrance 30, Saturation +6, Yellow saturation +15, Orange +8, and Green saturation −12 / luminance −10.
- Rule of thumb: the bird mask may correct the bird's exposure, but must not change its tone class (black, dark, mid, white). If the bird looks lighter than its neighbours in the same light, the mask is too strong.

### Batch 4 feedback (2026-12-08): the user's own fixes on 8 picks
Read from the catalog history (their edits vs ours). These override the earlier defaults where they differ.
- **Shadows much higher, the bird must be readable.** Every tone fix raised Shadows to **+70…+77** and Exposure by +0.3…+1.1 (Green Heron 1990: Shadows 39→70, Exp −0.07→+0.85; ibis 2299: 0→73, +0.09→+1.2; Neotropic Cormorant 2183: 0→77, +0.47→+0.8). "Could not see the belly", "too dark, we could certainly see more detail". Dark and black birds keep their colour through low Blacks (−15…−25), not through low Shadows: the BirdMX-K preset (Shadows 0) was wrong.
- **Same bird, same look.** Frames of one bird in one light must match: the two Common Pauraque frames (2223/2226) were 1.3 EV apart (Exp 0.8 vs 2.12) and the two Green Heron frames (2060/2062) differed by 0.75 EV, Highlights −76 vs −100, Shadows 55 vs 80. Different camera settings within a burst must be evened out, not carried into the edit.
- **Crops: less tight, standard formats.** Both pauraque crops were "slightly too crop"; the user widened them (≈0.6×0.5 → 0.76×0.57 of the frame) and widened 1990 too. 2219 (flock in flight): crop so no bird of the flock is cut. 2062 was a square with the bird low and its perch cut at the bottom and empty space above: "not really respecting any rule". 27% of the picks were square or panorama: too many.
  - **Low to mid quality photos: standard 3:2 (or 2:3), nothing that attracts attention.** Square, panorama and other creative formats only for the few nicer, important photos of the trip.
  - Never cut feet, perch contact, tail, or any bird of a group; space in front of the bird; the bird on a third, not stuck to an edge.
- **Less yellow:** 1990 went As Shot → Custom 4768 K and Vibrance 24 → 11. On green/yellow backgrounds keep Vibrance ≈10–15 and check the WB is not warm.
- **Sharpening needs Edge Masking:** the user set SharpenEdgeMasking 0 → 43 on the cormorant so the bird's detail is sharpened but not the background noise. 885 of 888 picks had 0.
- **Denoise at ISO 12800:** the user raised the amount 50 → 67 (pauraque) and 50 → 56 (cormorant). Denoise stays on everything.

### Pass 2 feedback (2026-12-08): "a lot of the dark birds are better now"
- **Lifting shadows at high ISO needs more Denoise.** Night shots at ISO 12800 pushed +2…+3 EV (potoos RN0_0503/0509, night-heron RN0_0485) needed more Denoise: raised 50 → 75 and Texture → 0. Rule: the more a high-ISO photo is brightened, the higher the Denoise (≈ 65 for ISO 12800 with a normal lift, ≈ 75 for night pushes), and no Texture.
- **Head and eye of a black bird must read.** Black Catbird RN0_8321 still had the head and eye lost in black after global Shadows 75. Fix: a subject mask with exposure +0.5, shadows +60, blacks +25, texture +10, so the head, eye and wing feathers show while the bird stays black. Check the eye at 100% on every black bird.
- A Green Heron in good light (RN0_1958, ISO 450) was slightly better before the pass: don't push shadows on a bird that already reads.

### Pass 3 (2026-12-08): "continue to apply what we've learnt to all"
- Denoise scaled to brightening on 166 high-ISO picks (75 on 58 strong night/shade pushes with Texture 0, 65 on 108): table in detail.md.
- Subject masks on 9 dark birds whose head or eye was lost; 9 other black candidates and the birds in flight were judged fine and left alone. Values per case in recipes.md ("head and eye must read").
- Keep showing a before/after page (same-size exports plus 100% head crops) for anything uncertain.
- **User's review of pass 3:** "generally the after is better, although at the limit of the noise". Catbird slightly better after; Black-cowled Oriole RN0_9275 equally good, "none being perfect"; RN0_9279 looked "a little bit fake", with the leaf shade on the head the likely cause, so its mask was neutralised; night-heron in flight RN0_0476: the mask made "fake contour around the bird", neutralised; Common Black Hawk nicer after; the Denoise samples and the 4 unmasked birds were all good.


### Final-export fixes (2026-12-08/09): Exposure must follow the camera's exposure compensation
The user flagged single photos after the export. All of them come from one cause: the tone preset ignored the exposure compensation (EC) used in the camera.

**RN0_7195, pewee on a bare branch against pale sky**
- The user rejected the final export: the sky was blown to pure white and the bird looked faded. Cause: shot at +3 EV, then WB 7500 K, Whites +20 and Shadows +80 on top.
- Fix: WB back to about 5300 K, Exposure −0.5, Highlights −80, Whites −30, Shadows +45, Blacks −15, Contrast +10, Dehaze +8.
- Rule: on a pale sky background the sky should stay light blue with some tone. If the frame is already bright (positive exposure compensation), don't apply the usual Shadows +70…+80 and a warm WB on top; lower Whites and Exposure first.

**RN0_7282, Collared Aracari in deep shade**
- RN0_7282 (Collared Aracari in deep shade, shot at −1 EV): the user said "too dark". Exposure +0.1 was far too little. Fix: Exposure +1.45, Shadows +90, Highlights −90, subject mask only Shadows +25 / Blacks +5 (a stronger mask made the bird look brighter than its shade: the user rejected it), and calm the green foreground blobs (green saturation −15, luminance −10). Rule: compensate for negative exposure compensation in shade; the camera's EC is a hint for how far the Exposure slider should go, in either direction.

**Bat Falcon series**
- Bat Falcon series RN0_0205/0207/0209 (on a pole under grey overcast, shot at +2.7 EV): "too light". Fix on all three: Exposure −0.7, Highlights −70, Whites −25, Shadows +35, Blacks −20, Contrast +18, Dehaze +10. Same rule as RN0_7195: when the camera EC is strongly positive against the sky, take Exposure down and keep the sky grey or blue with tone; never stack Shadows +90 and positive Whites on top.
