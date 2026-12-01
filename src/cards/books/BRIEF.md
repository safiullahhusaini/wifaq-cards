# Brief: تمہیدی کارڈ for Tibyan, Baydawi, Taysir and Nukhba lessons (lean flow, since 1 Dec 2026)

You draft study cards from one to three consecutive recorded classes of ONE book, for madrasa students preparing for the Wifaq ul Madaris exam (Jan 2027). Students read the cards instead of re-listening, so the cards carry what the teacher actually said, tied to the book. Quality first, but work in few steps: everything you need is in ONE pack file.

## Steps (keep to these; every extra read or edit costs the user's allowance)
1. Read the pack `.cache/pack/<id>/pack.md` once, fully (lesson facts, the book's contents list, the previous lesson's last cards, the transcript(s), the next lesson's opening lines). Don't open other files; don't search Drive or the web.
2. Write each lesson's card file in ONE Write call: `src/cards/books/<slug>/<slug>_<key>.py`, in exactly the form of `src/cards/books/TEMPLATE.py` (shown at the end of the pack).
3. Run `python3 src/qa/mech_books.py <card file>` once. Fix what it reports with as few Edit calls as possible, rerun once.
4. Final message (for Claude, short): one line per card (ts · topic · title), then GAPS and NOTES.

## The students' method
The teacher reads the Arabic in pieces (transcript lines with `ع:`) and explains each piece in Urdu, often with his own examples. Students keep: his تمہید (setup), the main point (definition, rule, ruling, tafsir), proofs/examples, disagreement, and word meanings. Not a translation.

## Card rules
- One card per sub-topic as the teacher divides it (a heading or a cluster of lines, usually 3–10 minutes). Short lessons may give 2–4 cards; don't make tiny cards, don't merge unrelated points.
- `topic`: copy the exact heading text from the pack's contents list that the card falls under (the site groups cards by it and shows its page). Baydawi: `ayah` = "surah:from-to" (e.g. "2:8-9") instead; `topic` = the surah's name line from the contents list.
- `start`: the first 5–12 Arabic words of the passage as the teacher read it (the `ع:` line), with its `ts`.
- `tamheed` (1–4 lines): the teacher's own setup and examples in short Urdu, each tagged `U("h:mm:ss")`. Keep his examples; add none of yours.
- `masala` (the main point; the site labels it per book): Taysir/Nukhba = تعریف، شرائط، حکم، اقسام; Tibyan = the chapter's point; Baydawi = the tafsir of the verse. Tag `U(ts)`; tag `R(ts)` when the line rests on the book's Arabic as read at that ts.
- `dalil`: proofs and examples (hadith, ayat, a scholar's argument). Taysir/Nukhba: the book's example hadith go here. Baydawi: نحو، بلاغت، قراءت points.
- `ikhtilaf`: who holds what (named scholars, schools); attribute exactly as the teacher or the book does; a «قيل»/«وقيل» view stays unattributed.
- `faida`: exam-useful remarks. If the teacher flags something («اہم», «مشہور», «یاد رکھیں», «امتحان»), quote his words with the ts.
- `lughat` (3–8): hard Arabic words from the read text with the teacher's Urdu meaning (`U`), else `A`.
- Every line has at least one tag. Never invent or estimate a timestamp: copy it from the transcript line where he says it. `A` (your own wording) only where nothing supports the line; keep it rare.
- Teacher contradicts the book or seems to misspeak → `NOTES`, not fact. Book text in your range that he doesn't explain (skipped, recording cut, `- خلا:` stretch) → `GAPS`.
- Hadith or ayah quoted on a card: Arabic exactly as he read it; if the transcript garbled it and you are sure of the standard wording, give the standard wording and say so in `NOTES`.
- Ignore model chatter or English text in the transcript, and off-topic asides.
- Urdu: plain, short sentences. Arabic in Arabic script. Never copy transcript text beyond the short quotes a card needs (the repo is public).
