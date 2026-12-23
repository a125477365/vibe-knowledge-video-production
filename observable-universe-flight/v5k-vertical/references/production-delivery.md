# Production and Delivery Checks

Open this file before encoding, patching, building an opening, making another aspect ratio edition, moving large frame sets or cleaning up process files.

## Encode, patch and splice

- Encode the full film in parallel chunks. A patch re-encode, even a roughly 110 second tail, uses the same chunked parallel path. A single threaded frame by frame composite of a short tail once took about an hour, as long as the whole film, and is not acceptable.

- Estimate a patch against a full rebuild from measured throughput before choosing the patch. When the patch estimate approaches the rebuild time, take the faster path or tell the user the figures first. Keep reported start times, elapsed times and remaining estimates arithmetically consistent, because a timeline that does not add up destroys trust in the progress report.

- A patch changes only the layer it was made for. Raw frames and narration stay untouched unless the user approved changing them, and a patched overlay aligns to the existing narration, not the other way round. Say which machine ran the patch and where its output landed.

- Verify every splice point frame by frame before submitting. Check picture continuity with no skipped or duplicated frames, overlay speed, distance and elapsed time continuity, subtitles neither missing nor overlapping, and narration audio unbroken. Check both language versions and keep before and after frames as evidence.

- Use a new filename for every new version so players and platforms cannot cache the old one. Never overwrite or delete the previous version under the same name without naming it to the user first.

## Opening and destination structure

- When the opening uses a real telescope photograph, show the original released frame full width without cropping it into fake high definition, added text or enhancement, identical in both language versions. Measure the subject in pixels at delivery size and show a test zoom frame before claiming the viewer can find it. A huge original can still leave the subject invisible after scaling.

- Point an arrow at the subject's measured position, then zoom in stages with a rectangle of the video's own aspect ratio, three stages, repositioning the arrow to the subject's new position after every stage and fading it out at the final stage.

- Introduce the destination in three non repeating parts. Cover discovery and distance in the opening, a short reminder mid flight without showing its real photo early, and physical parameters with the real photo on arrival, the photo appearing the same second the narration mentions it.

- Tell each scale or subject explanation once only. Search the full narration for duplicated introductions and delete them instead of re-explaining a body already covered.

- Recalculate chapters from the finished film's measured timing. A changed opening shifts everything after it, so the previous version's chapters are wrong by that offset. Save chapters and read them back from the backend.

- Trim silent lead in from the opening, including generated intro clips. Narration or deliberate sound starts at once, because silent opening seconds lose viewers before the subject arrives.

## Another aspect ratio edition

- Re-record a vertical or other aspect ratio edition natively at the requested resolution on the same route. Never crop, stretch or upscale the landscape master and present it as a true vertical edition, and verify the delivered dimensions and sharpness from the file.

- Keep route, narration and subject rules from the approved edition and change only what the frame shape forces. Redesign the overlay for the new shape, show preview frames and get the style approved before the full render. The opening is built in the new shape from the first frame, not a still image dropped into it.

- Reuse probes from the approved edition for everything unchanged. Probe only what the new shape changes, such as field of view, camera switching between subjects and overlay layout, and say which earlier probe results are being reused.

- Expect modal dialogs to break scene switching in the new shape. A guard dialog can land off screen in a portrait window and block every switch while looking like a script failure, so probes disable time flow guards, dismiss all dialogs before switching and prove each switch with a frame. Verify language, time mode and frame rate settings from the engine before the full record, not from the script text alone.

- Restart the engine fresh before a full record that follows probes. Probe camera state carries into a record started in the same session and can waste the opening segment, so go from a clean launch through the menu into recording and check an early frame for subject position before letting it run.

- Treat the new edition as an addition. Do not replace, delete or reschedule an already published edition unless the user names that exact change.

## Version lineage, workspace and cleanup

- Report every version with its lineage in one place. Give the new filename, exact byte count plus a labelled size with decimal and binary units never mixed, the machine and full path, which machine produced it, and where the previous version is or who deleted it and when. A size change the user cannot reconcile, or an old version that silently vanished, reads as lost work.

- Verify a transfer by size or hash at the destination before reporting it arrived, and name source and destination. Compress a large frame set before moving it when that is measurably faster, and verify the archive after the move.

- Keep process files only in the agreed workspace directory for the project. Before cleanup, inventory every drive and machine the work touched, list what is retained as the sole master copy and what will be deleted, and delete only the named targets after confirmation. Process files scattered across drives the user ruled out must be reported, not quietly left.

- Before deleting recorded frames or other inputs that cannot be recreated cheaply, name the retained master and the cost of a future derivative edition, which may need a full re-record. Delete them only on the user's explicit instruction for that material.

- Put samples where the user can actually open them and give that path. When their network is poor, a local copy on their machine beats a chat attachment they cannot load.
