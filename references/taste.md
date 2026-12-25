# Taste

What separates a film that ships on the first or second round from one that goes back six times. Every line here came from a real correction. Read it before choosing a look, and again before you show anything.

**If another file here disagrees with this one, this one wins.** The films in `examples/patterns/` are older than some of these rules: take their timing and construction, not their shadows, fades or labels.

The short version: **one idea per frame, real material, big calm type, nothing that glows, nothing that wiggles, and every picture says what the voice is saying.**

## How to work

- **Evolve the approved cut.** When someone says "better", they mean this film, better. Change what they named and nothing else. Replacing the concept throws away what they already liked.
- **Keep the last version restorable.** "Go back to v3" is a normal request. Save each delivered version outside the composition folder.
- **Read the note literally, then look for its smallest scope.** "Remove the dead silence" means that gap, not a shorter film. "Change the font" means only the font: same timing, same motion, same sizes re-fitted to the new letters.
- **Agree on words before pictures.** For a new film, show the hook line, the script and the closing line first; they are the cheapest things to change.
- **Show a still early.** One finished frame of the hardest moment settles a look faster than a full render. People react to frames.
- **Rejected twice? Offer numbered options** on real frames from the film, side by side. A third guess costs more trust than asking.
- **A reference means its structure.** Map it frame by frame (24 fps sheets) and match layout, order, motion and timing closely. Use our colours, type and content; never its logo, characters or signature objects. A copy of someone's identity reads as an ad for them.
- **A linked Figma frame is the exact spec**, not inspiration: positions, sizes and colours come from the file.
- **Each film gets its own visual idea.** The look that was right for the last one is the wrong answer to the next brief.
- **Review before you show.** Give one independent agent the frames, the brief and this file, without your opinion. Fix its list, then deliver. One pass, not an endless loop.
- **Deliver exactly the piece that was asked for.** If they asked for the opening only, send the opening only.

## Look

- **Minimal means fewer elements, not smaller ones.** Take things away, then make what is left bigger. Two or three elements with open space beat eight neat ones.
- **One focal point per frame.** If two things ask to be looked at, cut one or dim it.
- **Main text is big and the levels are obvious.** Headline, then one supporting size. If a font change flattens the difference, re-fit the sizes.
- **The logo is clearly visible:** 280-320 px wide on a 1920 frame, tight crop, in a clear spot of its own. A small corner logo (about 250 px) through the film plus one on the end card is fine; two on screen together is not.
- **No shadows and no glows** on text, cards or devices. They date the frame and make it look generated.
- **No decoration around words:** no capsule labels, tracked capitals, underlines, boxed corners, code-style brackets, or data as wallpaper. (One exception: the word chips in the hardest-sentence cards, where the chip is the point.)
- **No game-show styling:** level counters, progress bars, stamps, scorecards, flashing screens.
- **Avoid the generated look:** soft gradients with blur-in text and glowing waveforms, glass cards, generic app panels, stock or cut-out faces, chrome spheres, laboratory rings and lenses. If a frame could belong to any AI company, it is not done.
- **Drifting specks read as snow.** Brand dust is grains that gather into sound figures and answer the voice (`scripts/dust.py`).
- **Colour is restrained.** White or near-black leads; blue is a normal, clear blue, not navy; one gradient at a time. Two sides of a comparison get a colour each; the background does not. Orange and red-orange are accents (one side of a call, one dot), never a wash.
- **Dark means dark grey or flat near-black** (`#1e1f22`, `#0a0a0a`), not black with coloured haze.
- **Nothing touches or crosses the frame edge** by accident: check first and last frames, long words, chart baselines.
- **Type:** Aeonik Regular and Medium (both bundled; Bold if you have it), one family, tight line height (about .95 for display). No script or handwriting faces in brand work, no big serif italics dropped in for flavour. A tiny connector word beside a huge one breaks the line; keep one size and use weight.
- **Do not put text inside a ring or a circle behind a chart.** The shape fights the content.

## Motion

- **Once text is in, it holds still.** People are reading.
- **Live transcripts: the word appears on the spoken word.** No slide, no fade, no typewriter.
- **Smooth and unhurried.** No bounces, snap zooms, whip pans or colour pops unless they were asked for. A slow drift is enough life for a still shot.
- **Scenes flow into each other:** something carries over (a shape, a position, a direction). Never an empty or muddy frame between two scenes.
- **Animate in, then hold.** Give a number or a line time to be read: about half a second plus 0.3 s a word.
- **Highlight in place** instead of zooming when zooming would crop a number.
- **A light flash belongs only on a real topic cut,** soft and short. More than three flashes in a second is a health risk: run `scripts/strobe_check.py`.
- **In an illustrated scene everything lives a little:** people blink, steam moves, a lamp sways. One moving object in a frozen drawing looks broken.

## Story

- **People have to stop first.** Open on the strongest line, or straight on the audio or the demo. No slow title, no "Hi, how can I help you today", no logo first.
- **Open a loop:** a question over a call that is already running, five things to fix with none fixed yet, a dare the viewer thinks they can win.
- **Challenge the viewer, not the product.** "Guess which of these is AI" works because everyone thinks they can tell.
- **Interesting first, product as the turn.** A film that is product, product, product gets skipped.
- **Every shot shows what the voice is saying at that moment.** Abstract filler loses the story.
- **The muted test:** a single frame with no sound should still say what this is about.
- **Do not show what is not being discussed.** Extra features, repeated facts and two counters for one number all dilute.
- **Lead with the good number:** show accuracy, not an error rate reading 0.0%.

## Sound

- **No music or effects unless asked.** If asked: one good track, ducked under the voice, and real recorded sounds, not synthetic beeps.
- **Voices sound like people on that call.** Audition several and let the person pick. Indian names and accents on an Indian call. Natural fillers and one small interruption are good; do not point at them on screen.
- **Two voices are equally loud.** Only the far side gets a phone filter. A quiet room tone sits under a call.
- **Close hesitation gaps** in talking-head takes (`scripts/tighten_pauses.py`), and clean the room noise.
- **A scripted call is a real situation:** both sides react, the agent answers with facts from the file, and nobody is made to look stupid. A staged refusal is dull; an agent that argues its case with evidence is worth watching.

## Honesty

- **Audio that stands for a product comes from that product.** Show real output, mistakes included.
- **Say what was staged:** a scripted caller, a cloned stock voice, a best-of-five take, boosting switched on.
- **No number, customer, benchmark or "trained on" claim** unless the person gave it or the docs say it, and then list it for them to verify.
- **Do not claim "human".** Say what the viewer can hear.
- **Never stack two amounts that do not add up.** Profit goes beside the investment, not on top of it.

## Words

- Short, spoken, American English, complete sentences. Sentence case.
- Captions start with the point, not with "In this video". No "game changer", no "insane", no emoji strings.
- Do not give away the result or the model names in the caption unless asked. One line of call to action. The product link goes in the first reply.
- Product names: Pulse, Lightning v3.1 Pro, voice agents. The usual close: "Build voice agents with Smallest AI".
- The last screen is the logo alone unless a closing line was approved.

## Before you show it: 60-second check

1. Would I stop on frame 1 with the sound off?
2. Is there one focal point in every frame, and is the text big enough to read on a phone?
3. Anything glowing, shadowed, boxed, capitalised, wiggling or repeated that could go?
4. Does each picture match the words at that second?
5. Is every claim given, sourced or labelled? Is the audio really from the product?
6. Is anything cut off, touching an edge or gone before it can be read?
7. Did I change only what was asked?
