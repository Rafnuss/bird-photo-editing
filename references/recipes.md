# Diagnosis → fix, and starting points by situation

All numbers are **starting points** for the look–change–look loop, not answers. Use the global settings first; masks fix what the global settings can't. Stay within the eBird limits (ethics.md).

## Diagnosis table
| What you see | Global fix | Masked fix (preferred when the bird and the background need opposite moves) | Watch out |
|---|---|---|---|
| Bird too dark | Exposure + with Highlights −60…−100 | **Subject**: exposure +0.2…+0.5, shadows +15…+30 | Global lift greys out the habitat; backlit birds lifted too far look "strange" (eBird) |
| Dark plumage = black mass | Shadows +40…+100, curve Shadows +15…+40 / Darks +10…+20, Blacks −5…−15 | **Subject**: shadows +20…+40, blacks +5…+15, texture +10 | Keep one true black (eye, tail); opening Shadows usually needs a slight Blacks decrease |
| White plumage clipped / "grey whites" | Highlights −50…−100, Whites −10…−30 (or + if grey), Exposure to the bird | **Subject**: highlights −30…−60, whites ±; check highlight_fraction | White must stay white, with structure |
| Background brighter or louder than the bird | HSL Green/Yellow lum −15…−40, sat −10…−20 | **Background**: exposure −0.2…−0.6, saturation −10…−25, texture −10…−30, clarity −5…−15 | Not a black "studio" background on an eBird photo; no glow at the edge |
| Picture milky / hazy / flat | Blacks −10…−25, Contrast +5…+12, Dehaze +3…+5 | **Subject**: contrast +5…+10, clarity +5…+10 | Re-check the dark plumage afterwards |
| Picture too hard | Contrast −10…0, Blacks toward 0, Clarity/Dehaze 0 | | |
| Sky pale or dull | Blue lum −10…−15, sat +5…+10 | **Sky**: exposure −0.1…−0.4, highlights −20…−40 | Not navy; no halo around the bird (intersect with background) |
| Colour cast on the whole picture | Temp/Tint (Tint ≤ ±10); green foliage cast → small Tint toward magenta; blue shade → warm slightly | | Keep real golden or sunset light |
| Cast only on the background (e.g. yellow-green, blue haze) | HSL sat −10…−30 on that hue | **Background**: temperature/tint ±5…15, saturation −; or local Point Color on the inverted subject | |
| Cast on the bird (green spill from foliage, blue shade) | | **Subject**: temperature/tint ±5…10; Point Color: sample the cast, shift hue/sat | Never change ID colours (bill, legs, plumage) |
| Feathers soft | Texture +5…+10 | **Subject**: texture +10…+20, sharpness +10…+25 | Halo, crunch (detail.md) |
| Busy, sharp-ish background | | **Background**: texture −20…−30, clarity −10, sharpness −20…−40, noise + | No smearing or cut-out edge |
| Noise | AI Denoise (user default, on every photo); no extra Luminance NR on the bird (detail.md) | **Background only**: noise +20…+50; never on the bird | Any smoothing of the plumage |
| Eye lost in shadow | | Eye mask (needs LrC 15.6: radial/brush): exposure +0.2…+0.5, small; or subject-mask shadows | Catchlight "barely perceptible"; never paint one in |
| Distracting object | Crop; vignette −10…−15 | **Background** darken | Removing it is **not allowed for eBird**, except dust |
| Horizon tilted | CropAngle ± (water line, shore) | | Don't straighten a naturally sloping branch |

## Starting points by situation (global → masks)
**Dark bird, soft or front light** (black hawk, vulture, cormorant, ani, Green Heron)
- Global: Contrast −5…+5, Shadows 60–80, curve Shadows +15, Blacks −5…−10, Texture 5.
- Subject: exposure +0.3, shadows +25, texture +15, clarity +8.
- Background: exposure −0.3, saturation −15…−20, texture −20, clarity −10.

**Dark bird backlit against the sky (flight)**
- Global: Shadows 80–100, curve Shadows +30 / Darks +15, Blue lum −10.
- Subject: exposure +0.3…+0.6, shadows +30, texture +10.
- If the subject mask grabs sky between the primaries, `combine_mask` subtract sky.
- Watch: a white fringe along the wings, and an unnatural lift (eBird).

**White bird** (egret, ibis, tern)
- Global: Exposure for the white; Highlights −60…−100; Whites −10…−30 (or + if dull); Blacks −10…−20; Shadows modest.
- Subject: highlights −30, texture +10.
- Background: exposure −0.2…−0.4 so the white separates.
- Avoid: grey whites and blue-tinged whites (check the WB on the white).

**Light or mid bird in shade** (Boat-billed Heron, warblers, flycatchers)
- Global: Contrast +10…+15, Blacks −15…−25, Highlights −60…−80; warm slightly if it is blue.
- Subject: exposure +0.2…+0.4, texture +10.
- Background: exposure −0.4, saturation −10.

**Small bird in busy foliage**
- Crop first. HSL Green/Yellow calmer.
- Subject: exposure +0.2…+0.3, texture +10…+15, saturation +5.
- Background: texture −20…−30, clarity −10, saturation −15, exposure −0.2.
- Subject masks on small birds in leaves often catch leaves: check the coverage (local_Exposure +3 trick) and subtract.

**Overcast grey shorebirds**
- Global: Contrast +5…+15, Blacks −10…−15, Whites +5…+15, Texture +10.
- Subject: texture +10, clarity +5.
- Background: usually nothing.
- Don't add warmth to flat light.

**Harsh midday sun**
- Global: Highlights −60…−100, Shadows +30…+50, Contrast −5…0.
- Subject: highlights −20, shadows +20.

**Golden hour / sunset**: keep the warmth. Only tame orange saturation if the plumage colour is wrong.

**Night / very high ISO**
- Denoise on (user default). Exposure for ID, Texture 0, no Clarity.
- Accept grain; the goal is that the bird can be identified.

**Flight shot against a white or overcast sky**
- Global: Exposure for the bird (the sky will go white), Highlights −40…−80.
- Subject: shadows +25, exposure +0.3.
- Don't try to rescue a blown sky.

**Dark bird soaring against a hazy, white or pale sky** (vulture, black hawk, frigatebird). The user says this is the most common problem they fix by hand. Tested 2026-12-07 on RN0_7490.
- The usual mistake is exposing up for the bird: that washes the sky out to white-blue and the bird turns grey-blue.
- Instead pull the global exposure **down** (−0.5…−1 EV from the Auto value), Highlights −100, Whites −30, Blacks −30…−35, Contrast +15, Dehaze +15…+20. The sky becomes a real blue and the bird gets its shape back.
- Kill the cast: HSL Blue −25 / Aqua −15 saturation. If pale or white primaries turn yellow from the dehaze and blue cut, set Yellow saturation −45 and Orange −20. Check the wingtips: they are ID features.
- Bird mask: shadows +40, exposure +0.4, highlights −30 (pale primaries), saturation −20, texture +12.

**Small bird backlit against a pale sky, no subject mask** (Select Subject often fails here): Exposure +0.5, Highlights −100, Whites −10…−25, Shadows 90–100, tone curve Shadows +30 / Darks +15. Shadows alone are not enough.

**Colourful bird in sun** (yellow euphonia, tanager): don't add saturation on top of sunlight, because it looks fake. Vibrance ≤10, no extra saturation on the bird mask, exposure −0.2.

**Mid-tone bird with dull colour in shade** (olive flycatcher): Contrast +12, Vibrance +22, Saturation +5, Blacks −25.

**Shorebirds on a bright quay or water** (Ruddy Turnstone): Vibrance ~24, bird saturation +18. Keep the blue water toned down (Blue −15).

## Black or very dark bird in flight against an overcast sky (frigatebird, Glossy Ibis)
- Global: sky light (Highlights −80…−90, Whites +10, exposure for the sky).
- Subject mask: exposure −0.15…−0.35, shadows −10…−20, blacks −30, contrast +15, saturation −10…−15, texture 12. The bird must read black, not grey or brown.

## Waterbirds in a wetland, even soft light
- Global Rich look (Vibrance ~20, anti-blue on the water).
- Subject mask at most +0.05 EV and shadows +8, no saturation. Background mask −0.05 EV, saturation −5. A stronger split looks fake.

## Tone and crop checks from the user's fixes (2026-12-08)
| Check | Fix |
|---|---|
| Belly, underparts or a dark bird hard to read | Shadows +70…+80 and Exposure up until the plumage reads; Highlights −50…−100 to hold the sky; keep Blacks −15…−25 so black stays black |
| Two frames of the same bird look different | Copy tone and WB from the better one; then even out Exposure so the bird's brightness matches (camera exposure differences must not show) |
| Crop tight on a high-ISO or soft photo | Widen: tight crops magnify noise and look cramped; median crop was only 28% of the frame |
| Square or panorama on an ordinary photo | Back to 3:2 (2:3 for tall birds); keep creative formats for the best few |
| Flock or group | No bird cut by the frame edge |
| Yellow cast / loud colour on green | WB cooler (Custom), Vibrance 10–15 |
| Sky blown white, bird faded (shot at +2…+3 EV against sky) | Exposure −0.5…−0.7, Highlights −70…−90, Whites −25…−30, Shadows +35…+45, Blacks −15…−20, Contrast +10…+18, Dehaze +8…+10; WB back to neutral if warmed (pale blue sky stays blue) |
| Whole scene too dark (shot at −1 EV in shade) | Exposure about +1.5, Shadows +90, Highlights −90; subject mask light (Shadows +25, Blacks +5) so the bird is not brighter than its surroundings; calm bright foreground greens (Sat −15, Lum −10) |
| Sharpening | Sharpness 40, **SharpenEdgeMasking 40–45** (only edges get sharpened, not background noise) |

## Black or dark bird perched: the head and eye must read (pass 3, 2026-12-08)
Global Shadows +70…+80 is not enough when the head is in its own shadow (Black Catbird RN0_8321: "head and eye still very dark"). Add a **subject mask**, scaled to how dark the head is, and check the eye at 100%:

| Case | Subject mask | Examples |
|---|---|---|
| Head/eye lost in black, shade | exposure +0.3, shadows +45, blacks +5, texture +10 | Black Catbird in shade |
| Black bird, head dark but plumage reads | exposure +0.15…+0.2, shadows +30…+35, blacks −5, texture +8 | Melodious Blackbird, Black-cowled Oriole (all-black side) |
| Dark brown/grey head in shade | exposure +0.2, shadows +30, blacks 0, texture +8 | Golden-fronted Woodpecker head in shade |
| Bird in dappled light (leaf shade on the head, part in sun) | **no mask**: the lift brightens the shade patches and looks fake | Black-cowled Oriole RN0_9279: the user preferred the before |
| Mostly reads, eye a bit lost | exposure +0.3, shadows +40, blacks +15, texture +5 | Common Black Hawk in side light |
| Bird in flight against flat sky, high ISO | **no mask**: the subject edge shows as a fake contour (halo) | Yellow-crowned Night-Heron at dusk RN0_0476: before "much better" |
| Backlit bird against white sky | **no lift**: at most shadows +15, blacks −10 | woodpecker underside against overcast sky: a lift washed it out |
| Head and eye already read | **no mask** | sunlit hawks, birds in good light (RN0_1958 Green Heron was better before a push) |

**When a mask helps:** a perched bird in even shade, whose head is lost in black (user: catbird "slightly better after", Common Black Hawk "nicer after"). Expect small gains; the global Shadows lift does most of the work. Results sit at the limit of the noise, so keep the lift small at high ISO.

**First try was too strong (pass 3, 2026-12-08):** exposure +0.5 / shadows +60 / **blacks +25** turned the Melodious Blackbird and an oriole blue-grey, the catbird slate, and washed out two woodpeckers. Positive Blacks in the mask is what greys a black bird: keep mask Blacks ≤ +5 on black birds and lift with Shadows instead. Always compare the head before/after at 100% on the export.

- **Black-and-yellow birds** (orioles): add highlights −25 to the mask so the yellow does not clip while the black lifts.
- **Black birds in flight** against the sky (vultures, frigatebirds, black hawks overhead): no lift mask. A silhouette with a readable head is fine; see the flight recipe above (they stay black).
- The bird must still read as black: if it turns grey or blue-grey, lower mask Blacks first (to −5), then Exposure.
- A mask lift on a high-ISO photo needs the higher Denoise row (detail.md).

