# Simulation Video Acceptance

## Verify the real subject before designing the route

- Search for the named subject before stating where the route ends, how far it is or what the camera will see there. Do not design a destination, distance or closing shot around a subject that has not been looked up yet.

- Check whether the simulation already contains the subject, and say plainly which parts are a real catalog, which are procedural fill and which are custom additions. Never describe catalog objects as randomly generated, or procedural fill as real objects, without checking the source data.

- Verify a model against its claimed source before calling it authentic. Check the shape against reference images, name where the model came from and confirm its licence allows the intended use, including sale, before building on a workshop or third party model.

- When a custom object stands in for a real one, match its published parameters and position as closely as the engine allows and state which values are measured, which are estimated and which the engine cannot represent.

- Cite where a listing, model or page link came from when the user asks. A link whose source cannot be shown is unverified, however plausible it looks.

- State the containment hierarchy before proposing a route to a group, cluster or region. Say whether the starting point is inside it, whether its centre is a destination or only a direction to look, and whether the engine actually contains and labels it. A camera turn toward a group the ship already belongs to is not a flight to it.

- Inventory every custom object in the scene before recording and remove superseded versions. Prove there is exactly one instance of the final subject, with its label coming from the engine when the plan requires an engine label, not from a post production overlay. Never identify a bright region in a frame by appearance alone. Trace it to the object that produced it by comparing the raw engine frame, the scene inventory and the composited frame, because a leftover earlier model can look exactly like the intended distant subject.

- Keep a real subject at its real size and change the stopping distance or camera framing instead of enlarging it to fill the frame. Show the diameter, stopping distance and resulting angular size together, and reconcile any screenshot that disagrees with that arithmetic before recording. Two frames said to be at the same distance must show the same apparent size.

## Lock the approved reference before rendering

- Write down the approved sample, reference image or earlier segment for each part before a full render. Treat that approval as the contract for subject, framing, labels, overlays, units and timing.

- List what should be visible in each phase before rendering. Name the main subject, the labels that belong in that phase, the labels that must disappear and the overlay elements that stay or leave.

- Compare the full render against the approved parts instead of trusting that the same script produced the same picture. A changed start position, camera target, setting or default can silently remove the opening subject.

- Stop before publishing when the render differs from an approved part. Show the differing frames, name the evidence for the cause and verify the cause with a targeted probe before calling it confirmed.

- When the user is choosing between size, distance, model or framing options, show the comparison frames and wait for the choice before building the full route around one option. Starting production on an unchosen option wastes the render and reads as ignoring the decision.

- After the same segment has failed more than once, record only the changed part as a sample and get it approved before another full render. Post production fixes can be shown finished, but a changed flight path, camera move or scene composition needs its own sample first.

## Probe with stills first

- Answer a visual question with a screenshot or extracted frame whenever a still can settle it. Record a moving clip only when motion, timing or a transition is the thing being judged.

- Run independent probes in parallel and send the first useful frame as soon as it exists. Report what is done, what is still running and what is blocking the rest instead of leaving a long silent wait.

- Reuse an already loaded engine session for a batch of probes instead of restarting the engine for each question. Restart only when the state under test requires a clean load, and say why before paying the load time again.

- Start long work on a remote machine in a way that survives the connection closing, such as a system service or scheduled task. Verify the work is still alive after disconnecting before telling the user it is running unattended.

- Extract frames at the first seconds, at every phase change, at the closest approach to each named subject and at the final seconds. Add frames wherever labels crowd, subtitles run long or overlay values change scale.

- Check each frame against the phase list. Confirm the subject is actually in frame, labels do not overlap, only the primary label survives a crowd and a distant phase does not keep a label that makes the subject look near.

- Check that scenery passes around the camera on all sides during a long transit, not only ahead of it. An empty corridor with objects only in the distance reads as a tunnel, however correct the route is.

- Prove the ending geometry with a screenshot from the exact stopping position before recording it. When the plan is to slow down, pass behind the final subject and look back, the frame must show that subject in view with the travelled scenery behind it, and any home label the plan calls for.

- Agree the capture method before recording and explain its quality trade off in plain terms. State whether frames come from the engine's own recording or from captured stills, whether the flight and trajectory are generated in one continuous run, and what each choice does to resolution, compression and motion. Prefer the engine's original frames when the user asks for them.

- Verify the delivered frame rate from the file and check motion, not only stills, wherever scenery streams past the camera. Look for stutter, duplicated frames and dropped frames in the fastest transit, and treat a requested frame rate as unproven until the file and the motion both show it.

- Check approach and look back motion frame by frame around the final subject. The subject must grow continuously as the ship nears it, never vanish and reappear at full size, and the turn to look back must be a smooth continuous turn with no jump, shake or wandering. Separate the final subject and the home label in frame so one does not hide the other.

- When a probe or render looks stalled, check the process itself before reporting progress, and explain a startup failure from that evidence rather than retrying blindly. Report progress with evidence the user can check. Name the current stage, the process or machine doing it, the newest output file with its size and time, and whether that output is still growing. A sample file far smaller than its duration and resolution imply is a defect to investigate before presenting it, not a finished sample. When the screen shows no movement, say what was checked and what is actually running instead of repeating that work is in progress.

- Warn before an automated capture that needs the machine left alone, and check focus and input state when it stalls. A user touching the machine, a focus change or a sleeping display can pause the engine, so confirm that cause from the machine state before blaming the script.

## Check overlays against the same second

- Derive overlay position, direction, speed and distance from the same telemetry or script state that drives the picture. Never animate an overlay on its own approximate schedule.

- Verify the overlay at moments a viewer can cross check, such as passing a named subject. The marker, the readout and the picture must agree in that same second, not a few seconds apart.

- Match the agreed reference image element by element, including marker shape, element order, counts and which items exist. A similar looking overlay with the wrong order or a missing item is a failed overlay.

- Use the agreed unit and switch to a relative scale when the raw number stops being readable. Check the unit on a frame, not only in the code.

- Check phase and status text on frames from the middle of each phase, not only at its start, and keep the status line naming the flight destination, not the camera direction or the place just left. Turning the camera to look back or toward a side subject does not change where the ship is cruising to, so the destination, distance to target and navigation marker keep following the flight while the picture looks elsewhere.

- Say whose speed the readout shows and verify it against that object. A passing probe, station or body has its own velocity, so a readout near zero beside a moving object, or a value from an older agreed speed profile, fails even when the digits render cleanly. Check the speed on a frame against the latest agreed profile for that phase.

- Lay the overlay out as one designed block and prove it on a full resolution frame. Align the tops of the speed, time and navigation elements on one line, test the longest subtitle line at delivery resolution and keep subtitles on a single short line at the very bottom inside the safe area, shortening or splitting any line that overflows instead of shrinking it, size the navigation view large enough to read and scale it up with the phase it maps, and settle spacing by showing the frame rather than by nudging one element at a time across several rounds.

## Time real photo insets to the subject on screen

- Build an inset table for every named subject before compositing, including small ones such as probes and stations. For each subject record the second it becomes the main thing in frame, the inset start and end, the narration start and end, and the photo source. A subject the user did not list still gets a row, because checking only the listed subjects is how the rest stay wrong.

- Show the inset while its subject is in frame and being approached, and remove it before the ship leaves that subject. An inset that appears after departure, or while the camera still faces the previous subject, fails however good the photo is. Verify the first and last inset frame against the picture, not only against the schedule.

- Choose the photo kind by whether anything has landed there. A landed body gets a surface photograph taken on it, and only a body nothing has landed on gets a full view photograph. Nebulae, galaxies and clusters get telescope photographs, and the narration names who took the photo and when, in step with the inset.

- Keep every inset at one agreed modest size across subjects and language versions, and check it on a frame against the subject it accompanies. An inset that covers the subject it illustrates, or grows between versions, is a defect.

- Put no production label, disclaimer or rendering note on screen unless the user approved that exact wording. Audience facing text is part of the approved reference, not a place to explain the method.

## Write narration for the viewer

- Write narration from the viewer's seat, describing what they are seeing and what it means. Keep camera directions, render instructions and production questions out of the spoken text.

- Give concrete numbers and a human scale comparison when a distance, speed or duration carries the point. A vague superlative does not replace the figure.

- Prefer declarative sentences. Turn a production question into the statement the viewer needs, unless the user asks for a question on purpose.

- Give every segment a subject and a topic with its origin. Say who observed, built or measured the thing and how the viewer got here before giving the result, instead of opening with a bare number or conclusion that has no cause.

- Bind every number to the object it measures and name the dimension precisely, such as diameter, span or thickness. A size word the viewer cannot picture, or a number floating free of its object, fails even when the figure is correct.

- Read each line aloud for ambiguity before voicing it. Replace a word that sounds like another common word, fix a pronoun whose referent is not the last named subject and drop a name repeated only because the previous line already said it.

- Mark how numbers are to be read when the language reads them two ways. Years, quantities and units follow different rules, and the voice track must not guess which one a figure is.

- Use the user's own written lines verbatim. Fill only an explicit placeholder or an obvious missing word, and say what was filled. When the user rewrites a line, first name what their version does that yours did not, then apply that lesson to every other segment before showing the revision.

- Align narration with camera direction, position and speed segment by segment. While the camera is still turning away from the previous subject, narrate the departure and the distance travelled, and name the new subject only once the camera actually faces it.

- Reconcile related distances and times before writing them into narration. When expansion, motion or a long light travel time separates where a subject was, where its light left and where it is now, check that the three figures and the travel time agree with each other and explain the mechanism in the line itself. A correct figure beside an unexplained contradiction still confuses the viewer.

- Fit each line to its time window at a natural speaking pace. A shortened line stretched over the old window sounds unnaturally slow and a lengthened line will not finish, so remeasure the window whenever the text changes and report any segment that overflows.

- Make the opening and the ending answer each other when the piece is built that way, and fill silent stretches at the start and end with narration the user approved rather than leaving dead air. Hold the opening frame for the introduction when the plan calls for it, with no on-screen text unless the user asked for it.

- Get approval on a short voice sample in the intended tone before voicing a full piece. When the user pauses narration, stop at the approved sample and do not encode a full voice track.

## Apply every correction everywhere it reaches

- Treat a short correction as a rule for the whole piece. Search the other phases, language versions, captions, cover, description and every edition of the script package, free, paid and other language, for the same problem before reporting the fix done.

- Report where else you checked and what you changed there. Fixing only the frame the user pointed at leaves the same defect waiting in the next phase.

- Keep language versions honest about what is baked into the picture. In-scene labels, signs and overlays belong to the render, so a version in another language needs its own render or an explicit decision to keep the original labels.

- Keep any fact the user bars from audience facing material out of the picture, narration, subtitles, cover, description and listing copy. Check each surface, since removing it from one leaves the others.

## Deliver only what passed

- Present the key frames with the measured facts beside them, so the user can approve from stills without watching a long render first.

- Name what remains unverified in plain words. Do not present a render as ready to publish while a phase, overlay value or package run is still unchecked.

- Publish, replace or delete only the exact version the user approved. A new render, a new caption or a new cover needs its own approval.

- When the video comes with a runnable script package or a sales listing, open the buyer package reference below and run those checks before delivery. They cover testing the exact downloaded artifact, guarding behaviour changing settings, separating sellable from recording and probe scripts, and each platform's external link and per platform decision rules.

- Read the published or listed result back the way a visitor reaches it, not only from the upload log. Open the public page on every platform that carries it, confirm it loads, and check the title, cover, screenshots, description, chapters, tags, collection, declarations and the stated difference between free and paid editions are actually there.

- Treat a conditional go ahead to publish after self checking as a contract for that one job. Write the user's check list down, run every item, and publish only if all of them pass. Match each language version to its platform, and stop on any item that fails instead of publishing around it. The permission covers that job only and does not become a standing rule for later videos.

- Verify the actual signed in account name inside each platform's creator centre before submitting, and report that name. A browser profile name, a saved login or a signed in state is not evidence of which account will receive the video. When the account is not the intended one, stop at the form with nothing published, scheduled or deleted, and let the user choose the account.

- Report any forced substitution before it becomes the published result. A default cover frame used because the custom cover would not load, a changed schedule or a missing chapter is a deviation for the user to accept or redo, not a detail to bury in a success report.

- Keep submitted, uploading, processing, scheduled and live as separate states per platform, and read each one back from the platform backend. Confirm the scheduled time with its timezone from the backend display, remembering some backends show a different timezone than the one entered. Do not close an upload tab or shut down the machine while an upload is still in progress, and do not call a video submitted everywhere while one platform is still uploading.

- Verify the finished master file exists at the exact path reported to the user, with its size and time, and keep one findable master copy. Clean up process files only after every platform backend has confirmed, in the agreed order, and never delete the only copy or leave the user unable to find the final file.

## Available connectors

- [Social Publishing](/opt/muse/skills/social-publishing/SKILL.md) for publishing and scheduling the finished video on each platform and verifying it went out.

- Use `muse.connector_search` to find other connectors and `muse.skill_search` to find related skills.

- If nothing here fits, look on the web for a maintained API or MCP server and set it up with [Custom Connectors and MCPs](/opt/muse/skills/custom-connector-setup/SKILL.md), or build a custom connector.

## Alternatives for better results

- Assemble the acceptance frames into one contact sheet in phase order when the user must judge many phases at once. Keep each frame large enough that labels and subtitle lines stay readable.

- Render a short low resolution proxy to judge pacing and transitions before a full quality render. Judge labels, subtitles and overlay values only on full resolution frames.

## Encode, patch and splice

- Encode the full film in parallel chunks. A patch re-encode, even a roughly 110 second tail, uses the same chunked parallel path; a single-threaded frame-by-frame composite of a short tail once took about an hour, as long as the whole film, and is not acceptable.
- A tail patch only adds the missing overlay layer. It does not change the raw frames or the narration, and the overlay start second is aligned to the existing narration, not the other way round.
- Verify every splice point frame by frame before submitting: picture continuous with no skipped or duplicated frames, HUD speed, distance and elapsed time continuous, subtitles neither missing nor overlapping, narration audio unbroken. Check both language versions and keep before/after frames as evidence.
- Use a new filename for every new version so players and platforms cannot cache the old one, and verify the current file size and time before reporting it.

## Opening and destination structure

- When the opening uses a real telescope photograph, show the original released frame full width without cropping it into fake high definition, added text or enhancement, identical in both language versions.
- Point an arrow at the subject's measured position, then zoom in stages with a rectangle of the video's own aspect ratio, three stages, repositioning the arrow to the subject's new position after every stage and fading it out at the final stage.
- Introduce the destination in three non-repeating parts: discovery and distance in the opening, a short reminder mid-flight without showing its real photo early, and physical parameters with the real photo on arrival, the photo appearing the same second the narration mentions it.
- Tell each scale or subject explanation once only. Search the full narration for duplicated introductions and delete them instead of re-explaining a body already covered.
- Start each real photo inset the second the body's full view becomes the subject in frame. Delaying narration must not delay the photo; anchor photo and narration separately, then synchronise the photo's narration sentence to the photo.
- Recalculate chapters from the finished film's measured timing. A changed opening shifts everything after it, so the previous version's chapters are wrong by that offset; save chapters and read them back from the backend.

## Reference

- `references/buyer-package.md` holds the buyer script package tests and sales listing rules. Open it with `muse.read` whenever a runnable package, free or paid edition, or store listing is part of the delivery.
