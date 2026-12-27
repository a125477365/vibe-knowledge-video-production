# Research and Formula Detail

> 总入口 `master-skill/SKILL.md`：先读它按题材路由，再全文读 `narration-writing/`（共用解说，宇宙意义范本标准），然后读本文件。本文件只管本格式，不复述解说条文。

> 解说规则共用 `narration-writing/`（通用解说 skill，所有格式共用，范本为宇宙意义视频解说稿）：解说句子怎么写以它为准，本文件只管本格式的画面与制作，不复述解说条文；冲突时以 `narration-writing/` 为准。

## Community research - 2026-11-15

- Win-Hao knowledge-video, MIT: 6-step skill, sourced research article, first screen is the question, PD/CC0 images first, beat-synced storyboard, review, render opening about 10 seconds first. Hard rules: every fact sourced, every asset licensed, no AI-drawn faces of real people, deterministic frames.

- bobobo2026 explainer-video, MIT: word-level timeline spine; 13 reusable scenes; 9-dimension rubric, any dimension below 2 out of 5 does not ship; minus 14 LUFS; sound effects anchored to words. Render cost about 3.7 seconds wall per 1 second of video. Keep content inside platform safe areas.

- wchhywizd vibe-knowledge-interactive, MIT / CC BY 4.0: Canvas 2D plus Playwright plus ffmpeg; 100 real viral samples; interactive counter-intuitive opening. Its BGM file is NOT licensed, never use it. Its samples are Bilibili, not Douyin, do not cross-compare absolute play counts.

- Vincentwei1021 video-talkcraft and anything2explainer, PolyForm Noncommercial 1.0.0, commercial use needs author prior authorisation: word-level sync, 108 motion recipe cards, 7-layer anti-sludge camera, segment-parallel rendering, contact-sheet QA. Ideas only, do NOT copy their code or templates into a commercial video.

- ENCHIGO explainer-video, TechNomadCode remotion-video, haidrrrry claude-remotion-skill, MIT / open source: JSON storyboard batch rendering, Remotion skill packs. Yes, verify licence per repo before reuse.

- SpeedPainterOrg explainer-video: sends content to a cloud service, installer runs code straight from GitHub, requires Google sign-in. Not adopted, do not install.

- Remotion itself: free for individuals, non-profits and companies with up to 3 employees; a company licence is needed beyond that. Re-check the licence when upgrading.

- Trend notes (Nov 2026): Douyin Vibe knowledge, 186k participants, 4.38B plays (Nov 12). Style that holds attention: black canvas, restrained music, graphics that shake with the knowledge point, subtitles appearing line by line, ending on one screenshot-worthy line.

## New practices adopted from this week research

- Opening: make the viewer bet first. Before stating a counter-intuitive result, pose it as a two-way choice and leave a beat for the viewer to pick a side, then reveal. Adapt to narrated video: ask the question out loud, hold the picture still for one beat, then reveal.

- Length calibration by completeness, not a fixed minute count: estimate narration characters from target duration at roughly 4.5-5 Chinese characters per second, and size chapters and shots to the argument. The numbers in any worked example are that episode only, not a general target. Sentences inside a paragraph are separated by about 10 frames, paragraph ends by about 30 frames, and the finished video runs 5-8 percent longer than the raw speech by design, budget the storyboard to the finished length, not the speech length.

- First-shot-first, then parallel build. Build the full skeleton with placeholders, render only the first shot group, a about 30 s pilot, or the about 10-15 s trial clip for this series, and get the user approval on the look before building the rest.

- Segment-parallel rendering. Render per shot and re-render only the changed shot plus its neighbours instead of re-rendering the whole film. Keep one shared dependency install per project instead of one per episode.

- Text-only shots must carry a line drawing. A shot that is only text gets a box plus arrow schematic as a companion picture; text never sits bare on the canvas, and a schematic never substitutes for a real subject, which uses a realistic asset. Every sentence must produce at least one visible change on screen.

- Review in rounds, capped. After the machine gates pass, do one independent review round, fix P0/P1, and deliver; further rounds only on request, capped at three total. Do not loop to perfection. Fix plus re-render only the changed shots plus reassemble plus re-verify after each round. P2 minors do not block publish, record them honestly for the user final call.

- Research discipline. Write the sourced article first with more candidate points than needed, then cut anything without a reliable source and report what was cut. Offer the user the choice of how many points to cover before writing copy.

- Do not import a repo sample numbers. vibe-knowledge-interactive own README warns its sample films contain demonstrative values and disputed concepts, verify every number before it goes on screen, same as any other source.

## Hooks, theme and series narration: see `narration-writing/`

Hook, first-sentence, theme, series-continuity and script-first narration rules are shared rules in `narration-writing/` and are not restated here. What stays in this file is the research and formula layer: sourced numbers, live formulas whose variables move with the picture, and measured-not-cited values.

- Formulas are live, not static. For tech/science videos, use formulas in the narration wherever a formula exists, do not explain the concept in words alone. The formula on screen must be a live formula: its variables change in real time with the picture. The viewer should see the formula and the reality move together, so the relationship between the formula and the physical change is felt directly, not just stated.
- Place the formula where the frame stays empty. If an area of the frame stays empty throughout the shot, put the formula panel there rather than crowding it into an already-busy band. Check the frame before placing: a formula in a busy band competes with the diagram, while the same formula in the empty area reads cleanly. The safe-area rule still applies wherever the formula goes.
- Numbers are the animation. Counters tick live; the diagram is a machine with balls rolling through it and the balls speed IS the message. Time magnification / slow-motion is the core device.
- Follow the method in substance, not just the surface. The chalkboard background, red emphasis and bottom subtitles are only the surface. Every shot must have what makes the method work: a side-by-side comparison that shows the difference, a machine or apparatus whose moving parts ARE the message, live counters, and detailed assets. If a shot picture does not by itself show the conclusion, it is too simple, however correct the colors are. Check every shot against the reference frames before rendering, not after.
- Measured numbers, not cited numbers. Benchmark the claims on the same machine before writing them into the script, and replace every cited number with the measured value.

## Teach with derived formulas and a complete task map

- Derive every formula step by step from formulas the audience already learned instead of presenting a bare factor or constant on screen.

- Pair every theoretical value with the actual measured value for the same case and state both before you draw the conclusion from them.

- Build the teaching diagram as one complete task map that covers the whole process on a single diagram and move the camera to the relevant segment as the narration reaches it.

- Keep every on-screen formula short and simple and split a long formula into short steps instead of showing one long complex formula.


- Use real source footage at its normal speed and cut a longer original clip when you need more time instead of slowing the footage down.

## Theme, series hooks and script first: see `narration-writing/`

Theme restatement, shared series hook pattern, continuous episodes, completeness over target duration, and long/short scripts delivered separately before rendering are narration rules in `narration-writing/`; not restated here.
