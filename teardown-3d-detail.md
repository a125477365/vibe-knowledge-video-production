# Teardown 3D Detail

> 总入口 `master-skill/SKILL.md`：先读它按题材路由，再全文读 `narration-writing/`（共用解说，宇宙意义范本标准），然后读本文件。本文件只管本格式，不复述解说条文。

> 解说规则共用 `narration-writing/`（通用解说 skill，所有格式共用，范本为宇宙意义视频解说稿）：解说句子怎么写以它为准，本文件只管本格式的画面与制作，不复述解说条文；冲突时以 `narration-writing/` 为准。

Machine-teardown 3D animation format, adopted 2026-12-26 after analysing a Douyin Starship teardown video (熵序析理, "星舰高124米，两级全部回收，全拆给你看", 2026-12-25, vertical, 2 minutes 25 seconds, declared 3D animation with AI narration) at the user's request. This is a separate format inside this skill, beside blackboard and flight: blackboard rules and flight rules do not cross-apply to it. Shared rules remain the shared `narration-writing/` narration skill, voice, no background music, subtitles, titles, covers and the upload checklist. A new detail file rather than a section in an existing one, because the format has its own model, camera, annotation and data rules that would otherwise bloat the main skill and collide with flight-film realism rules.

## When this format is the right choice

- Use it for a machine, vehicle or engineered system whose value is its internal structure and working process: rockets, engines, aircraft, ships, power plants, chips, the human body as a system. The teardown shows what real footage can never show: tanks, plumbing, chambers, cargo, flow paths.
- Do not chase photo-realism in this format. The reference film is clean explainer-grade 3D, smooth surfaces, simplified texture, even lighting, visibly a render, and it works because it explains. The photo-real standard in the main skill governs films where the user asked for a real-world picture; it does not govern a declared teardown animation. Choosing this format is choosing explanation over realism, and that choice belongs to the user per film, at script and trial approval.
- This format does not replace real-event footage when the user asks for a real-event explainer from real video. Real footage main line with overlays stays that format. A teardown film may still cut to a short real clip for payoff, labelled as real footage, when the user approves it.
- Declare it plainly: description and end frame state 3D animation and AI narration, with data sources named. Never present the animation as real footage.

## Structure: dismantle in order, then run it

- Open with the whole machine and one fixed familiar scale anchor in the same frame, with the headline numbers as large type: total size, diameter, thrust or power. The anchor rule from the main skill applies unchanged, fixed known size, true proportion, recognisable.
- Dismantle in a fixed physical order the audience can follow, outside to inside or bottom to top, one subsystem per chapter: structure and tanks, payload, propulsion, then the working process end to end. Each chapter answers what this part is, what it holds or does, and the one number that matters.
- After the teardown, run the machine: the full working sequence in the same model, launch, separation, recovery, deployment, re-entry, whatever the system does, so the parts just explained are seen working. Close by returning to the whole machine and recovering the opening number or question.
- Keep it short and dense. The reference dismantles a two-stage reusable rocket completely in about two and a half minutes vertical. One machine, one teardown, no padding; if the system needs longer, split by subsystem into complete episodes rather than stretching.
- Vertical 9:16 suits a tall machine and short teardown; horizontal suits a wide system or a long process. Orientation follows the machine and the platform plan, decided with the user, not inherited from the blackboard format.

## Model and camera

- Build the model procedurally in code or a 3D tool from published dimensions, so proportions, counts and positions are exact and editable: engine count and layout, tank volumes, flap or wing placement, payload count. A model whose numbers are wrong teaches wrong numbers; verify counts and dimensions against sources before rendering, the same way narration numbers are verified.
- Cutaway is the core move: longitudinal section, translucent shell, local close-up of one component. Colour-code working fluids or energy paths consistently through the whole film, one colour per fluid, stated once and never swapped. Flow direction is animated, not implied.
- Camera is a smooth virtual camera: slow orbit and tilt to show full height, push-in to a component, follow the machine through its process, close on the surface that matters. No handheld shake, no slow push as decoration; every move reveals a part or follows an action.
- Keep the scene clean: simple ground, tower or environment only where scale or process needs it, blurred or plain background. Detail budget goes to the machine's structure, not scenery realism.

## Annotation layer carries the data

- Every number is exact code-drawn overlay, never model-generated text: thin leader lines from component to Chinese label, headline numbers in very large bold type, dimension lines for size, counters that tick to their target and hold, a mission or process timer where time matters, a small trajectory or process diagram in a corner during sequence chapters.
- Subtitles are large, bottom-centre, one clause per line from the word-level timeline, with the key number or term highlighted. In this format the subtitle doubles as the information title for the shot; density is a feature, every narration sentence carries a visible data change.
- Formulas appear only where they explain a mechanism, live with the picture as the main skill requires; chemical symbols and units are labels, not decoration. No full-screen chart chapter; data lives on the machine.
- State data provenance in the description: which figures are official specification, which are design values, which are estimates. An estimated count is labelled an estimate on screen or in the description, never presented as measured fact.

## Voice, sound and acceptance

- Voice, music, subtitle and narration-number rules follow the main skill and `narration-writing/`; not restated here.
- Self-accept before presenting, as the main skill requires, plus format checks: every count and dimension on screen matches its source, fluid colours never swap, labels point at the component they name in every sampled frame, counters reach and hold their target, timer and trajectory diagram agree with the narration time, and the animation declaration is present.
- Trial first: opening plus one subsystem chapter, about 10 to 20 seconds, approved by the user before the full render, because format choice itself is what the trial proves.

## Borrowed methods, first learning round (2026-12-26)

Adopted under the user's continuous-learning instruction of 2026-12-26, teardown 3D format only. Sources analysed: Animagraffs (Jacob O'Neal's Blender machine explainers, research-first process from patents, manuals and engineer forums) and Jared Owen Animations (cutaway explainers of spacecraft and machines, visuals carrying the explanation). Not borrowed: months-long modelling per film, background music, long-form runtime, and purchased models of unclear provenance; our model stays procedural from published dimensions, short and dense.

- Explode along the real assembly axis, and reassemble on camera. Each part leaves the way it was installed, in reverse assembly order, travelling in a straight line along its own axis: a lid lifts, a shaft slides out sideways, an engine drops straight down. Parts never fade out, teleport, or float off at a decorative angle, because the path out is how the viewer learns where the part lives. The teardown ends by running the same paths backwards, parts sliding home in assembly order, before the machine runs; a part the viewer cannot mentally put back was not explained, only shown.
- One part moves at a time, cued to the narration word. While a subsystem is being explained, only the named part moves or lights up; everything else holds still and dims slightly, so the eye has exactly one place to be. The part starts moving about half a second before the narration names it and settles as the name lands, so picture and voice arrive together instead of the picture chasing the words. Moving several parts at once for visual richness is a defect in this format, however good it looks in a still.
- Model the working mechanism, not just the shape. Research comes before modelling and goes to primary sources where they exist: patents, service manuals, official dimension drawings, engineer forums. Moving systems are rigged to move as the real one moves, linkages, valves, gimbals, flap hinges, so the animation cannot teach a motion the machine cannot make. If a mechanism cannot be made to move correctly with the tools at hand, simplify the claim or drop that subsystem from the film; never fake the motion and narrate over it.
- Mute test at trial acceptance. Before the trial goes to the user, watch it once with the sound off: the sequence of parts, the direction of flow and the order of operations must still be followable from the picture alone. If the muted trial reads as attractive machinery with no visible logic, the visuals are decoration and the narration is carrying weight the format exists to carry; fix the shot order, highlighting or camera path before rendering the full film.

First use in a real video must be reported back here with whether it passed the user's standard, per `skill-maintenance-detail.md`.
