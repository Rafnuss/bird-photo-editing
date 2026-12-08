# Selection: choosing photos and removing near-duplicates

Selection comes **before** editing: only picks get edited, and every pick costs Lightroom time.

## Flag strategy (Lightroom, eBird upload)
| State | Meaning |
|---|---|
| **Pick** (flag P) | Will be uploaded to eBird: edit it, export it, attach it to its checklist. |
| **Unflagged** | Kept in the catalog, not uploaded. This is the normal state of "not chosen". **Not a reject.** |
| **Reject** (flag X) | Only for the user's own deletion pass (blurry, empty frame). Never set it yourself. |

- Removing a duplicate from the selection = **Pick → Unflagged**. Adding one back = **Unflagged → Pick**.
- Never delete, reject or remove photos from the catalog. Ask first for anything beyond flags.
- Virtual copies ("nice" versions) stay unflagged: see ethics.md.
- Back up the flags before any write (`photo id, pick` CSV from a catalog copy), and list exactly what changed afterwards.

## What to keep (the user's rules)
1. **At least one photo of every species** seen on each checklist with a photo, even if it is poor. A record shot of a scarce species is worth more than a fifth good photo of a common one.
2. **Nice or interesting species: a few more**, but only when each one adds something:
   - another view (side, front, back, flight, wings open, underwing, tail spread)
   - another individual, sex or age (male/female, juvenile, moult)
   - behaviour (feeding, calling, display, with prey)
   - ID features visible in only that frame (bill, legs, eye colour, wing bars, rump)
   - habitat context (a wide frame showing where it was)
3. **Near-duplicates, strictly**: two photos are duplicates only when a viewer would see **the same picture**: same bird, same position in the frame, same pose (head, bill, wings, legs), same background and framing. Time is never evidence on its own: a burst taken in the same second can hold three different pictures, and two frames minutes apart can be the same. Another pose, head turn, zoom, framing, a second bird or different light means **both stay**. When in doubt, keep both. (Mexico 2026: a first pass that grouped by time and "similar" frames suggested 326 drops out of 888; the user rejected it as "way too many". The strict rule gave 10, which the user accepted unchanged.)
   Among true duplicates, keep **one**, the best by this order:
   1. sharp eye (check at 100%: `get_photo_preview` with a `region` on the head, or `get_photo_stats` sharpness as a first sort)
   2. head angle: turned toward the camera or in profile, not away; eye catchlight
   3. nothing over the eye or the body (twigs, leaves)
   4. whole bird: no cut feet, tail or wing tips
   5. light and exposure (no blown whites, no deep-shadow face)
   6. composition and room in front of the bird
4. **eBird limits**: at most 10 photos per species per checklist (eBird media FAQ; one older page says 20), and only if they are sufficiently different. Aim for **1–3 per species per checklist**, up to ~5 for a special bird.
5. Upload rating: rate after upload on eBird. Locally, stars are the user's; don't change them.

## How to build the series
A **series** = one species at one place and time, which in practice means one species within one eBird checklist. A gap of more than about 30 min, or a new checklist, starts a new series, even for the same species.

1. **Time order and bursts.** Read capture times from a catalog copy (sqlite `Adobe_images.captureTime`). Correct the camera clock first, if it is wrong (for the Mexico trip: +3 years, −6 h −1 min in Quintana Roo, −7 h −1 min in Yucatán). A gap ≤ 90 s = same burst.
2. **Checklist.** Give each photo the latest checklist that started no later than 2 minutes after it (photos can be taken just before the user starts the checklist). A photo goes to "no checklist" only if it is more than 3 h after that checklist's start **and** its species is not on that checklist (long checklists run for hours). Non-birds go to their own folder.
3. **Species by eye.** Bursts are not species. Build contact sheets (48 per sheet) from fast thumbnails and tag each photo with a species code (eBird 6-letter code, e.g. `leasan`). Split a burst when the species changes, and merge bursts of the same species in the same checklist. A subagent can do the tagging from the sheets; check its uncertain ones yourself.
4. **Within a series**, find duplicates **by eye on the current crops**: one sheet per series with every photo as it will be published, judged against the strict rule above. Pixel similarity (correlation of downscaled frames or crops) did not separate duplicates from similar frames: use it at most to sort, never to decide.

Thumbnails: the JPEGs embedded in each NEF are fast and need no Lightroom call, but show the full frame, not the crop. On the Z 8, `exiftool -b -JpgFromRaw` is the full 8256×5504 image (≈1.2 MB, 0.2 s), the one to judge focus on; `-PreviewImage` is a small one. Lightroom's cached previews (`Previews.lrdata`) are cropped (see workflow.md). For sharpness at 100%, look in Lightroom or use `get_photo_preview` with `region` on the head.

## Suggesting the keepers
For each series decide `keep` or `drop` for **every** photo (picked and unpicked), with a short reason:
- keep: "best eye", "only flight shot", "female", "habitat", "only photo of this species"
- drop: "near-duplicate of RN0_7856 (eye softer)", "head turned away", "twig over eye"

Start from the user's current picks: they have already made a choice. Suggest a drop only for a true duplicate (rule 3); don't drop a photo for being weaker, "head turned away" or redundant in your view. Don't drop the only photo of a species.

**Thumbnails must show the current crop.** Build review thumbnails from the crop as it is in the catalog *now* (embedded full frame + current CropLeft/Top/Right/Bottom), not from Lightroom's cached previews or an earlier work folder: after a recrop pass, old thumbnails showed birds as cut and misled the user.

## Interactive review → apply
Script: `scripts/selection_review.py` (Python 3, standard library only).

1. Write `series.json` in a new work folder (format at the top of the script), with thumbnails in `thumbs/` next to it. Give each photo `raw` (the raw file path from the catalog), `rotate` (Lightroom orientation AB 0, BC 90, CD 180, DA 270) and `crop` (CropLeft/Top/Right/Bottom/Angle from the develop settings): the user wants to judge detail at full resolution, not on thumbnails.
2. Run `python3 scripts/selection_review.py serve <workdir>`. It writes `index.html` and serves it on http://127.0.0.1:8765 (localhost only). Open it in the in-app browser, or tell the user the URL.
3. The user sees each series, with the suggested keepers marked. Click a photo to toggle keep/drop, or use the buttons per series (keep suggested / keep all / keep none). ⤢ on a photo (or shift+click) opens the full-resolution viewer: the camera's full-size JPEG, extracted on demand by the server and cached in `full/`, with the Lightroom crop drawn on it. **compare** on a series shows 1–4 frames side by side with linked zoom and pan, so the same spot (the eye) can be compared at 100%; ← → move through the frames keeping the zoom, K/space toggles keep/drop. The counters update live and the choices are kept in the browser (localStorage), so restarting the server loses nothing.
4. **Validate & submit** sends the selection to the local server, which writes `decisions.json` and a timestamped copy, and then stops. Wait for it with Bash `run_in_background` (the server process ends on submit). If the server is not running, the page offers "Download decisions.json": the user saves it into the work folder.
5. Apply: compare `decisions.json` with the current flags. Then call `set_rating_and_flag` once with `flag: pick` for the photos to keep that are not picked yet, and once with `flag: none` for the picked photos to drop. Never use `reject`. Re-read the flags from a catalog copy and report the counts: kept, newly picked, unflagged.
6. Put the changed photos in a collection (e.g. `Claude review › Selection <date>`) so the user can check them in Lightroom.

Sources: eBird Help Center, photo guidelines and eBird media FAQ (photos per species, "sufficiently different"); the user's own rules from the Mexico 2023 culling (2026-12-06/07).
