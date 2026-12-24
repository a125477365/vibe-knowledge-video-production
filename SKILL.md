# Vibe Knowledge Video Production

## Learn the method before you build

- Verify every named tutorial or reference source before you render anything longer than a trial and list what you took from each source.

- Read every file the user attaches before you choose a topic, a format or a script.

- When the user supplies attachments, take the topic and the format from those attachments and do not choose a different topic from a trending chart or from your own idea.

- If an attachment will not open, say so and ask the user what it holds before you build anything from it.

- Build only a short trial of about 10 seconds first when the method is new and show it to the user before you render the full video and mark any early render as a draft.

- Build a word level timeline from the finished narration and derive every subtitle, graphic, arc, circle and sound cue from those word timestamps instead of hand typed seconds.

- Write a shotbook and one theme object before you build and list unfinished or uncollected footage so a shot with no real footage must justify itself in writing.

- Render one complete sample shot with audio and build the rest only after the user confirms that sample and check the licence of any community method before commercial use.

## Approve the script and storyboard first

- Draft the narration and the map storyboard and send them for user approval before you render the full video.

- Cover a systematic topic per video, such as mechanics, and cover all of its knowledge; keep each video around 5 minutes. When one topic holds too much for one video, split it into several episodes, but each episode must be complete on its own: never split one piece of content across two episodes.

- Keep narration in Chinese when the user asked for Chinese narration and keep one voice through the whole video unless the user approved a change and set length by story completeness.

- Keep narration to verifiable time, place, parties, movements and outcomes and leave out political evaluation.

- Give each shot one idea and one concrete visual metaphor and keep at most three subject groups on screen and rotate compositions so consecutive shots do not repeat the same framing.

## Check the map across the whole film

- Clip every front line and arrow to the landmass it describes and keep fronts and arrows out of neighbouring countries and out of the sea.

- Check border lines against a reference for every segment and do not draw a straight line where the real line bends and check that the timeline moves forward through the whole film.

- Check for omitted campaigns or turning points and ask the user whether to add them and zoom out far enough that the whole theatre stays visible.

- When the user points out one map error, self check every analogous segment across the whole film to the same standard before you report the fix.

## Measure the audio instead of claiming to hear it

- Never claim you heard the audio when you only checked files or waveforms and do not treat pitch, waveform or recognition as proof of correct tone.

- Before full synthesis, list every polyphonic or tone critical word and synthesize each one alone and send each isolated sample to the user for ear approval.

- Do not use a spelling trick inside a word to fix a tone and keep the approved voice and tone sample as the reference for the full narration.

- Write every number and decimal in the narration out in Chinese characters, not digits, as the TTS misreads digits and decimals. On-screen text stays as digits for readability; only the TTS input uses Chinese characters.

- Give every technical number a plain anchor the audience can feel, never drop a bare number or unit and assume everyone knows it. Lead with the plain concept or term, then the number, then one familiar comparison that makes the magnitude concrete. Choose the comparison that fits that specific number and context, it is a judgement call each time, not a fixed sentence to reuse. Apply this awareness to every number in every episode, not just the one the user pointed at.

- Before presenting any title or script for approval, do a dedicated re-read of every modifier and attributive. Read each one as a viewer who has never seen the term would: if it is technical, awkward, or hard to grasp, replace it with a plainer one. A bare generic noun fails the same way a bare number does: every noun in a title or heading must carry its owner and context, whose it is, around what, of what. Ask whose, around what, of what for each noun phrase; if the answer is not in the title, add it.

- Synthesize narration in as few calls as you can while keeping each call reliable and keep one voice and one speed and add short crossfades between segments.

- Measure silence and flag any gap longer than 1.2 seconds and check that no segment is truncated and anchor every sound effect to its naming word.

- No background music (user 2026-12-13): narration only, no music bed, no sine pad, no ambient drone under the voice. The user heard the pad and rejected it. Keep narration pauses short so the film never feels dead, but do not fill them with music.

- Pre-limit hot peaks before loudnorm. When the raw mix peaks are hot, two-pass loudnorm alone can land off the loudness target, put a limiter before loudnorm so the target is hit; verify the integrated loudness and true peak after.

- Telemetry HUD in the SpaceX webcast style (user 2026-12-13): when a film shows live flight parameters such as speed and distance, present them like a SpaceX launch broadcast, a clean bottom telemetry bar with thin lines, arc gauges for speed, large plain numerals for distance and velocity, small labels, no boxy panel of stacked text lines. The user rejected the stacked-text HUD as ugly.

- Flight films are one uninterrupted flight, not a body-by-body tour (user 2026-12-13): when the format is a journey past a sequence of objects, the camera is the ship, flying continuously; each object is introduced as the ship passes it, entering the frame, growing, sweeping by and shrinking behind, with no cut to a separate presentation shot per object. Objects not on the flight path are not introduced at all, the ship does not detour for completeness. Narration stays light, a few facts per pass-by, not a detailed lecture on each stop. Speed only ever increases, in steps between scales, and stays constant within a scale (user 2026-12-13): slow between Earth and Moon, faster between planets, faster still between galaxies, never decelerate. Do not narrate every speed change, constant speed commentary annoys the viewer; at most one brief line when the scale jumps. The camera stays locked on the body being passed, from far approach through closest pass until it recedes behind, so the pass-by is felt; the ship never stops above a body to lecture. A body just passed stays visible while the ship is still in its neighbourhood, Earth remains in frame during the Earth-Moon leg, it must not vanish on cue. Spatial order along the flight path must be physically coherent (user 2026-12-13): bodies lie along one outward path in true distance order, passed bodies shrink behind, the next body grows ahead, no body ever appears between two nearer bodies or crosses the path out of order. Route is set before flight: start point, waypoints, end point and each leg's speed, slower near, faster between planets, faster still between galaxies, only accelerating. The ship never stops at a body (user 2026-12-13): it flies past each one, gravity-assist style through the outer planets accelerating out of the solar system, constant speed within each leg so distances are felt. Orbit lines are kept minimal, a screen full of orbit lines is ugly. Camera looks back at Earth and the Sun while leaving, turns forward with stars rushing past on all sides crossing the Milky Way, and looks back at the solar system and Milky Way after leaving the galaxy. Leg durations are set by narration length, never long silent flying; intergalactic legs are far faster than light as needed to match the narration. On leaving the solar system the camera looks back at the whole solar system for a few seconds, and likewise looks back at the whole Milky Way on leaving the galaxy (user 2026-12-13). Every body carries a text label including Earth. Asteroid-belt rocks are irregular realistic rocks, not round balls.

- Denoise by measurement, not by habit. Measure the quietest 0.2 s window of a narration chunk first. CosyVoice zero-shot output has a broadband hiss floor, about minus 42 to minus 47 dBFS in quiet moments: denoise it with anlmdn plus a gentle highshelf cut above 6 kHz (afftdn and noise gates do NOT remove it), and verify per chunk that level and LF-HF gap both improve while speech-band energy stays the same. Local TTS (MAI_03) measures near digital silence in quiet moments, about minus 76 dBFS, with no hiss: skip denoise there, it only damages quality. Decide from the measurement every time and fall back if denoise makes any measure worse.

## Check text and publish only after approval

- Put no black background behind on screen text and use no punctuation in subtitles unless the user asked for it and keep labels inset from the frame edge by at least 140 pixels.

- Safe area: keep every on-screen element inside x 140 to 940 on a 1080-wide frame. All text, formulas, counters, gauges, panels, labels and markers must stay within 140 px of both side edges. Nothing important below y 1650. Verify by measuring the pixel bounds of every element in a sample frame from each shot, do not eyeball it.

- Send the finished video for user review and publish only after the user approves it and report only what you verified by measurement and what remains unverified.

- Douyin publish rules (user 2026-11-18/19): the title must not use book-title marks and must fit the 30-character limit; the cover must be manually chosen and must carry text explanation, a plain picture frame is not acceptable; topics must be selected via the # picker so they become linked topics, not just typed as plain text. When editing a scheduled post, keep its identity and scheduled time unless the user asks to change them.

- Upload checklist, all verified before clicking publish (user 2026-12-13): title, description, linked topics, both covers, chapters, AI-content declaration, collection, and scheduled time. Every item is checked in the filled form before submitting; if any item is missing or wrong, do not publish and fix it first. A scheduled or under-review video cannot be edited in the web creator centre afterwards, so everything must be right at the first submission; if something was missed, delete the scheduled post and re-upload complete rather than leaving it to fix after publishing.

- Covers: generate both orientations first, then upload them; never edit covers inside the Douyin editor, it is too slow. A horizontal video needs a horizontal 4:3 cover and a vertical 3:4 cover, both carrying the title text. A missing-cover warning in the form is a hard gate: do not publish until both covers are set and the warning is gone.

- The form saying the cover passed is not proof the cover saved (user 2026-12-13): an upload can show cover-check-passed in the form and still land with a near-black default frame as the cover and a cover-diagnosis-failed notice in the backend. After submitting, always open content management and visually verify the cover thumbnail is the custom cover image, screenshot it and look at it; verifying title, scheduled time and no duplicate is not enough. This matters most for dark films such as blackboard videos, whose default frame is near black and reads as no cover at all. If the thumbnail is a default or black frame, the cover failed no matter what the form said: delete the scheduled post and re-upload complete, then verify the thumbnail again. Do not count on repairing the cover later in the edit page, the cover editor there may not open under automation at all, hover and coordinate clicks included; the reliable fixes are re-upload before publishing or editing after it publishes. Root cause found 2026-12-13: feeding the cover image to the wrong file input leaves the cover canvas unchanged while the form still passes; upload through the cover editor's own upload-cover file chooser, and pixel-check the cover box preview actually changed to the custom image before submitting.

- Topics: pick the exact-match suggestion in the # picker. A containment match picks long-tail topics that merely contain the word, for example typing a short topic word and clicking the first suggestion containing it lands on a longer unrelated topic. Verify each picked topic in the description reads exactly as intended before publishing.

- Chapters: add video chapters in the upload form, after the upload itself completes. Chapter start times come from the narration timeline chapter offsets, one chapter per argument section, first chapter at 0:00, chapter names at most 12 characters. Verify the chapter count in the form before publishing.

- Upload the original master file without recompression. If a cloud browser file-size limit blocks the master, upload through a local browser automation channel on the user's own computer instead of compressing the film. Dismiss form popups before clicking form controls, an undismissed popup silently blocks clicks. The scheduled time is one combined date-time field; fill it in one value and read the field back to verify, do not pick the day from a calendar popup.

- Scheduled publishing only reaches 14 days from the current moment, precise to the moment, not just to the date. If the target date is beyond the window, park the video at day 13 at 18:00 first, then change only the date later once the target enters the window. Never trust a success toast on its own: refresh the content-management page and read back the scheduled time, title, status and that there is no duplicate.

- Verify a scheduled video actually exists, a scheduling task can die without a trace. After scheduling, confirm the video is in content management by title search and a scan of the full list. If a scheduling task ends without a report, do not assume it succeeded: check by title search first. If the video is not there, re-publish from the finished film, no re-render needed; check the draft box first, and only create a new post when no scheduled post or draft exists.

- Check a published video in the creator backend first, never by its public link alone. After the scheduled publish time, open Douyin creator backend content management first and read the video status and publish time there. A public link that says the video does not exist does not prove the video failed to publish. Do not report a video as missing or unpublished on a public link check alone, and do not ask the user to check the backend before you have checked it yourself.

- Collections: one video, one collection, choose it at the first submission. A video can belong to only one collection. Select the collection in the publish form at the first submission, so the video enters its collection when it goes live. A video that is already submitted but not yet published cannot have its collection changed afterwards, so it must be added to its collection after it publishes. A collection cover can only be changed by uploading a custom image, not by picking a frame from a member video.

- Write every Douyin title topic first, then hook. Put the theme words that name what the video is about at the start of the title, then add the hook after them, inside the 30-character limit and without book-title marks. A hook-only title that states a surprising result without naming the topic fails this check.

- Name the concept in the title, never a bare number and never a bare generic noun. Always attach the concept name with its attributive: name the specific thing, not just a number or a bare noun. Apply this to every title and every on-screen heading, not just the Douyin title.

- In a series, every episode title carries its episode number, counted within its own format. Prefix each title with the episode number so the order is visible in the collection list. The number counts only videos of the same format in the same series: short videos and long videos are numbered separately. Keep within the 30-character title limit. A title-only edit on a scheduled post keeps its scheduled time: edit only the title field, and do not re-upload.

- Sample two frames 0.8 seconds apart in each shot and fix any shot with no pixel change. Do not add a camera push or pull to every shot, a slow push is only for videos where the user explicitly approved it, not a default; a static camera is the default and movement comes from the animated elements in the frame.

- Give every shot a carrying image from its opening to its first cue and move any cue that would land inside the last 0.7 seconds of a shot.

- Show each graphic element on its naming word 0.1 to 0.2 seconds early and keep it fully invisible before that word and ease entrances with a spring and stagger them by 3 to 6 frames and make exits faster than entrances.

- Use real footage or a real photo for every real object and use code only for exact annotation such as subtitle, magnifier ring, leader line, chalk arc, map circle, counter and title card. On the blackboard, a real object such as the Earth uses a realistic chalk asset (autocrop plus screen blend onto the board), large and clearly visible as the shot subject; never substitute an abstract code-drawn polygon for it, the user rejected that on 2026-12-12 because the Earth was not recognisable. Extract frames and check the object reads clearly before delivery.

- Everything real, no procedural stand-ins (user 2026-12-13): planets, moons and galaxies must be rendered from real imagery, NASA/JPL/ESA mission photos and surface textures, real telescope photographs for galaxies and nebulae. A procedurally generated texture with invented continents or craters fails, however realistic it looks; the user rejected a procedural Earth on sight. Code may shade, light and move real imagery, and draw annotation, HUD and labelled scientific-model structures where no photograph exists, but it must never invent the surface of a real body. The universe background is the same (user 2026-12-13): starfields, galaxies and nebulae come from real telescope imagery, never procedurally scattered star points or painted nebulae; fly through real photographs with scale, pan and parallax layers instead. No hand-drawn meteors, star streaks or speed lines either (user 2026-12-13); flight feel comes only from real background movement and bodies passing by. Verify each asset source and licence before use and keep attribution where the licence requires it.

- Score each chapter on the explainer video quality rubric and do not ship any chapter with a score below 2 out of 5 in any dimension and build a contact sheet from one frame near the end of each scene and look at it beside the reference.

- Send frame by frame quality control to a fresh context reviewer who did not build the film and fix every top priority defect before delivery and do not describe your own review process as part of the delivery.

- After any visual scheme change, recheck every narration line against the rendered frame at its timestamp and do not pass quality control by checking the script against the script or the source document alone.

- Check that every named object, place and reference in a narration line is visible in the frame at its timestamp and that every unnamed pronoun has a named referent visible on screen at that moment.

## Where the work runs

- Execution location (user 2026-11-18): non-GPU work goes local first, cutting, editing, rendering and libx264 encoding run on the local VM by default; use the Windows server only when local resources are not enough. GPU work still goes to the server.

- GPU vs CPU split (user 2026-11-19): use the GPU wherever a task can use it. GPU is the Windows server RTX 3070 Laptop 8GB. GPU: CosyVoice narration, torch 2.5.1+cu121, about 8x faster than CPU; ffmpeg encoding NVENC, about 2.4x faster; faster-whisper transcription, device cuda, about 6x faster than CPU; XTTS, LatentSync lip sync and GFPGAN face restoration where used. GPU jobs queue one at a time; confirm with the user first when someone else is using the GPU. CPU, no GPU path: PIL frame drawing, ffmpeg audio work, and stream-copy assembly. Those stay CPU and run on the local VM first. Cloud, not local GPU: image and video generation.

- CosyVoice batch script must run from the CosyVoice install directory. The cosyvoice package lives in the install directory and is only importable when the script runs from there. Copy the script to the CosyVoice directory and run it from there; keep the data paths pointing at the project directory. The .bat that launches it must cd to the CosyVoice directory first.

- SSH closing mid-batch does not kill the batch. If the SSH session closes mid-batch, the batch survives on the server and completes all chunks. Do NOT re-run the whole batch. Poll the progress log in fresh SSH sessions and resume from the manifest. The start /b detached launch does NOT work, use a synchronous call via SSH; if the session drops, poll and resume, do not restart.

- Transcription is fast when CUDA is already warm. When faster-whisper runs right after narration in the same server session, CUDA is already warm: the model loads in seconds rather than about 50 s, and each chunk transcribes in about 1 s. Batch narration and transcription together in one server session when possible.

- Model work: image and video generation run in the cloud; CosyVoice, XTTS, LatentSync, Wav2Lip and faster-whisper run on the Windows server, where they are installed.

- If server work is needed and the server connection fails, report it instead of silently falling back to local.

## Supervise delegated work instead of waiting for it

- Check every delegated agent every 5 minutes while its step runs and ask it for a progress report when it has been quiet.

- Treat 15 minutes with no new output file, log line or progress report as stuck, not as slow work.

- When a step looks stuck, check its output files and GPU use on the server directly instead of waiting for the agent to report.

- Kill a stuck agent and run the step yourself or hand it to another agent, then note what stalled so the next run does not repeat it.

- Report each finished step the moment its output exists and is verified, one step at a time, not only at the end of the batch.

## Available connectors

- Use muse.connector_search to find other connectors and muse.skill_search to find related skills.

- If nothing here fits, look on the web for a maintained API or MCP server and set it up with Custom Connectors and MCPs, or build a custom connector.

## Alternatives for better results

- Ask the user to confirm whether omitted campaigns belong in this video or in a follow up before you render the full version.

- Reuse an approved voice, map style and text style across videos in a series and change only the story, the dates and the fronts. Series narration voice: already-published videos keep their own voice. For future videos: MAI_03 at speed 95, local TTS, one voice through the whole series. The user rejected the cloned voice on 2026-12-12 as not sounding good; do not use it as the default again unless the user asks.

## Community research - 2026-11-15

- Win-Hao knowledge-video, MIT: 6-step skill, sourced research article, first screen is the question, PD/CC0 images first, beat-synced storyboard, review, render opening about 10 seconds first. Hard rules: every fact sourced, every asset licensed, no AI-drawn faces of real people, deterministic frames.

- bobobo2026 explainer-video, MIT: word-level timeline spine; 13 reusable scenes; 9-dimension rubric, any dimension below 2 out of 5 does not ship; minus 14 LUFS; sound effects anchored to words. Render cost about 3.7 seconds wall per 1 second of video. Keep content inside platform safe areas.

- wchhywizd vibe-knowledge-interactive, MIT / CC BY 4.0: Canvas 2D plus Playwright plus ffmpeg; 100 real viral samples; interactive counter-intuitive opening. Its BGM file is NOT licensed, never use it. Its samples are Bilibili, not Douyin, do not cross-compare absolute play counts.

- Vincentwei1021 video-talkcraft and anything2explainer, PolyForm Noncommercial 1.0.0, commercial use needs author prior authorisation: word-level sync, 108 motion recipe cards, 7-layer anti-slideshow camera, segment-parallel rendering, contact-sheet QA. Ideas only, do NOT copy their code or templates into a commercial video.

- ENCHIGO explainer-video, TechNomadCode remotion-video, haidrrrry claude-remotion-skill, MIT / open source: JSON storyboard batch rendering, Remotion skill packs. Yes, verify licence per repo before reuse.

- SpeedPainterOrg explainer-video: sends content to a cloud service, installer runs code straight from GitHub, requires Google sign-in. Not adopted, do not install.

- Remotion itself: free for individuals, non-profits and companies with up to 3 employees; a company licence is needed beyond that. Re-check the licence when upgrading.

- Trend notes (Nov 2026): Douyin Vibe knowledge, 186k participants, 4.38B plays (Nov 12). Style that holds attention: black canvas, restrained music, graphics that move with the knowledge point, subtitles appearing line by line, ending on one screenshot-worthy line.

## New practices adopted from this week research

- Opening: make the viewer bet first. Before stating a counter-intuitive result, pose it as a two-way choice and leave a beat for the viewer to pick a side, then reveal. Adapt to narrated video: ask the question out loud, hold the picture still for one beat, then reveal.

- Length calibration for about 5-minute episodes. A 3-5 minute Chinese explainer runs 1100-1400 characters of narration across 40-50 shots in 3-4 chapters of at least 60 s each. Target about 1400-1500 characters for a 5-minute episode. Sentences inside a paragraph are separated by about 10 frames, paragraph ends by about 30 frames, and the finished video runs 5-8 percent longer than the raw speech by design, budget the storyboard to the finished length, not the speech length.

- First-shot-first, then parallel build. Build the full skeleton with placeholders, render only the first shot group, a about 30 s pilot, or the about 10-15 s trial clip for this series, and get the user approval on the look before building the rest.

- Segment-parallel rendering. Render per shot and re-render only the changed shot plus its neighbours instead of re-rendering the whole film. Keep one shared dependency install per project instead of one per episode.

- Text-only shots must carry a line drawing. A shot that is only text gets an icon plus box plus arrow schematic as a companion picture; text never sits bare on the canvas. Every sentence must produce at least one visible change on screen.

- Camera movement is decided per video, not a default. A slow push or pull is only for videos where the user explicitly approved it, do not add a camera move to every scene. A static camera is the default and movement comes from the animated elements in the frame. A frame with no movement at all is a defect, not a style.

- Review in rounds, capped. After the machine gates pass, do one independent review round, fix P0/P1, and deliver; further rounds only on request, capped at three total. Do not loop to perfection. Fix plus re-render only the changed shots plus reassemble plus re-verify after each round. P2 minors do not block publish, record them honestly for the user final call.

- Research discipline. Write the sourced article first with more candidate points than needed, then cut anything without a reliable source and report what was cut. Offer the user the choice of how many points to cover before writing copy.

- Do not import a repo sample numbers. vibe-knowledge-interactive own README warns its sample films contain demonstrative values and disputed concepts, verify every number before it goes on screen, same as any other source.

## Explainer formula - the hook-first method

Learn the method from a reference explainer video. Learn the method only, never copy the original video, footage, caption or script.

- Hook = conclusion first. A surprising number plus an unfair same-condition comparison plus a visible speed difference, all within 3 seconds, no definition upfront.

- The opening pays off the cover. The cover earned the click with one number or question, put that same number or question in the first 3 seconds, before any setup or background.

- If the topic has no strong number contrast, open with a relatable everyday question instead. Start from an experience the viewer has had, then lead it into the concept. This is the fallback, not the default: when a surprising number exists, the number opens the video.

- Hook-first applies to the video opening, not to the Douyin title. The hook-first rule above governs the first seconds of the video. The Douyin title follows the topic-first rule in the Check text section: name the topic first, then the hook, so a viewer can tell what the video is about without opening it.

- Question-first framing. When the film itself shows the other side winning sometimes, frame the hook as the question, not the assertion.

- Chapters run guess, measure, explain. One live experiment per chapter; live counters are the evidence. Define the thing in the middle, not at the start. Close each chapter with a summary graphic; end the film with when not to use it plus an echo of the hook number.

- Layered progression: each chapter answer becomes the next chapter premise. Break complex knowledge into clear segments, one sub-question per chapter, and build the argument layer by layer: the conclusion of one segment is the starting point of the next, never a flat list of parallel points.

- Numbers are the animation. Counters tick live; the diagram is a machine with balls rolling through it and the balls speed IS the message. Time magnification / slow-motion is the core device.

- Formulas are live, not static. For tech/science videos, use formulas in the narration wherever a formula exists, do not explain the concept in words alone. The formula on screen must be a live formula: its variables change in real time with the picture. The viewer should see the formula and the reality move together, so the relationship between the formula and the physical change is felt directly, not just stated.

- Place the formula where the frame stays empty. If an area of the frame stays empty throughout the shot, put the formula panel there rather than crowding it into an already-busy band. Check the frame before placing: a formula in a busy band competes with the diagram, while the same formula in the empty area reads cleanly. The safe-area rule still applies wherever the formula goes.

- Follow the method in substance, not just the surface. The chalkboard background, red emphasis and bottom subtitles are only the surface. Every shot must have what makes the method work: a side-by-side comparison that shows the difference, a machine or apparatus whose moving parts ARE the message, live counters, and detailed assets. If a shot picture does not by itself show the conclusion, it is too simple, however correct the colors are. Check every shot against the reference frames before rendering, not after.

- Visual system (going forward, except for a space or astronomy topic, which uses 3D animation instead). Horizontal chalkboard format: black board background; diagrams and formulas drawn in white chalk in step with the narration; text (titles, hook lines, subtitles, labels) appears all at once as a whole line or sentence, never written character by character (user 2026-12-12); key numbers and words in red chalk; huge bold titles top-centre; bottom-centre subtitles, one line per sentence; elements draw themselves in one by one inside a persistent scene; hard cuts mainly at chapter changes. Horizontal 16:9. Blackboard style reference image: `assets/blackboard-style-reference.svg` in this skill folder (pure blackboard texture only: black board surface with chalk dust and smudges, no diagram lines, no text; renders in the browser on GitHub, JPG original kept locally as `assets/blackboard-style-reference.jpg`). Open and look at it before making a blackboard video and align the style to it.

- Do not use the blackboard format for a space topic by default.

- For a space or astronomy topic, use 3D animation instead of the blackboard format unless the user asks for blackboard.

- The blackboard format and the 3D flight format are separate formats inside this skill and must never conflict or cross-apply (user 2026-12-13). Blackboard rules (chalk drawing, static camera, diagrams drawn step by step, realistic chalk assets) apply only to blackboard videos; flight rules (continuous flight, real imagery, telemetry HUD, route with waypoints and look-backs) apply only to flight videos. Shared rules are only the common ones: voice, no background music, subtitles, titles, covers, upload checklist. When a rule is format-specific, it says so; if two rules seem to conflict, the format of the current video decides.

- Confirm the format in the trial before you render the full video.

- Voice. MAI_03 at speed 95 is the standing voice for tech and science videos (user 2026-12-12, replacing the cloned voice, which the user said does not sound good). Synthesize locally with the tts tool, language zh, speed 95; narration needs no GPU and no server. Strip any ID3 header from the output before ffmpeg reads it and verify PCM 16-bit mono 24 kHz. One voice through the whole video.

- Length and cadence. Keep videos short, target about 5-6 minutes. Publish days (user 2026-11-22): every video publishes only on Monday, Wednesday or Friday, at 18:00, this applies to all videos, short and long, series episodes and one-offs alike. Orientation (user 2026-11-28): new videos are horizontal (16:9), in the chalkboard format except for a space or astronomy topic, which uses 3D animation instead, this replaces the earlier short-vertical / long-horizontal split.

- Measured numbers, not cited numbers. Benchmark the claims on the same machine before writing them into the script, and replace every cited number with the measured value.

## Teach with derived formulas and a complete task map

- Derive every formula step by step from formulas the audience already learned instead of presenting a bare factor or constant on screen.

- Pair every theoretical value with the actual measured value for the same case and state both before you draw the conclusion from them.

- Give a plain language why for every conclusion and cut any conclusion that has no plain why behind it.

- Start every new topic with a small interrogative hook and cover one topic at a time in chronological order from the start of the process to its end.

- Build the teaching diagram as one complete task map that covers the whole process on a single diagram and move the camera to the relevant segment as the narration reaches it.

- Keep every on-screen formula short and simple and split a long formula into short steps instead of showing one long complex formula.

- Cut narration that repeats a point already made and keep only the first clear statement of it.

- Use real source footage at its normal speed and cut a longer original clip when you need more time instead of slowing the footage down.

## Motion, counters, subtitles and assembly - production lessons

- Ball speed: never more than about 1 ball diameter per frame. A ball moving faster strobes/teleports instead of rolling. Fix: slow the lane to about 600 px/s, 25 px/frame, at most 1 diameter, spawn every 0.5 s, add a fading motion trail. A literal large speed ratio is unwatchable at 24 fps, the ratio lives in the counter and the narration only, not in the pixel speed.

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
