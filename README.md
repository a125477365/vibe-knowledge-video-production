# Vibe Knowledge Video Production

This repository holds **five separate skills**. Start at `master-skill/SKILL.md`, the routing entry: it says which format fits the topic and which files to open in full before writing a script. Identify a skill by name, title and path before downloading, updating or installing anything; the newest commit in this repository may belong to the other skill.

## 0. Master Skill (`master-skill/`) — routing entry, read first

Topic to format to files: narration always from `narration-writing/` in full, then the format detail file, then cross-cutting files by stage. It holds no rules of its own.

## 1. Vibe Knowledge Video Production (repository root)

`SKILL.md` plus detail files. One science-explainer skill with several formats; pick the format by topic, then open that format's detail file. Formats do not cross-apply. Shared rules are voice, no background music, subtitles, titles, covers and the upload checklist.

| Topic | Format | Rules live in |
| --- | --- | --- |
| Physics, maths, concepts, reasoning | Blackboard, horizontal 16:9 | `SKILL.md` visual system + `blackboard-detail.md` |
| History, territory, geography over time | Map and timeline | `production-lessons-detail.md`, Map and timeline checks |
| Journey through space, route with waypoints and look-backs | 3D flight film | `flight-films-detail.md` |
| Machine, vehicle, engineered system, internal structure | Teardown 3D animation, declared, not photo-real | `teardown-3d-detail.md` |
| Real event such as a launch or recovery, from real video | Real footage main line, formula and data overlays | `real-event-detail.md` |

Cross-cutting detail files, all formats:

- `research-and-formula-detail.md`: sources, verified numbers, live formulas, theme and series hooks, script-first rules.
- `production-lessons-detail.md`: rendering, audio, subtitle and assembly lessons, including borrowed production methods.
- `publishing-detail.md`: titles, covers, collections, scheduling, upload checklist, multi-platform rules.
- `skill-maintenance-detail.md`: how this skill itself is updated, synced and verified.
- `assets/`: blackboard style reference, pure background texture only.

## 2. Narration Writing (`narration-writing/`) — shared by all skills here

The one shared narration skill for every format in this repository: blackboard (root skill and `blackboard-explainer/`), map and timeline, 3D flight, teardown 3D, real-event footage, and the observable universe flight. How narration sentences are written lives only here, benchmarked against the Universe Meaning episode script (user hard standard, 2026-12-26): first sentence names the topic, complete grammar and causal logic in every sentence, misconception corrected before definition, metaphor boundaries stated, explicit connectives, layered questions answered one by one, plain-language terms, mechanism not slogans. Format files keep only their own picture, texture, recording, sync and encoding rules and reference this skill instead of restating narration rules; where a format file repeats or conflicts with it, `narration-writing/` wins. The first-person history skill lives in its own repository and is outside this shared arrangement.

## 3. Blackboard Explainer (`blackboard-explainer/`)

A separate blackboard skill kept as its own folder, including the carbon-based life episode's specific rules, molecular 3D and platform versioning. It is retained as-is and not merged into the root skill's `blackboard-detail.md` (user, 2026-12-26); the root detail file holds the general blackboard format rules, this folder holds that episode line's specific rules. Narration in both follows `narration-writing/`.

## 4. Observable Universe Flight (`observable-universe-flight/`)

A different skill: one-take SpaceEngine flight from Earth to the edge of the observable universe, with its own `SKILL.md`, `code/`, `pipeline/`, `v5k/` and `v5k-vertical/`. It is not part of the root skill and its rules never overwrite the root skill. The root skill's `flight-films-detail.md` covers journey films in general; this folder covers that one specific production.

## Standing rules that govern everything here

- No video is started, remade, fixed or continued without the user's explicit approval for that video, version and action.
- Learn continuously from good videos elsewhere, analyse why they work, adopt only what fits these topics, and record the adoption in the relevant detail file.
- No credentials, passwords, tokens, server addresses or private details in any file in this repository.
