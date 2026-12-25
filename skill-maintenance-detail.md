# Skill Maintenance Detail

Open this file before downloading, updating, installing or pushing this skill. The main `SKILL.md` keeps the core identity and convergence rules. This file holds the full procedure.

- Identify a skill by name, title and path before downloading, updating or installing it. One repository can hold several skills, and its newest commit may belong to a different one (user correction 2026-12-23). This skill and the observable universe flight skill are different skills in the same repository: the root `SKILL.md` is this skill, `observable-universe-flight/SKILL.md` is the universe flight skill. Never update one with the other or merge their rules.

- Before replacing any local skill file, read the title and opening lines of the downloaded file, diff it against the local file, and back the local file up. If the download would drop a local rule that is not in the downloaded version, name that rule to the user instead of silently losing it or silently merging it back.

- Install a new skill in its own folder, verify skill search finds it, and report which skill changed, which did not, and the commit each matches.

- Before pushing a skill update, inventory every copy that exists, the installed local folder, any staging or push source folder and the remote repository, with line counts or hashes. If they diverge, report the divergence to the user in the same message that reports the update, never omit it, and do not patch the same line into each divergent copy, which preserves the divergence (2026-12-24, when the local, staging and remote copies held three different versions and the divergence was not reported with the upload). Ask which copy is authoritative when the choice would drop rules, then push that structure whole.

- After pushing, read back the main file, every detail file and every referenced asset from the remote and confirm the copies now converge. Scan every pushed file for credentials before pushing and report the scan result with the commit.

- Check whether the push route accepts binary assets before promising an image upload. When it accepts text only, say so plainly, keep the original image in the local skill folder, and use a text form that renders as the image, such as an SVG embedding the image, only after verifying the remote copy matches the local file byte for byte (2026-12-24, the pure blackboard reference image).
