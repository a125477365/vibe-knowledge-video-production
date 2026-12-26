# Research and Formula Detail

> 解说规则以通用解说 skill `narration-writing/` 为准；本文件钩子、证据等旧说法与之冲突时，以 `narration-writing` 为准。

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

- Length calibration for about 5-minute episodes. A 3-5 minute Chinese explainer runs 1100-1400 characters of narration across 40-50 shots in 3-4 chapters of at least 60 s each. Target about 1400-1500 characters for a 5-minute episode. Sentences inside a paragraph are separated by about 10 frames, paragraph ends by about 30 frames, and the finished video runs 5-8 percent longer than the raw speech by design, budget the storyboard to the finished length, not the speech length.

- First-shot-first, then parallel build. Build the full skeleton with placeholders, render only the first shot group, a about 30 s pilot, or the about 10-15 s trial clip for this series, and get the user approval on the look before building the rest.

- Segment-parallel rendering. Render per shot and re-render only the changed shot plus its neighbours instead of re-rendering the whole film. Keep one shared dependency install per project instead of one per episode.

- Text-only shots must carry a line drawing. A shot that is only text gets a box plus arrow schematic as a companion picture; text never sits bare on the canvas, and a schematic never substitutes for a real subject, which uses a realistic asset. Every sentence must produce at least one visible change on screen.

- Review in rounds, capped. After the machine gates pass, do one independent review round, fix P0/P1, and deliver; further rounds only on request, capped at three total. Do not loop to perfection. Fix plus re-render only the changed shots plus reassemble plus re-verify after each round. P2 minors do not block publish, record them honestly for the user final call.

- Research discipline. Write the sourced article first with more candidate points than needed, then cut anything without a reliable source and report what was cut. Offer the user the choice of how many points to cover before writing copy.

- Do not import a repo sample numbers. vibe-knowledge-interactive own README warns its sample films contain demonstrative values and disputed concepts, verify every number before it goes on screen, same as any other source.

## Explainer formula - the hook-first method

Learn the method from a reference explainer video. Learn the method only, never copy the original video, footage, caption or script.

- Hook = conclusion first. A surprising number plus an unfair same-condition comparison plus a visible speed difference, all within 3 seconds, no definition upfront. This number hook fits a measurable comparison topic. For a conceptual theme, and always inside a series, the theme hook below governs instead: the theme is named in the first seconds, because a clever hook that hides the theme was rejected on 2026-12-25.

- The opening pays off the cover. The cover earned the click with one number or question, put that same number or question in the first 3 seconds, before any setup or background. In a series, the cover and opening both carry the theme and episode number, and the shared theme hook is that payoff.

- If the topic has no strong number contrast, open with a relatable everyday question instead. Start from an experience the viewer has had, then lead it into the concept. This is the loopback, not the default: when a surprising number exists, the number opens the video.

- Hook-first applies to the video opening, not to the Douyin title. The hook-first rule above governs the first seconds of the video. The Douyin title follows the topic-first rule in the Check text section: name the topic first, then the hook, so a viewer can tell what the video is about without opening it.

- Question-first framing. When the film itself shows the same side winning sometimes, frame the hook as the question, not the assertion.

- Chapters run guess, measure, explain. One live experiment per chapter; live counters are the evidence. Define the thing in the middle, not at the start. Close each chapter with a summary graphic; end the film with one line when not to use it plus an echo of the hook number.

- Layered progression: each chapter answer becomes the next chapter premise. Break complex knowledge into clear segments, one sub-question per chapter, and build the opening segment first, never a flat list of parallel points.

- Numbers are the animation. Counters tick live; the diagram is a machine with balls rolling through it and the balls speed IS the message. Time magnification / slow-motion is the core device.

- Formulas are live, not static. For tech/science videos, use formulas in the narration wherever a formula exists, do not explain the concept in words alone. The formula on screen must be a live formula: its variables change in real time with the picture. The viewer should see the formula and the reality move together, so the relationship between the formula and the physical change is felt directly, not just stated.

- Place the formula where the frame stays empty. If an area of the frame stays empty throughout the shot, put the formula panel there rather than crowding it into an already-busy band. Check the frame before placing: a formula in a busy band competes with the diagram, while the same formula in the empty area reads cleanly. The safe-area rule still applies wherever the formula goes.

- Follow the method in substance, not just the surface. The chalkboard background, red emphasis and bottom subtitles are only the surface. Every shot must have what makes the method work: a side-by-side comparison that shows the difference, a machine or apparatus whose moving parts ARE the message, live counters, and detailed assets. If a shot picture does not by itself show the conclusion, it is too simple, however correct the colors are. Check every shot against the reference frames before rendering, not after.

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

## Theme, series hooks and script first (user 2026-12-25)

- Start from the user's own question and intent, restated in one sentence. The film answers that question from several angles if useful, but every example, test and chapter must visibly serve it. A hook or chapter that could belong to a different topic fails, however catchy it is, and a chain of tests with no stated purpose reads as an exam paper, not an explanation.

- In a same-theme series of shorts, every episode opens with the same hook sentence pattern naming the theme, then that episode's case, so a viewer knows the theme within a few seconds of any episode. Do not invent a different hook style per episode, and do not let the case question replace the theme question.

- Series episodes are continuous, not independent: each episode takes up the previous episode's open question, and ends by leaving the next episode's question open. Only the final episode assembles the complete answer. Title and cover both carry the episode number.

- A short episode still finishes its knowledge points. Length follows completeness: when points are being cut off to fit a target duration, extend the episode, about two minutes in the 2026-12-25 case, rather than leaving points half said. Never pad with slower pacing or repetition to reach a length either.

- When a long film and shorts are planned together, deliver the long script and the short scripts as separate documents before rendering, so the user can circulate them for outside opinions. Feedback on the scripts is analysed and either adopted or answered with reasons before the script version is settled, and rendering follows the settled version.
