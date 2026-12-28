---
name: retell
description: >
  Use when the user wants to check whether they understood a source rather than
  get a summary of it — they hand over a video, article, paper or file and want
  to retell it from memory, be quizzed on it, have their understanding verified
  ("did I get this right?", "проверь, правильно ли я понял", "check what I
  remember"), or invoke /retell:retell. Also use when studying a source for
  retention and the takeaways should end up in a wiki in the user's own words.
  Not for atoms the user has already written — checking those is
  /atomic-wiki:factcheck. Retell starts from a source with no atoms yet, and the
  user retells it from memory.
---

# Retell

Extract the source into atoms, verify the source holds up, then interview the user on what they
remember — and rewrite those atoms in their voice from their answers.

Two rules carry the skill:

- **The atoms stay hidden until the interview is over.** They exist in the repo from step 2 on; the
  user must not see them, or recall collapses into recognition and the session is worthless.
- **The interview changes voice, never claims.** A misunderstanding is reported to the user; it is
  never written into the wiki.

Conduct the session in the user's language.

## Preconditions

Needs an atomic-wiki repo — `raw/`, `atoms/`, `wiki/` at the git root. Missing? Say so and point at
`/atomic-wiki:init`. Do not improvise a layout.

## Session shape

### 1. Capture — one turn, no content

| Source | Action |
|---|---|
| YouTube URL | Use the `youread` skill; it writes `raw/<channel>/<video>/` |
| Other URL | Fetch it, save to `raw/read/<slug>.md` |
| File already in the repo | Use it in place |

If the capture hands you a summary, it stays out of chat. Announce only: source title, length,
saved path.

### 2. Extract and verify — no content

Run `/atomic-wiki:ingest` over the captured note. Ingest extracts atoms and runs its own factcheck
pass over them; let it. Nothing here reaches the user except the gate verdict below.

Factcheck corrects in place the atoms it marks ⚠️ or ❌, so from here on an atom's text is the
checked claim, and the factcheck report is the only record of what the source said instead. Keep
the report for steps 5 and 6.

### 3. Gate — is the source worth studying?

No point interviewing someone on a video that is wrong. Read the factcheck verdicts and decide:

- **❌ on the atoms the source's thesis rests on** → the source fails. Stop.
- **❌ outnumbering ✅ overall** → the source fails. Stop.
- **❓ could-not-verify** is not failure. Fresh research, niche topics and opinion atoms are
  routinely unverifiable; only refuted claims count against the source.

The gate report is **counts only** — `18 атомов: ✅15 ⚠️2 ❌1` plus a one-line call. Quoting a single
failed claim leaks the content and ends the exercise. The one exception: when the gate **fails**,
give the full factcheck report — there is no interview left to protect, and the user needs to see
why the source was thrown out.

Gate passed → invite the retelling. Gate failed → the user decides whether to bin the atoms or keep
them (factcheck leaves a refuted atom at `confidence: low`); either way the session ends here.

### 4. Free recall — the user's turns

- Wait. No hints, no leading questions, no corrections mid-stream.
- They may add across several turns. Move on only when they signal they are done.
- If they ask a content question while retelling, answering breaks the test for that point — answer,
  then mark it revealed. A revealed point never counts as recalled.
- If they ask for a warm-up before starting — the main points, a list of themes, "just remind me
  what it covered" — that is the test asking to be cancelled. The first time, say no and say why:
  the theme list is step 5's tool, and handed over now it cues every answer that follows. Say too
  that fragments are the material: "something about heating, can't remember how" is a usable
  answer, not a failure. Don't offer a shorter list as a compromise — six themes cue six answers.
  If they still want it, it is their session: give it, and mark every point it names as revealed.

### 5. Fill the gaps — one question per turn

Match the retelling against what the source said: the atom's text, or, for an atom factcheck
corrected, the source's version in the factcheck report — the test is recall of the source. Every
atom is covered, contradicted, or untouched. Ask about the untouched ones, one per turn.

**A question names the atom's topic, never its claim.** "What did it say about batching latency?"
opens recall. "Did it say batching raises latency?" hands over the answer and destroys the atom's
value as a test.

If more than ~8 atoms are untouched, ask about themes rather than grinding through one turn each.
If the user calls it ("хватит", "давай итог"), stop asking — the rest are simply not recalled.

### 6. Rewrite the atoms — one turn

Each atom already exists; the interview decides what happens to it. The claim it keeps is its own
text as factcheck left it — never the user's answer:

| The user | The atom |
|---|---|
| recalled it correctly | rewritten in their words, from their answer — claim unchanged |
| recalled it imprecisely | rewritten in their words, claim kept as the atom states it |
| got it wrong | untouched — the atom's claim stands; the error goes in the report |
| never recalled it | untouched, plus `tags: ["recall-gap"]` |

An atom factcheck marked ❌ is never rewritten from an answer: whatever the user recalled, their
words carry the source's claim, and that is the refuted one. It keeps the text factcheck left. If
it still states the refuted claim (factcheck had no correction to apply), leave it, and list it in
the report as refuted so the user decides whether to keep it.

These atoms were created this session and never committed, so they stay `version: 1` no matter how
much the text changes — the pre-commit hook compares against HEAD.

The retelling itself is not saved anywhere: its content is now in the atoms, and a second copy would
be a duplicate of the same knowledge in the same voice.

Close with the report: the user's ⚠️ imprecise and ❌ wrong answers, each with the source segment
that decides it; the tally; the `recall-gap` atoms; and the factcheck report, held back since step
2 because it is the answer key. Where factcheck corrected the source, say so beside the user's
answer — remembering a claim the source got wrong is recall, not an error.

### Gates that stay the user's

`youread` tells you not to run ingest yourself; invoking `/retell:retell` is that ask, so you drive the
chain. Two decisions remain theirs: a new atom branch needs approval, and nothing is committed
without it.
