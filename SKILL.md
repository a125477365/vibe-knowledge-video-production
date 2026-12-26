# Vibe Knowledge Video Production

> 解说规则以通用解说 skill `narration-writing/` 为准；本文件钩子、证据等旧说法与之冲突时，以 `narration-writing` 为准。

## Pick the format by topic first

This skill holds several formats for different topics. Choose by topic, open that format's detail file, and never cross-apply another format's rules. Shared rules are only voice, no background music, subtitles, titles, covers and the upload checklist.

- Physics, maths, concepts and reasoning: blackboard format, rules in the visual system below plus `blackboard-detail.md`.
- History, territory and geography over time: map and timeline format, rules in `production-lessons-detail.md`, section "Map and timeline checks".
- A journey through space on a route with waypoints and look-backs: 3D flight film, rules in `flight-films-detail.md`. The observable universe one-take production is a separate skill in the `observable-universe-flight/` folder of the same repository, not this skill.
- A machine, vehicle or engineered system whose value is internal structure and working process: teardown 3D animation, declared and deliberately not photo-real, rules in `teardown-3d-detail.md`.
- A real event such as a launch or recovery explained from real video: real footage main line with formula and data overlays, rules in `real-event-detail.md`.

When a topic could fit two formats, propose both with the trade-off and let the user choose at trial approval; do not default to the hardest realism route.

## Learn the method before you build

- Make no video without the user's explicit approval first (user 2026-12-24): do not start, remake, fix or continue any video on your own initiative, including a fix version for a known flaw. Approval covers only the video, version and action the user named. Silence, approval of an earlier version, a known flaw, an approaching publish slot and a proactive or scheduled look none of them authorize building. Propose the idea or the fix first and wait for the user to agree. Being told to choose between methods or routes yourself is a choice of method, not approval to make a sample or trial film (user 2026-12-25, after a sample was started on that reading): choose, write the choice into the skill or proposal, and still wait for approval before building anything. A version already made without approval stays frozen, unpublished and unedited, until the user says what to do with it.

- Verify every named tutorial or reference source before you render anything longer than a trial and list what you took from each source.

- Read every file the user attaches before you choose a topic, a format or a script, and take the topic and format from those attachments, never from a trending chart or your own idea. If an attachment will not open, say so and ask the user what it holds before building anything from it.

- When the method is new, build only a short trial of about 10 seconds, or one complete sample shot with audio, mark it a draft, and render the full video only after the user confirms it. Check the licence of any community method before commercial use.

- Build a word level timeline from the finished narration and derive every subtitle, graphic, arc, circle and sound cue from those word timestamps instead of hand typed seconds.

- Write a shotbook and one theme object before you build and list unfinished or uncollected footage so a shot with no real footage must justify itself in writing.

## Approve the script and storyboard first

- Draft the narration and the map storyboard and send them for user approval before you render the full video. When long and short versions are both planned, send the long script and the short scripts separately, before rendering either, so the user can get outside opinions on them (user 2026-12-25); never render first and hand over scripts afterwards, and when the user says scripts first, stop rendering work and deliver the scripts.

- Restate the user's theme and intent in one sentence before writing, and keep that theme running through the whole film and every episode (user 2026-12-25). Several angles on the theme are welcome, but examples and tests serve the theme and never turn the film into a set of exam questions or drift to a neighbouring topic. Audit the hook, every chapter and the close against that sentence before recording. Full series rules in `research-and-formula-detail.md`, section "Theme, series hooks and script first". Open it before writing a series or a long-plus-short set.

- Cover a systematic topic per video, such as mechanics, and cover all of its knowledge; keep each blackboard or map video around 5 to 6 minutes, while a flight film runs as long as its complete route and narration need. When one topic holds too much for one video, split it into several episodes, but each episode must finish its own knowledge points: never leave a point half said across two episodes. A user-approved same-theme series is continuous by design, each episode handing its open question to the next and only the final episode assembling the complete answer, which is a hand-off of the theme question, not a split knowledge point.

- Keep narration in Chinese when the user asked for Chinese narration and keep one voice through the whole video unless the user approved a change and set length by story completeness.

- Guide the audience through the reasoning, never drop them into a concept, test or conclusion without its context (user 2026-12-25). Before every new idea, say in plain words why we are looking at it, how it connects to what came before, and what question to listen with; give the reason for a method before using it, for example why changing the situation distinguishes memorised answers from real understanding. Write narration the way a person explains to a friend: concrete example first, conclusion after, no AI-sounding parallel summaries or stacked abstract nouns. Audit every chapter opening for this before recording.

- Keep narration to verifiable time, place, parties, movements and outcomes and leave out political evaluation.

- Give each shot one idea and one concrete visual metaphor and keep at most three subject groups on screen and rotate compositions so consecutive shots do not repeat the same framing.

## Format and voice

- Visual system (going forward, except for a space or astronomy topic, which uses 3D animation instead, and except for a real-event film built from real footage, which follows `real-event-detail.md`). Horizontal chalkboard format: black board background; diagrams and formulas drawn in white chalk in step with the narration; text (titles, hook lines, subtitles, labels) appears all at once as a whole line or sentence, never written character by character (user 2026-12-12); key numbers and words in red chalk; huge bold titles top-centre; bottom-centre subtitles, one line per spoken clause; elements draw themselves in one by one inside a persistent scene; hard cuts mainly at chapter changes. Horizontal 16:9 (orientation user 2026-11-28, replacing the earlier short-vertical and long-horizontal split). Blackboard style reference image: `assets/blackboard-style-reference.jpg` in this skill folder (same image in the GitHub repo as `assets/blackboard-style-reference.svg`, which renders in the browser). It is the pure background texture only, black board surface with chalk dust and smudges, no diagram lines and no text (user 2026-12-24). It is not a cover and not a finished frame, so never show a cover or a frame with diagrams in its place when the user asks for the style image. Open and look at it before making a blackboard video and align the style to it.

- Formats never cross-apply (user 2026-12-13): blackboard rules only on blackboard videos, flight rules only on flight videos, and likewise teardown and real-event. For a flight film, open `flight-films-detail.md` before designing the route.

- Machine-teardown 3D is a separate format from blackboard and flight, with no cross-applied rules, and choosing it over realism is the user's per-film decision at trial approval. Open `teardown-3d-detail.md` before designing such a film.

- Voice. MAI_03 at speed 95 is the standing voice for tech and science videos (user 2026-12-12, replacing the cloned voice, which the user said does not sound good). Synthesize locally with the tts tool, language zh, speed 95; narration needs no GPU and no server. Strip any ID3 header from the output before ffmpeg reads it and verify PCM 16-bit mono 24 kHz. One voice through the whole video.

- Cadence (user 2026-11-22): every video publishes only on Monday, Wednesday or Friday at 18:00, short and long, series and one-off alike.

## Keep this skill separate when updating it

- Identify a skill by name, title and path before downloading, updating, installing or pushing it. This skill and the observable universe flight skill are different skills in the same repository: the root `SKILL.md` is this skill, `observable-universe-flight/SKILL.md` is the universe flight skill. Never update one with the other or merge their rules. Before pushing, inventory the installed local folder, any staging folder and the remote, report any divergence to the user in the same message, and push one authoritative structure whole instead of patching each divergent copy. Full procedure in `skill-maintenance-detail.md` in this skill folder. Open it with `muse.read` before any skill download, update or push.

## Real-event footage, realism and scale anchors

- A real-event explainer plays the source video at normal speed as the main line, with formulas, data and force arrows on or beside the real frame. AI-generated video or a self-built 3D orbit replaces real footage only when the user explicitly asks for that technique for this film and approves a trial first, and that approval is per film and revocable: on cancellation, stop generating and cancel scheduled retries at once. Realism is photo-real, gated on a still beside the real frame and the previous best version before any full segment renders. Scale anchors have a fixed familiar size and are drawn recognisably at true proportion, or the comparison is deleted. Full rules in `real-event-detail.md`. Open it with `muse.read` before designing, rendering or checking such a film. Borrowed AI short-drama pipeline rules are in `production-lessons-detail.md`.

## Check the map across the whole film

- For a map film, clip fronts and arrows to the landmass they describe, check every border segment and the forward timeline against a reference, and when the user points out one map error, self-check every analogous segment across the whole film before reporting the fix. Full checks in `production-lessons-detail.md`, section "Map and timeline checks". Open it before drawing or checking a map film.

## Measure the audio instead of claiming to hear it

- Never claim you heard the audio when you only checked files or waveforms and do not treat pitch, waveform or recognition as proof of correct tone.

- Write every number and decimal in the narration out in Chinese characters, not digits, as the TTS misreads digits and decimals. On-screen text stays as digits for readability; only the TTS input uses Chinese characters.

- Give every technical number a plain anchor the audience can feel, never drop a bare number or unit and assume everyone knows it. Lead with the plain concept or term, then the number, then one familiar comparison that makes the magnitude concrete. Choose the comparison that fits that specific number and context, it is a judgement call each time, not a fixed sentence to reuse. Apply this awareness to every number in every episode, not just the one the user pointed at.

- No background music (user 2026-12-13): narration only, no music bed, no sine pad, no ambient drone under the voice. The user heard the pad and rejected it. Keep narration pauses short so the film never feels dead, but do not fill them with music.

- Synthesis, wording, audio finishing, chapter scoring and frame quality-control detail lives in `production-lessons-detail.md`. Open it with `muse.read` before synthesizing narration, mixing audio or scoring chapters.

## Check text and publish only after approval

- Put no black background behind on-screen text and use no punctuation in subtitles unless the user asked for it. Safe area: every on-screen element stays inside x 140 to 940 on a 1080-wide frame, nothing important below y 1650. Verify by measuring pixel bounds in a sample frame from each shot, do not eyeball it.

- Send the finished video for user review and publish only after the user approves it and report only what you verified by measurement and what remains unverified. Every distinct version is shown before it is submitted, including a translated or other-platform version of an approved film (user 2026-12-25, when English shorts were already being submitted unseen): approval of one language or platform version, and a blanket instruction to submit everything, do not waive showing the finished versions first unless the user explicitly waives it for those versions.

- Self-accept before presenting (agent-handbook, adopted by the user 2026-12-20): check the picture frame by frame, check speech timing and subtitles against word level timestamps, and listen through the whole film for abnormal sound where playback is available. Where it is not, measure the audio and check the transcript instead and say plainly that you did not hear it. Never claim a check you did not do, and reject a film that fails instead of presenting it. If the first frame fails, redo the still frame first, do not rescue a film by stretching or blurring it. Read this skill and the detail file for the format in full before writing a script, then check the script against them item by item.

- Publish through the Douyin checklist in `publishing-detail.md`. Open it with `muse.read` before any upload, cover, topic, chapter, collection or scheduling step. Motion and cue-timing detail is in `production-lessons-detail.md`; open it before animating shots. No camera push by default: a slow push is only for a video where the user explicitly approved it, and on the blackboard movement comes from the animated elements.

- Use real footage or a real photo for every real object and use code only for exact annotation such as subtitle, magnifier ring, leader line, chalk arc, map circle, counter and title card. On the blackboard, a real object such as the Earth uses a realistic chalk asset (autocrop plus screen blend onto the board), large and clearly visible as the shot subject; never substitute an abstract code-drawn polygon for it, the user rejected that on 2026-12-12 because the Earth was not recognisable. Extract frames and check the object reads clearly before delivery.

## Where the work runs

- Execution location (user 2026-11-18): non-GPU work goes local first, cutting, editing, rendering and libx264 encoding run on the local VM by default; use the Windows server only when local resources are not enough. GPU work still goes to the server.

- If server work is needed and the server connection fails, report it instead of silently falling back to local. GPU and CPU split, batch, transcription and model-location detail lives in `production-lessons-detail.md` in this skill folder. Open it with `muse.read` before routing work to the server.

- When a connection to the user's own equipment fails, check your own configuration first and retry a few times before asking the user to change anything: proxy route versus direct route, the identity file actually offered, and stale saved configuration can each break a connection whose password and key never changed (2026-12-25, when a proxy resetting the channel was misreported as a changed password and the user was asked to add a key). Never claim a password or key changed without evidence from the equipment itself, and explain the mechanism you verified, not a guess. Verify the server connection before delegating a render, not in the middle of it. A fresh agent session may look for the SSH identity in a different home directory than the one that worked before, so specify the identity file explicitly, go through the router jump, and confirm the GPU state and the project assets on the server before the render starts. A connection failure found after the user has approved the route wastes the approval and the wait.

## Supervise delegated work instead of waiting for it

- Check every delegated agent every 5 minutes while its step runs. For a long upload or any long wait, report progress to the user at least once an hour without being asked, with what is done, what it is waiting on and what remains (user 2026-12-25). When the user sets a reporting cadence, set a real scheduled watch at that cadence and report verified state each time, what is done, running and remaining, and the exact next step. Do not make the user ask why it is taking so long.

- Treat 15 minutes with no new output file, log line or progress report as stuck, not as slow work.

- When a step looks stuck, check its output files and GPU use on the server directly instead of waiting for the agent to report.

- Kill a stuck agent and run the step yourself or hand it to another agent, then note what stalled so the next run does not repeat it.

- Report each finished step the moment its output exists and is verified, one step at a time, not only at the end of the batch. Watch-setting, shutdown and long-render estimation detail is in `production-lessons-detail.md`, section "Supervision detail". Open it before delegating a long recording or render.

## Available connectors

- Use muse.connector_search to find other connectors and muse.skill_search to find related skills.

- If nothing here fits, look on the web for a maintained API or MCP server and set it up with Custom Connectors and MCPs, or build a custom connector.

## Alternatives for better results

- Ask whether omitted campaigns belong in this video or a follow up before rendering it.

- Reuse an approved map and text style across a series, changing only story, dates and frames.

## Reference detail files

- `flight-films-detail.md`: trajectory, planet-pass, one-take, HUD, recording and per-shot audit rules. Open with `muse.read` before designing or recording any journey or flight film.

- `publishing-detail.md`: Douyin title, cover, topic, chapter, collection, upload and scheduling rules. Open before any upload or publish step.

- `research-and-formula-detail.md`: community research, adopted practices, explainer formula, and theme, series hooks and script-first rules. Open when choosing a method, structuring an explainer, or writing a series or long-plus-short set.

- `real-event-detail.md`: real-footage main line, revocable AI or 3D orbit approval, photo-real still gate, overlay drift and scale anchors. Open before designing, rendering or checking a real-event film or scale comparison.

- `production-lessons-detail.md`: motion and cue timing, subtitles, assembly, encoding, narration synthesis and wording checks, audio finishing, chapter quality control, map and timeline checks, supervision detail, borrowed AI short-drama pipeline and GPU or CPU routing. Open before rendering, subtitling, assembling, synthesizing or mixing audio, drawing a map, delegating long work or routing work to the server.

- `skill-maintenance-detail.md`: identity, divergence and push read-back. Open before updating this skill.

- `blackboard-detail.md`: causal-chain narration, plain-word terms, evidence grades, ordering, visual layers and chalk texture. Open before writing a blackboard script or rendering a blackboard film. This repository holds two skills only: this one at the root, and the observable universe flight skill in its own folder.

- `teardown-3d-detail.md`: machine-teardown 3D animation format, cutaway model from published dimensions, colour-coded fluids, annotation layer, dismantle-then-run structure, adopted 2026-12-26. Open before designing a machine, vehicle or engineered-system explainer.
