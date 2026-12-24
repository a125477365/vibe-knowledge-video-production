# Production Lessons Detail

## Motion, counters, subtitles and assembly - production lessons

- Ball speed: never more than about 1 ball diameter per frame. A ball moving faster strobes/teleports instead of rolling. Fix: slow the lane to about 600 px/s, 25 px/frame, at most 1 diameter, spawn every 0.5 s, add a fading motion trail. A literal large speed ratio is unwatchable at 24 fps, the ratio lives in the loopback counter and the narration only, not in the pixel speed.

- Counters must reach their target and hold. A counter that is still rolling when the shot cuts never shows its final value. Roll the counter to the target by the end of the sentence and hold it about 0.6 s before the cut.

- Anchor cues to the example, not the question. Ball/counter cues anchored to the first mention, inside the hook question, start 2-3.5 s early. Anchor them to the second mention, the example sentence. A punchline badge pops only on the punchline word, never from the shot opening.

- Subtitles: split per clause, and accept the slow-read residual. Build subtitles from a per-clause split of each sentence, one line per spoken clause, 1-3 s per line, a whole sentence as one subtitle line spoils the next clauses. After splitting, a residual may remain where single sentences are read slowly. This is an ACCEPTED residual: do not chase it by changing the style unilaterally; report it honestly and leave it for the user to decide.

- SENTENCES drives timing; SUB_LINES is display only. Never edit SENTENCES when splitting subtitles, it drives the roll/cue timing. Edit only SUB_LINES, with context anchors so each split is unambiguous. Verify the table is intact afterwards.

- Whisper mis-hears words, anchor cues with the heard spelling. Whisper normalizes numbers to digits and mis-hears words. When a cue lookup fails, use the actual heard spelling from the transcript as the anchor, not the script text. Whisper also cannot prove a number was read correctly, only the user ear can.

- Font: no superscript glyphs in counters. A mono font may lack superscript glyphs, so an exponent renders as a tofu box. Draw exponents with regular digits scaled down and raised, never as superscript characters.

- Frozen shots: add micro-motion, never a push. If a shot shows no pixel change over a long stretch, add a continuous micro-effect to that shot, an orbiting dot, grid scaling, queue balls speeding up, a clock hand sweeping, LED blinking, matrix points pulsing, a progress line, and keep the camera static. Never fix a frozen shot with a camera push.

- Assembly: never use ffmpeg -shortest. It drops the last frame. Mux the full audio and video explicitly and verify the frame count afterwards.

- Master encoding: CRF 12, not CRF 18. CRF 18 produces a single-pixel encoding artefact on high-contrast title glyph edges. CRF 12 plus preset slow brings it to an invisible level. Use CRF 12 for the master. Preview stays CRF 28.

- Preview is libx264, not NVENC, on the local VM. The local VM has no GPU, its ffmpeg lists h264_nvenc but opening it fails. Previews are made with libx264 CRF 28. NVENC is only for re-encodes on the server, where the GPU exists.

- Verification gates (all measured, all must pass). Integrated loudness minus 16 LUFS, true peak at most minus 1 dBTP; no silence at least 0.5 s in the finished master; every frame present; sample two frames 0.8 s apart in each shot, every shot must show pixel change and static corner/title regions must be exactly 0; contact sheet from one frame near the end of each scene. Master: libx264 CRF 12 1080p plus AAC, faststart. Preview: libx264 CRF 28 720p, faststart, loudness re-measured.

- Ghost guide lines fill an empty opening. When a shot opening has only the subject and a large empty background area, the frame reads as bare. Fix: draw the future elements as faint ghost guide lines, thin grey lines, from t=0, so the frame is full from the first frame; when the naming word arrives, the coloured element is drawn over the ghost line and activates. The sync rule is unchanged.

## Audio finishing and chapter quality control

- Pre-limit hot peaks before loudnorm. When the raw mix peaks are hot, two-pass loudnorm alone can land off the loudness target, put a limiter before loudnorm so the target is hit; verify the integrated loudness and true peak after.

- Denoise by measurement, not by habit. Measure the quietest 0.2 s window of a narration chunk first. CosyVoice zero-shot output has a broadband hiss floor, about minus 42 to minus 47 dBFS in quiet moments: denoise it with anlmdn plus a gentle highshelf cut above 6 kHz (afftdn and noise gates do NOT remove it), and verify per chunk that level and LF-HF gap both improve while speech-band energy stays the same. Local TTS (MAI_03) measures near digital silence in quiet moments, about minus 76 dBFS, with no hiss: skip denoise there, it only damages quality. Decide from the measurement every time and fall back if denoise makes any measure worse.

- Score each chapter on the explainer video quality rubric and do not ship any chapter with a score below 2 out of 5 in any dimension and build a contact sheet from one frame near the end of each scene and look at it beside the reference.

- Send frame by frame quality control to a fresh context reviewer who did not build the film and fix every top priority defect before delivery and do not describe your own review process as part of the delivery.

- After any visual scheme change, recheck every narration line against the rendered frame at its timestamp and do not pass quality control by checking the script against the script or the source document alone.

- Check that every named object, place and reference in a narration line is visible in the frame at its timestamp and that every unnamed pronoun has a named referent visible on screen at that moment.

## Where work runs, in detail

- GPU vs CPU split (user 2026-11-19): use the GPU wherever a task can use it. GPU is the Windows server RTX 3070 Laptop 8GB. GPU: CosyVoice narration, torch 2.5.1+cu121, about 8x faster than CPU; ffmpeg encoding NVENC, about 2.4x faster; faster-whisper transcription, device cuda, about 6x faster than CPU; XTTS, LatentSync lip sync and GFPGAN face restoration where used. GPU jobs queue one at a time; confirm with the user first when someone else is using the GPU. CPU, no GPU path: PIL frame drawing, ffmpeg audio work, and stream-copy assembly. Those stay CPU and run on the local VM first. Cloud, not local GPU: image and video generation.

- CosyVoice batch script must run from the CosyVoice install directory. The cosyvoice package lives in the install directory and is only importable when the script runs from there. Copy the script to the CosyVoice directory and run it from there; keep the data paths pointing at the project directory. The .bat that launches it must cd to the CosyVoice directory first.

- SSH closing mid-batch does not kill the batch. If the SSH session closes mid-batch, the batch survives on the server and completes all chunks. Do NOT re-run the whole batch. Poll the progress log in fresh SSH sessions and resume from the manifest. The start /b detached launch does NOT work, use a synchronous call via SSH; if the session drops, poll and resume, do not restart.

- Transcription is fast when CUDA is already warm. When faster-whisper runs right after narration in the same server session, CUDA is already warm: the model loads in seconds rather than about 50 s, and each chunk transcribes in about 1 s. Batch narration and transcription together in one server session when possible.

- Model work: image and video generation run in the cloud; CosyVoice, XTTS, LatentSync, Wav2Lip and faster-whisper run on the Windows server, where they are installed.
