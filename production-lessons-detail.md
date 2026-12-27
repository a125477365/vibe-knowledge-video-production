# Production Lessons Detail

> 总入口 `master-skill/SKILL.md`：先读它按题材路由，再全文读 `narration-writing/`（共用解说，宇宙意义范本标准），然后读本文件。本文件只管本格式，不复述解说条文。

> 解说规则共用 `narration-writing/`（通用解说 skill，所有格式共用，范本为宇宙意义视频解说稿）：解说句子怎么写以它为准，本文件只管本格式的画面与制作，不复述解说条文；冲突时以 `narration-writing/` 为准。
> 章节/集数标注（长版完整横屏全集、长版拆分横屏第 N 集/共 M 集、短版竖屏第 N 集/共 M 集，四处一致）与竖屏安全区（刘海、抖音按钮、底部文案）见 `blackboard-explainer/SKILL.md`「章节/集数标注与竖屏安全区」节，渲染与抽帧验收按该节，不在此复述。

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

## Borrowed from AI short-drama production (analysed 2026-12-25)

Reference analysed at the user's request: a Douyin AI historical-dialogue short drama (AI讲人《帝王对话》第15集 隋文帝, 2026-12-24), apparently generated with a ByteDance-stack video model (即梦 Seedance class) and finished in 剪映 PC, judged from its tags, watermark and declared AI generation. The borrowable part is the pipeline, not the format: the blackboard format, MAI_03 narration, no background music and the real-footage-first rule for real events all stay unchanged. Do not turn a science video into a realistic costume drama because a drama pipeline exists.

- Lock recurring figures with a reference sheet before generating. Any figure, animal, object or AI character that appears in more than one shot gets one approved reference image (face, build, clothing or markings, style) saved with the project, and every generated shot of it is fed that same reference, plus scene and style references where the tool accepts several. Generating each shot from text alone is what makes the same character drift in age, face and clothing between cuts. This applies to realistic chalk assets on the blackboard too: one approved asset per recurring subject, reused, not redrawn per shot.
- Generate voice and lips together for on-screen speaking characters. When a character speaks lines on screen, use a model that generates audio and picture in one pass with phoneme-level lip sync, instead of synthesizing speech separately and pasting lips on afterwards, which always lags. This does not replace the narration voice: MAI_03 at speed 95 remains the narrator. A speaking character is a separate, user-approved exception, and its native audio must be stripped of any generated background music before mixing, because the no-music rule still applies.
- Keep generated realistic inserts short and cut on sentence boundaries. A generated shot of a few seconds to about ten seconds, hard-cut to the next speaker or idea at the end of a line, hides drift before it shows. Do not hold one generated realistic take long enough for face, hands or clothing to wander, and do not use a dissolve to cover a drift that a cut would hide cleanly.
- Design the scene around what generation does badly. Seated or standing dialogue in medium close-up, warm even light and a blurred background reads as real; hands gripping objects, readable text or signs inside the generated picture, complex multi-person physical interaction and precise mechanisms do not. Keep those out of the generated layer: every word, number, formula, label and nameplate is exact post overlay drawn by code, never text the model generated inside the picture.
- Let the post layer carry attention. Subtitles, nameplates, chapter titles and labels added in editing are part of why the reference film feels finished; they tell the audience who is speaking and what to listen for. Keep them exact, timed to the word-level timeline, and inside the safe area, as the main skill already requires.
- Check the licence and the voice before adopting a generation route. A model that can clone a face or voice from one photo, or whose commercial terms are unclear, needs the same licence check as any community method before it carries a publishable film, and a character voice generated natively must stay the same across episodes or the change needs user approval.

## Where work runs, in detail

- GPU vs CPU split (user 2026-11-19): use the GPU wherever a task can use it. GPU is the Windows server RTX 3070 Laptop 8GB. GPU: CosyVoice narration, torch 2.5.1+cu121, about 8x faster than CPU; ffmpeg encoding NVENC, about 2.4x faster; faster-whisper transcription, device cuda, about 6x faster than CPU; XTTS, LatentSync lip sync and GFPGAN face restoration where used. GPU jobs queue one at a time; confirm with the user first when someone else is using the GPU. CPU, no GPU path: PIL frame drawing, ffmpeg audio work, and stream-copy assembly. Those stay CPU and run on the local VM first. Cloud, not local GPU: image and video generation.

- CosyVoice batch script must run from the CosyVoice install directory. The cosyvoice package lives in the install directory and is only importable when the script runs from there. Copy the script to the CosyVoice directory and run it from there; keep the data paths pointing at the project directory. The .bat that launches it must cd to the CosyVoice directory first.

- SSH closing mid-batch does not kill the batch. If the SSH session closes mid-batch, the batch survives on the server and completes all chunks. Do NOT re-run the whole batch. Poll the progress log in fresh SSH sessions and resume from the manifest. The start /b detached launch does NOT work, use a synchronous call via SSH; if the session drops, poll and resume, do not restart.

- Transcription is fast when CUDA is already warm. When faster-whisper runs right after narration in the same server session, CUDA is already warm: the model loads in seconds rather than about 50 s, and each chunk transcribes in about 1 s. Batch narration and transcription together in one server session when possible.

- Model work: image and video generation run in the cloud; CosyVoice, XTTS, LatentSync, Wav2Lip and faster-whisper run on the Windows server, where they are installed.

## Map and timeline checks

- Clip every front line and arrow to the landmass it describes and keep fronts and arrows out of neighbouring countries and out of the sea.

- Check border lines against a reference for every segment and do not draw a straight line where the real line bends and check that the timeline moves forward through the whole film.

- Check for omitted campaigns or turning points and ask the user whether to add them and zoom out far enough that the whole theatre stays visible.

- When the user points out one map error, self check every analogous segment across the whole film to the same standard before you report the fix.

## Narration synthesis checks (wording rules: `narration-writing/`)

- Before full synthesis, list every polyphonic or tone critical word and synthesize each one alone and send each isolated sample to the user for ear approval.

- Do not use a spelling trick inside a word to fix a tone and keep the approved voice and tone sample as the reference for the full narration.

- Wording, title and script language checks follow `narration-writing/`; not restated here. This section keeps only synthesis mechanics.

- Synthesize narration in as few calls as you can while keeping each call reliable and keep one voice and one speed and add short crossfades between segments.

- Measure silence and flag any gap longer than 1.2 seconds and check that no segment is truncated and anchor every sound effect to its naming word.

## Motion and cue timing

- Sample two frames 0.8 seconds apart in each shot and fix any shot with no pixel change. Do not add a camera push or pull to every shot, a slow push is only for videos where the user explicitly approved it, not a default; on the blackboard a static camera is the default and movement comes from the animated elements in the frame, while flight films follow the flight detail file.

- Give every shot a carrying image from its opening to its first cue and move any cue that would land inside the last 0.7 seconds of a shot.

- Show each graphic element on its naming word 0.1 to 0.2 seconds early and keep it fully invisible before that word and ease entrances with a spring and stagger them by 3 to 6 frames and make exits faster than entrances.

## Supervision detail

- Before delegating a long recording or render, write down the last progress evidence and next check time, and set an actual scheduled watch when the turn may end first. A promise to keep an eye on it is not a watch. Each check reads output size and modification time or process state directly, and one named agent recovers a stuck step. When the user asks for shutdown after completion, verify no desktop or GPU task remains, then shut down or report the exact blocker and alternative in the same message. Never claim either without evidence.

- For a long render on the user machine, estimate the total time from one still frame net render time, excluding startup and shader compile time, and report frames done out of the total at each check even when no segment has finished. Still-frame iteration counts as work that needs reporting. The user should never have to ask whether it is done yet. Stop the render promptly when its still frame fails the realism gate or the user changes route, verify the GPU is idle afterwards, and do not let a rejected version render to completion in the background.
