# Films with illustrated people

How to make a narrated film with a consistent cast, on one Mac: paint the people with a local image
model, cut them out, and move them like paper puppets in HyperFrames.

## Choose the method

| Need | Use | Limit |
|---|---|---|
| Real walking, turning, waving | anidoodle's character rig | Simple, childlike drawing; each new person is built by hand |
| Characterful people in a chosen style | Painted poses, animated as cut-outs (this guide) | No smooth walk, no lip-sync |

Without lip-sync, let a narrator speak for the characters.

## 1. Write for the ear, then let the voice set the time

- Give the viewer one person to follow. Replace each specialist term with what it does for that person,
  and keep the official term, if it matters, as a small caption.
- Use "could" for anything not available yet, and say its status on the end card.
- Record the narration first. Transcribe it back with word times: this catches dropped words, and the
  times become the cue sheet for every movement. `bin/motion narrate script.json` does all three.
- Transcription can't judge how a name sounds. Respell names for the voice with the script's `say`
  list, then have a person listen.

## 2. Paint the cast

FLUX.2 Klein 4B (4-bit, through mflux) paints a 768 × 1024 figure in four steps.

1. Write one style sentence (line, shading, palette, plain background, one person, head to shoes, no
   text) and reuse it word for word for every person and prop.
2. Paint each person once in a neutral pose. That picture is the master.
3. Make every other pose by editing the master, never from text alone. Change one thing per edit and
   list what must stay: face, hair, clothes, style, background.
4. Paint props and places separately, with the same style sentence and "no people".

What goes wrong:

- **Colour names are taken literally.** "Brick red" clothes come out patterned with bricks. Say "plain
  smooth dark red".
- **Mid-step poses grow extra limbs.** Ask for a wide stride and for a plain standing side view, and
  alternate them.
- **An edit can drop a detail**, such as what a hand is holding. Compare each pose with the master.
- **Count hands, legs and fingers** in every picture.
- **Memory limits speed.** If the machine is swapping, two paintings at once are slower than one after
  the other.

## 3. Cut them out

On a plain background, `bin/motion cutout poses/ --check` keeps ink lines crisp. It works by colour:

1. Take the median border colour as the background.
2. Mark pixels within about 20 levels of it that connect to the border.
3. Drop specks under 2% of the figure, shrink the mask by a pixel, soften it slightly, and crop.

Areas closed off by the drawing, such as inside a handle, keep their background colour. That is
invisible on similar paper and obvious on anything else. `--check` shows every cut-out on a
loud colour.
For busy backgrounds, use `bin/motion clean`.

Upscale before cutting, and only the poses used in close-up.

## 4. Animate like a puppet show

- **Stack the poses** on one anchor at the feet, all at the same height, and show one at a time.
- **Swap, don't fade.** Cut to the new pose with a small squash that settles (about 0.4 s).
- **Sway from the feet**, under one degree. It keeps a standing figure alive.
- **Walk with two drawings**, stride and standing, swapped about four times a second with a small rise
  and fall. Use the same upper body on the same canvas for both
  (`cutout --no-crop`), or the arms and head will jump.
- **Give abstract ideas a body.** A small, simple character drawn in SVG can carry papers between
  people, blink and change its mouth. It shows software doing something without a screenshot.
- **Show, then label.** An object should arrive on the word that names it.
- **Keep faces clear.** Check where moving things stop, as well as where they start.
- **Don't exaggerate for effect.** If the script says one mark against someone, show one.

## 5. HyperFrames notes

- Every frame must be a function of time: one paused GSAP timeline, no clocks, no unseeded randomness.
- `fromTo` applies its starting values early. A later `set` on the same property can override them and
  leave an object in view before its entrance.
- Clear covered text when a full-screen card slides over it, or the layout check counts it as overlap.
- If an object tears in two, hide one of the two copies until the tear.
- Rendering stops if the shell that started it exits. Run it in the foreground or as a managed job.

## 6. Check before showing anyone

1. `hyperframes check` passes.
2. Read a contact sheet of the whole film, then a closer one of each entrance, pose change and walk.
   Most faults show only between the planned moments.
3. Measure loudness and true peak.
4. A person watches it once with sound. Stills and measurements can't judge timing, voice or music.

## 7. Before publishing

- Say that the people are AI illustrations and the voice is synthetic.
- Keep the music credit its licence requires, in the film and in the post.
- Label invented examples as illustrative.
- Check the licence of every model, font and track for the use you intend.
