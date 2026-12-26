# Skill Maintenance Detail

> 总入口 `master-skill/SKILL.md`：先读它按题材路由，再全文读 `narration-writing/`（共用解说，宇宙意义范本标准），然后读本文件。本文件只管本格式，不复述解说条文。

Open this file before downloading, updating, installing or pushing this skill. The main `SKILL.md` keeps the core identity and convergence rules. This file holds the full procedure.

- Identify a skill by name, title and path before downloading, updating or installing it. One repository can hold several skills, and its newest commit may belong to a different one (user correction 2026-12-23). This skill and the observable universe flight skill are different skills in the same repository: the root `SKILL.md` is this skill, `observable-universe-flight/SKILL.md` is the universe flight skill. Never update one with the other or merge their rules.

- Before replacing any local skill file, read the title and opening lines of the downloaded file, diff it against the local file, and back the local file up. If the download would drop a local rule that is not in the downloaded version, name that rule to the user instead of silently losing it or silently merging it back.

- Install a new skill in its own folder, verify skill search finds it, and report which skill changed, which did not, and the commit each matches.

- Before pushing a skill update, inventory every copy that exists, the installed local folder, any staging or push source folder and the remote repository, with line counts or hashes. If they diverge, report the divergence to the user in the same message that reports the update, never omit it, and do not patch the same line into each divergent copy, which preserves the divergence (2026-12-24, when the local, staging and remote copies held three different versions and the divergence was not reported with the upload). Ask which copy is authoritative when the choice would drop rules, then push that structure whole.

- After pushing, read back the main file, every detail file and every referenced asset from the remote and confirm the copies now converge. Scan every pushed file for credentials before pushing and report the scan result with the commit.

- Check whether the push route accepts binary assets before promising an image upload. When it accepts text only, say so plainly, keep the original image in the local skill folder, and use a text form that renders as the image, such as an SVG embedding the image, only after verifying the remote copy matches the local file byte for byte (2026-12-24, the pure blackboard reference image).

## Continuous learning loop, per format

Standing instruction from the user, 2026-12-26: keep learning good video methods from outside, choose what fits each kind of video in this repository, and optimise it into the relevant video rules. Learning and skill updates may be done proactively and reported; making a specific video still needs the user's explicit approval first.

- Learn per format, not in general. This repository's formats are blackboard, map and timeline, 3D flight, machine-teardown 3D, and real-event footage, plus the separate observable universe flight skill. A method borrowed for one format goes into that format's detail file or section, never spread across all formats, and never across into a different skill.
- For every good reference video, whether the user sends it or it is found while patrolling, analyse before adopting: what pipeline made it, which parts are real capability, which are topic choice, and which are weaknesses hidden by framing, cutting or annotation. State plainly what will not be borrowed and why.
- Adopt only what fits our topics, tools and quality gate. A borrowed method that conflicts with a standing user rule, such as consent before making, one voice, no background music, or a format's realism standard, is proposed to the user first, not written in over the rule.
- Write the adoption into the relevant detail file with its source and date, generalise it beyond the single reference video, deduplicate against existing rules, push to GitHub, read back, and report the commit. When a borrowed method is a whole new format rather than a technique, give it its own detail file and a routing entry, as teardown 3D was given on 2026-12-26.
- After a borrowed method is first used in a real video, record whether it worked at the user's standard; a method that failed in production is revised or removed, not left as decoration.
