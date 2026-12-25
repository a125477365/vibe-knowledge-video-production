# Vibe Knowledge Video Production

## Pick the format by topic first

This skill holds several formats for different topics. Choose by topic, open that format's detail file, and never cross-apply another format's rules. Shared rules are only voice, no background music, subtitles, titles, covers and the upload checklist.

- Physics, maths, concepts and reasoning: blackboard format, rules in the visual system below plus `blackboard-detail.md`.
- History, territory and geography over time: map and timeline format, rules in the map sections below.
- A journey through space on a route with waypoints and look-backs: 3D flight film, rules in `flight-films-detail.md`. The observable universe one-take production is a separate skill in the `observable-universe-flight/` folder of the same repository, not this skill.
- A machine, vehicle or engineered system whose value is internal structure and working process: teardown 3D animation, declared and deliberately not photo-real, rules in `teardown-3d-detail.md`.
- A real event such as a launch or recovery explained from real video: real footage main line with formula and data overlays, rules in the real-event section below.

When a topic could fit two formats, propose both with the trade-off and let the user choose at trial approval; do not default to the hardest realism route.

## Learn the method before you build

- Make no video without the user's explicit approval first (user 2026-12-24): do not start, remake, fix or continue any video on your own initiative, including a fix version for a known flaw. Approval covers only the video, version and action the user named. Silence, approval of an earlier version, a known flaw, an approaching publish slot and a proactive or scheduled look none of them authorize building. Propose the idea or the fix first and wait for the user to agree. A version already made without approval stays frozen, unpublished and unedited, until the user says what to do with it.

- Verify every named tutorial or reference source before you render anything longer than a trial and list what you took from each source.

- Read every file the user attaches before you choose a topic, a format or a script.

- When the user supplies attachments, take the topic and the format from those attachments and do not choose a different topic from a trending chart or from your own idea.

- If an attachment will not open, say so and ask the user what it holds before you build anything from it.

- Build only a short trial of about 10 seconds first when the method is new and show it to the user to confirm the format before you render the full video and mark any early render as a draft.

- Build a word level timeline from the finished narration and derive every subtitle, graphic, arc, circle and sound cue from those word timestamps instead of hand typed seconds.

- Write a shotbook and one theme object before you build and list unfinished or uncollected footage so a shot with no real footage must justify itself in writing.

- Render one complete sample shot with audio and build the rest only after the user confirms that sample and check the licence of any community method before commercial use.

## Approve the script and storyboard first

- Draft the narration and the map storyboard and send them for user approval before you render the full video.

- Cover a systematic topic per video, such as mechanics, and cover all of its knowledge; keep each blackboard or map video around 5 to 6 minutes, while a flight film runs as long as its complete route and narration need. When one topic holds too much for one video, split it into several episodes, but each episode must be complete on its own: never split one piece of content across two episodes.

- Keep narration in Chinese when the user asked for Chinese narration and keep one voice through the whole video unless the user approved a change and set length by story completeness.

- Guide the audience through the reasoning, never drop them into a concept, test or conclusion without its context (user 2026-12-25). Before every new idea, say in plain words why we are looking at it, how it connects to what came before, and what question to listen with; give the reason for a method before using it, for example why changing the situation distinguishes memorised answers from real understanding. Write narration the way a person explains to a friend: concrete example first, conclusion after, no AI-sounding parallel summaries or stacked abstract nouns. Audit every chapter opening for this before recording.

- Keep narration to verifiable time, place, parties, movements and outcomes and leave out political evaluation.

- Give each shot one idea and one concrete visual metaphor and keep at most three subject groups on screen and rotate compositions so consecutive shots do not repeat the same framing.

## Format and voice

- Visual system (going forward, except for a space or astronomy topic, which uses 3D animation instead, and except for a real-event film built from real footage, which follows the real-event footage section below). Horizontal chalkboard format: black board background; diagrams and formulas drawn in white chalk in step with the narration; text (titles, hook lines, subtitles, labels) appears all at once as a whole line or sentence, never written character by character (user 2026-12-12); key numbers and words in red chalk; huge bold titles top-centre; bottom-centre subtitles, one line per spoken clause; elements draw themselves in one by one inside a persistent scene; hard cuts mainly at chapter changes. Horizontal 16:9 (orientation user 2026-11-28, replacing the earlier short-vertical and long-horizontal split). Blackboard style reference image: `assets/blackboard-style-reference.jpg` in this skill folder (same image in the GitHub repo as `assets/blackboard-style-reference.svg`, which renders in the browser). It is the pure background texture only, black board surface with chalk dust and smudges, no diagram lines and no text (user 2026-12-24). It is not a cover and not a finished frame, so never show a cover or a frame with diagrams in its place when the user asks for the style image. Open and look at it before making a blackboard video and align the style to it.

- The blackboard format and the 3D flight format are separate formats inside this skill and must never conflict or cross-apply (user 2026-12-13). Blackboard rules (chalk drawing, static camera, diagrams drawn step by step, realistic chalk assets) apply only to blackboard videos; flight rules (continuous flight, real imagery, telemetry HUD, route with waypoints and look-backs) apply only to flight videos. Shared rules are only the common ones: voice, no background music, subtitles, titles, covers, upload checklist. For a flight film, open `flight-films-detail.md` before designing the route and follow it instead of the blackboard shot rules.

- A third format, machine-teardown 3D animation (adopted 2026-12-26), covers machines and engineered systems explained by cutaway model, colour-coded fluids, exact annotation overlay and a full working sequence, declared as 3D animation and deliberately not photo-real. It is separate from blackboard and flight and their rules do not cross-apply; it does not replace real-event footage when the user asks for that, and choosing it over realism is the user's per-film decision at trial approval. Open `teardown-3d-detail.md` before designing such a film.

- Voice. MAI_03 at speed 95 is the standing voice for tech and science videos (user 2026-12-12, replacing the cloned voice, which the user said does not sound good). Synthesize locally with the tts tool, language zh, speed 95; narration needs no GPU and no server. Strip any ID3 header from the output before ffmpeg reads it and verify PCM 16-bit mono 24 kHz. One voice through the whole video.

- Cadence. Publish days (user 2026-11-22): every video publishes only on Monday, Wednesday or Friday, at 18:00, this applies to all videos, short and long, series episodes and one-offs alike.

## Keep this skill separate when updating it

- Identify a skill by name, title and path before downloading, updating, installing or pushing it. This skill and the observable universe flight skill are different skills in the same repository: the root `SKILL.md` is this skill, `observable-universe-flight/SKILL.md` is the universe flight skill. Never update one with the other or merge their rules. Before pushing, inventory the installed local folder, any staging folder and the remote, report any divergence to the user in the same message, and push one authoritative structure whole instead of patching each divergent copy. Full procedure in `skill-maintenance-detail.md` in this skill folder. Open it with `muse.read` before any skill download, update or push.

## Real-event footage, realism and scale anchors

- When the user asks for a real-event explainer from real video, such as a launch or recovery, play the source video at normal speed as the main line and put formulas, data, speed comparisons and force arrows on or beside the real frame. Do not replace the real footage with AI-generated video or a self-built 3D orbit unless the user explicitly asks for that technique for this film and approves a trial still or clip first (user 2026-12-23, after first approving an AI orbit and then revoking it).

- Treat approval of AI-generated or 3D orbit shots as approval for that film only, and treat it as revocable. When the user cancels that technique, stop generating at once, cancel any scheduled retry or regeneration job for it, re-cut from source footage only, rewrite and re-record narration lines that mention pausing or orbiting, and update the publishing declaration to match what is actually in the film.

- When the user asks for real 3D or a real-world picture, the standard is photo-real, not game level and not clean animation. A procedural model, a PBR render or a ray-traced render with invented surfaces does not pass just because the renderer or the GPU is stronger. Asset quality decides the result, including the model, its textures, the ground, the horizon and background structures, not the subject alone.

- Gate every realism upgrade on one still frame before rendering a full segment. Put the still beside the real freeze frame and beside the previous best version. Render the full segment only when the still is clearly more real than both. If it is worse than the previous version, stop that render, say plainly that it is worse, and change the asset or the route instead of finishing the segment or presenting the worse still as progress.

- Check formula and force overlays on moving real footage at the start, middle and end of each long segment. A static arrow over a moving vehicle drifts out of place. Re-anchor it with keyframes, shorten the segment, or label it as schematic, and disclose any remaining drift instead of claiming the overlay tracks the vehicle.

- Choose scale anchors whose own size is fixed and familiar, such as a named landmark with a known height. Do not use an anchor whose unit size varies, such as a number of building floors when each floor height is unknown, because the audience has no ruler for it (user 2026-12-23).

- Draw a comparison object recognisably and at true proportion, and make the dimension in the picture match the arithmetic in the narration. Stacking objects by their length means orienting that length along the stack. A flat stack uses height instead and gives a different total. A counter or a row of abstract bars is not a visual comparison when the user asked for the object itself in the animation.

- Verify any enlarged inset of a comparison object separately for aspect ratio and recognisability. If the object cannot be drawn recognisably at the right proportion, delete that comparison and use a fixed landmark or another anchor the user picks. Do not keep a distorted or unrecognisable object in the frame to preserve the number.

- When the user cancels or replaces an anchor, remove it from the trial, the script, the narration and every chapter, not only from the trial clip. When the user sends rapid successive corrections, the latest one supersedes the earlier ones, so stop or merge intermediate renders and send only the latest version.

- Borrow the AI short-drama pipeline where it helps a science film, without changing the format (analysed 2026-12-25): lock every recurring figure or realistic asset with one approved reference image fed to every generated shot, generate voice and lips in one pass for any on-screen speaking character instead of pasting lips onto separate speech, keep generated realistic inserts to a few seconds and hard-cut on sentence boundaries before drift shows, and keep hands gripping objects, readable in-picture text and precise mechanisms out of the generated layer, with every word, number and formula as exact code-drawn overlay. The blackboard format, MAI_03 narration, no background music and real-footage-first for real events are unchanged. Full rules in `production-lessons-detail.md`, section "Borrowed from AI short-drama production".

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

- Before presenting a title or script, re-read every modifier as a viewer who has never seen the term. Replace technical or awkward wording with plainer wording, and give every noun in a title its owner and context: whose it is, around what, of what. If the answer is not in the title, add it.

- Synthesize narration in as few calls as you can while keeping each call reliable and keep one voice and one speed and add short crossfades between segments.

- Measure silence and flag any gap longer than 1.2 seconds and check that no segment is truncated and anchor every sound effect to its naming word.

- No background music (user 2026-12-13): narration only, no music bed, no sine pad, no ambient drone under the voice. The user heard the pad and rejected it. Keep narration pauses short so the film never feels dead, but do not fill them with music.

- Audio finishing, chapter scoring and frame quality-control detail lives in `production-lessons-detail.md` in this skill folder. Open it with `muse.read` before mixing audio or scoring chapters.

## Check text and publish only after approval

- Put no black background behind on screen text and use no punctuation in subtitles unless the user asked for it and keep labels inset from the frame edge by at least 140 pixels.

- Safe area: keep every on-screen element inside x 140 to 940 on a 1080-wide frame. All text, formulas, counters, gauges, panels, labels and markers must stay within 140 px of both side edges. Nothing important below y 1650. Verify by measuring the pixel bounds of every element in a sample frame from each shot, do not eyeball it.

- Send the finished video for user review and publish only after the user approves it and report only what you verified by measurement and what remains unverified.

- Self-accept before presenting (agent-handbook, adopted by the user 2026-12-20): check the picture frame by frame, check speech timing and subtitles against word level timestamps, and listen through the whole film for abnormal sound where playback is available. Where it is not, measure the audio and check the transcript instead and say plainly that you did not hear it. Never claim a check you did not do, and reject a film that fails instead of presenting it. If the first frame fails, redo the still frame first, do not rescue a film by stretching or blurring it. Read this skill and the detail file for the format in full before writing a script, then check the script against them item by item.

- Publish through the Douyin checklist in `publishing-detail.md` in this skill folder. Open it with `muse.read` before any upload, cover, topic, chapter, collection or scheduling step.

- Sample two frames 0.8 seconds apart in each shot and fix any shot with no pixel change. Do not add a camera push or pull to every shot, a slow push is only for videos where the user explicitly approved it, not a default; on the blackboard a static camera is the default and movement comes from the animated elements in the frame, while flight films follow the flight detail file.

- Give every shot a carrying image from its opening to its first cue and move any cue that would land inside the last 0.7 seconds of a shot.

- Show each graphic element on its naming word 0.1 to 0.2 seconds early and keep it fully invisible before that word and ease entrances with a spring and stagger them by 3 to 6 frames and make exits faster than entrances.

- Use real footage or a real photo for every real object and use code only for exact annotation such as subtitle, magnifier ring, leader line, chalk arc, map circle, counter and title card. On the blackboard, a real object such as the Earth uses a realistic chalk asset (autocrop plus screen blend onto the board), large and clearly visible as the shot subject; never substitute an abstract code-drawn polygon for it, the user rejected that on 2026-12-12 because the Earth was not recognisable. Extract frames and check the object reads clearly before delivery.

## Where the work runs

- Execution location (user 2026-11-18): non-GPU work goes local first, cutting, editing, rendering and libx264 encoding run on the local VM by default; use the Windows server only when local resources are not enough. GPU work still goes to the server.

- If server work is needed and the server connection fails, report it instead of silently falling back to local. GPU and CPU split, batch, transcription and model-location detail lives in `production-lessons-detail.md` in this skill folder. Open it with `muse.read` before routing work to the server.

- Verify the server connection before delegating a render, not in the middle of it. A fresh agent session may look for the SSH identity in a different home directory than the one that worked before, so specify the identity file explicitly, go through the router jump, and confirm the GPU state and the project assets on the server before the render starts. A connection failure found after the user has approved the route wastes the approval and the wait.

## Supervise delegated work instead of waiting for it

- Check every delegated agent every 5 minutes while its step runs. When the user sets a reporting cadence, set a real scheduled watch at that cadence and report verified state each time, what is done, running and remaining, and the exact next step. Do not make the user ask why it is taking so long.

- Treat 15 minutes with no new output file, log line or progress report as stuck, not as slow work.

- Before delegating a long recording or render, write down the last progress evidence and next check time, and set an actual scheduled watch when the turn may end first. A promise to keep an eye on it is not a watch. Each check reads output size and modification time or process state directly, and one named agent recovers a stuck step. When the user asks for shutdown after completion, verify no desktop or GPU task remains, then shut down or report the exact blocker and alternative in the same message. Never claim either without evidence.

- When a step looks stuck, check its output files and GPU use on the server directly instead of waiting for the agent to report.

- Kill a stuck agent and run the step yourself or hand it to another agent, then note what stalled so the next run does not repeat it.

- Report each finished step the moment its output exists and is verified, one step at a time, not only at the end of the batch.

- For a long render on the user machine, estimate the total time from one still frame net render time, excluding startup and shader compile time, and report frames done out of the total at each check even when no segment has finished. Still-frame iteration counts as work that needs reporting. The user should never have to ask whether it is done yet. Stop the render promptly when its still frame fails the realism gate or the user changes route, verify the GPU is idle afterwards, and do not let a rejected version render to completion in the background.

## Available connectors

- Use muse.connector_search to find other connectors and muse.skill_search to find related skills.

- If nothing here fits, look on the web for a maintained API or MCP server and set it up with Custom Connectors and MCPs, or build a custom connector.

## Alternatives for better results

- Ask whether omitted campaigns belong in this video or a follow up before rendering it.

- Reuse an approved map and text style across a series, changing only story, dates and frames.

## Reference detail files

- `flight-films-detail.md`: trajectory, planet-pass, one-take, HUD, recording and per-shot audit rules. Open with `muse.read` before designing or recording any journey or flight film.

- `publishing-detail.md`: Douyin title, cover, topic, chapter, collection, upload and scheduling rules. Open before any upload or publish step.

- `research-and-formula-detail.md`: community research, adopted practices and explainer formula. Open when choosing a method or structuring an explainer.

- `production-lessons-detail.md`: motion, subtitle, assembly, encoding, audio finishing, chapter quality control and GPU or CPU routing. Open before rendering, subtitling, assembling, mixing audio or routing work to the server.

- `skill-maintenance-detail.md`: identity, divergence and push read-back. Open before updating this skill.

- `blackboard-detail.md`: causal-chain narration, plain-word terms, evidence grades, one-condition-at-a-time ordering, three visual layers and chalk texture, merged 2026-12-25 from the former `blackboard-explainer/` skill in this repository, which no longer exists as a separate skill. Open before writing a blackboard script or rendering a blackboard film. This repository holds two skills only: this one at the root, and the observable universe flight skill in its own folder.

- `teardown-3d-detail.md`: machine-teardown 3D animation format, cutaway model from published dimensions, colour-coded fluids, annotation layer, dismantle-then-run structure, adopted 2026-12-26. Open before designing a machine, vehicle or engineered-system explainer.
