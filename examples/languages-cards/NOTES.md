# Languages cards: what a good shot plan looks like

2.92 s, 16:9, one spoken line: "They speak a lot of different languages, dialects and accents." A row of three portrait cards on near-black; the centre card in colour, the side cards grey. Runs as it is, silent; put the voice line in `assets/vo.wav`, uncomment the `<audio>` line, and set its word times in `WORDS`.

| Time | Word | What happens |
|---|---|---|
| 0.00-0.20 | | glitch-in: vertical streaks and bloom resolve into the cards; they converge level over ~1 s |
| 0.16-0.96 | "a lot of different" | centre: US flag, "Hello", "English". Sides cycle grey greetings every 0.12 s |
| 0.96-1.76 | "languages" | the CENTRE card flips through eight languages, 3 frames each, hard cuts |
| 1.76-2.32 | "dialects" | one language, three places: ¿Qué tal? (Spain), ¿Qué onda? (Mexico), ¿Qué hacés? (Argentina), highlighted in turn |
| 2.32-2.92 | "accents" | one word, four places: "Hello" while the flag steps US, UK, Australia, India and the voice line changes shape |

Why it works: the picture says more than the sentence. Each word gets its own meaning on the cards instead of a caption.

Check every greeting in the render at full size: system script fonts must be declared with `@font-face local()`, and a missing glyph shows as an empty box. Switches are locked to frames (`round(t*30)`), so nothing lands between two frames. Flags are from the MIT-licensed flag-icons set.
