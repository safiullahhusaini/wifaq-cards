# Automated card runs: protocol (read this first in every scheduled run)

Written 8 Oct 2026. **1 Dec 2026: after Hidaya 3 come التبیان, بیضاوی, تیسیر مصطلح الحدیث, شرح نخبۃ الفکر (last year's recordings) with the lean flow of section 5b: more cards per night for the same allowance.** The user (Syed) asked for the remaining cards to be made automatically over the coming days, with as little manual work as possible, and to be asked only about important design decisions. **Hidaya 3 is back (user, 3 Nov 2026): it comes right after Hidaya 4, from this year's recordings first (section 5a).**

You are one scheduled run. You start cold: nothing from earlier runs is in your context except what is written in this repo, in the control panel, and in Drive. Work carefully and push often, because a run can be cut off by usage limits at any moment.

## Speed and models (since 13 Oct 2026, the user's decision)

The user is on the Pro plan; his own chats share the allowance with these runs, and there is a weekly cap. On 13 Oct he chose to go faster without lowering quality, like this:

- **Who does what.** You, the run manager, run on Sonnet. You do the housekeeping: git, inbox, readiness, preparing passages, page map, audio, build, screenshots, queue, reports. You never write card text and never judge a ruling or an attribution yourself. Every drafting, QA and fix sub-agent is spawned with `model: "opus"` (`settings.draft_model`). Sonnet drafting was tested on 10 Oct and dropped (3 wrong rulings against 0 for Opus), so never use Sonnet or Haiku for drafting, QA or fixes.
- **Several lessons a night.** Card up to `max_lessons_per_run` lessons (the panel value wins), one after another, each pushed when done (section 5). A run fired by the nightly schedule starts no new lesson after `settings.stop_new_lesson_after` (4:30 am PKT), so the user's morning allowance stays free; a lesson already started is finished. If the run is cut off mid-lesson, its claim goes stale after 5 hours and the next night takes it again.
- **Trial QA.** Runs on or before `settings.qa_full_until` use `full` QA whatever `settings.qa` says (the Sonnet-manager trial, extended by the user on 14 Oct to the night of 18 Oct). If a trial QA finds a wrong ruling or attribution that came from your preparation (wrong passage bounds, a missed boundary, a fix applied wrongly), set `max_lessons_per_run` to 1 in `queue.json` and put a note on the panel asking the user to switch the scheduled task back to Opus (you may not change it yourself, section 10).
- **Data repo.** Once `eng-data-repo` is done, read transcripts, OCR, status files and Opus parts from the private repo `safiullahhusaini/wifaq-data` (`src/auto/DATA_REPO.md`) and write `daily_config.json` there; Drive stays the fallback. Until then, use Drive as before.
- **Ramp.** The user checks his usage meter after the first nights. He raises `max_lessons_per_run` to 3 on the panel if a night takes less than about a tenth of his weekly allowance. Don't change it yourself except for the trial rule above and this one: **22 Dec 2026 (user, chat): 6 Hidaya 3 lessons a night during the holiday 2x usage offer** (ends 4 Jan 2027, 5:00 am PKT; the 4 Jan 12:50 am run still uses 6). The first run on or after 5 Jan 2027 sets `max_lessons_per_run` back to 3 in both `queue.json` and the panel's `control/settings` before picking work, if they still say 6. QA stays exactly as strict as before, and at most 3 lessons are drafted or checked at the same time, each pushed when done.

## 0. Files you rely on

| File | What it is |
|---|---|
| `src/HANDOVER.md` | Project facts, pipeline, limits, decisions. Section 5 is how a lesson becomes cards. |
| `src/auto/AUTOMATION.md` | This protocol. |
| `src/auto/queue.json` | Every remaining work item with its state, plus `settings`. The single to-do list. |
| `src/auto/INBOX.md` | The user's answers and notes, copied from the control panel. Durable record. |
| `src/auto/runs.md` | One short line per run (newest first). |
| Control panel "Wifaq Cards Control" | Private artifact https://claude.ai/artifact/GqWNYfh4ZBwfozCFqAwbSN (also in `queue.json → settings.panel_url`). Database: collections `questions`, `notes`; documents `status/now` (you write) and `control/settings` (the user writes: `paused`, `max_lessons_per_run`). Read and write it with the `ArtifactData` tool (load it with ToolSearch `select:ArtifactData`); every write to an existing document needs `if_version` from your read. Page source: `src/auto/panel/panel.html`. |
| Drive `Wifaq 1448/automation/` (folder `19mMOc1kOSN5W-OId2Wtp0uuuhfmkkVd-`) | `daily_config.json` (`14cUGi-JrijwUDqhm-xJUGwHXlvJNvg8e`): what the user's daily Colab notebook does (transcripts to redo, books to repair, books to make Opus copies for); you keep it current with `update_file`. `daily_done.md`: what the last daily run did. `from-me/` (`19CUJI0EcDuV6OLmneplrXgOdfkTVnU4C`): photos and PDFs the user drops for you (editions, contents pages, past papers). |
| `src/auto/DATA_REPO.md` | The private repo `wifaq-data` (Drive copy for runs, filled by the Daily notebook's cell 9): layout and how to clone it cheaply. |
| Daily notebook | `src/colab/daily/Wifaq_1448_Daily.ipynb` (built by `build_daily_nb.py` from `retx_core.py`, the tsfix code and cell 7). The user opens it from GitHub: https://colab.research.google.com/github/safiullahhusaini/wifaq-cards/blob/main/src/colab/daily/Wifaq_1448_Daily.ipynb, so a pushed rebuild reaches him without uploads. |

## 1. Start

1. Load tools in one ToolSearch call: `select:ArtifactData,SendUserMessage,mcp__Google_Drive__search_files,mcp__Google_Drive__read_file_content,mcp__Google_Drive__download_file_content,mcp__Google_Drive__create_file,mcp__Google_Drive__update_file,mcp__Google_Drive__trash_file`.
2. Attach and clone the repo (HANDOVER section 3, steps 1–2), make the two symlinks the brief expects (`/home/claude/wifaq/cards` → `<repo>/src/cards`, `/home/claude/wifaq/v7ocr` → `<repo>/.cache/v7ocr`).
3. Read this file, the top of `src/auto/runs.md` and of `src/auto/INBOX.md`, and run `python3 src/auto/open_items.py` (settings and open items; don't read the whole `queue.json`, it is mostly done items). Read `src/HANDOVER.md` sections 0–3, 5, 9 and 10 only when you card Hidaya or do an eng item that touches its code (sections 4, 8 and 11–14 are history).
4. Read the panel's `control/settings` (it overrides `queue.json → settings` for `paused` and `max_lessons_per_run`). If paused, or a `claim` in the queue is younger than 5 hours (another run is working), write one line in `runs.md`, push, and stop.

## 2. Inbox first

1. `ArtifactData list` on `questions` and `notes` of the panel. Also look in Drive `automation/from-me/` for files added since the last run (list them in `INBOX.md`).
2. For each question with an `answer` and `state: "answered"`: copy question + answer to `INBOX.md` under "Decisions", apply it (queue settings, HANDOVER section 9, code), then `update` it to `state: "applied"` with a one-line `reply` saying what you did.
3. For each note with `state: "new"`: copy it to `INBOX.md` under "Notes", act on it if it is clear and small (a wrong card line, a typo, a request you can do this run), otherwise turn it into a queue item. `update` it to `state: "done"` or `"queued"` with a short Urdu or English `reply` (match the user's language).
4. A note or answer never overrides HANDOVER section 9 silently: if it conflicts with a recorded decision, ask (section 7) instead of guessing.
5. If ArtifactData is not available in this session, say so in the run summary and carry on with the queue.

## 3. Refresh readiness

0. Since 24 Oct the Daily work runs on GitHub (HANDOVER 0b), not in Colab. Look at the latest `daily` workflow run (`actions_list`, repo wifaq-cards): if it failed (for example `invalid_grant` = Drive login must be renewed by the user), put a note on the panel and tell the user in the summary.

1. Download `timestamp_fix.csv` (Drive id `16X4zSGH-9Cxt5xl1HP5bwB3Jo-tUT04y`) and `transcribe_status.md` (`1ayakHwWBQneff0YEKHv_rQX5v7PvSvfB`) and decode them in python (base64 or saved-to-disk JSON; never retype).
2. An item in state `redo` becomes `ready` when its transcript's latest row in `timestamp_fix.csv` is `fixed` (not "text missing") with `matched_pct` ≥ `settings.ready_pct` (65 since 13 Dec; was 75) **and** is newer than the time the item was set to `redo`. Record the new repair status in the item.
3. Items in `wait_transcript` become `redo`-checked the same way once a transcript exists.
4. Rewrite Drive `Wifaq 1448/automation/daily_config.json` so its `redo` list holds exactly the transcript files of items still in `redo` (format in section 9).

3a. **Text gaps don't pause carding (10 Nov 2026, user: "fix it so our work doesn't get paused").** Since 10 Nov the Daily heals transcripts whose "gap" is only badly written timestamps (no Gemini) and re-transcribes only the weak 10-minute part, never the whole lesson. So: a transcript that is `fixed` ≥ `settings.ready_pct` (65%) but still has a `- خلا:` line after one more Daily is carded anyway, with the gap's pages in `GAPS` («ریکارڈنگ کا متن نہیں ملا»), and the lesson goes on the `redo` list once; when the redone part arrives, add a `retime` item to fill the gap. Never hold the next lessons back for one gap.

## 4. Choose and claim work

- If `settings.first_job` is set, do that first (the user's standing order until it is removed), then the usual order below.

- Order: `settings.book_order` (h4, then h3 since 3 Nov: card Hidaya 3 whenever Hidaya 4 has nothing ready; blocked/redo Hidaya 4 lessons don't hold it up); since 1 Dec 2026 then tibyan, baydawi, taysir, nukhba with the lean flow of section 5b, whenever the books before them have nothing ready, and inside a book the queue order (book order of kitabs, then date). Prefer finishing a kitab before starting the next, but don't wait: if a lesson is blocked on re-transcription, card the next ready one and note the hole (`GAPS` already shows unrecorded/unexplained parts on the site).
- At most `settings.max_lessons_per_run` lessons per run (and none started after `settings.stop_new_lesson_after` on a nightly run), plus at most one `eng` item whose `needs` are met (more when `settings.first_job` names them). Do an `eng` item first when ready lessons depend on it (for example the vol-8 page map before الوصايا).
- `retime` items (re-time an already carded lesson after its transcript was redone) are cheap: do them when ready, they don't count against the lesson limit.
- Claim: set `claim: {"run": "<ISO time>", "by": "<session link if known>"}` on the chosen items, commit `queue: claim …`, `git fetch origin main && git rebase origin/main`, push. If the push conflicts on the queue, re-read it and choose again.

## 5. Make a lesson's cards

Follow HANDOVER section 5 exactly (it is the tested pipeline), with these rules for unattended runs:

1. **Prepare** (yourself, not an agent): find the lesson's transcript in Drive, check it has a `- وقت:` line, find its start and end passages in the OCR with rapidfuzz, and note the previous lesson's last card and where the next lesson starts. If the kitab is new: download its OCR pages (sub-agent), add its headings to `HEADINGS` and `RUNNING` in `h4_pagemap.py`, and compare existing card pages before and after (HANDOVER section 6).
2. **Draft**: one sub-agent with `src/cards/h4/BRIEF.md`, model `settings.draft_model` (`opus`; never Sonnet or Haiku for drafting). If `eng-lesson-pack` is done, give it the lesson pack instead of having it search Drive. Give it the date, file name, start/end passages, previous card, the teacher's slips you noticed.
3. **QA**: a separate sub-agent that has not seen the draft being made (`settings.qa`: `full` = every line, the current standard; `focused` = every ruling, attribution and ikhtilaf line plus the mechanical timestamp check; `full` on or before `settings.qa_full_until`). Spawn it with `model: "opus"`, and give it the S-tag check against the OCR too (each S tag: found, not found, or misread). Run the mechanical checks yourself first (`src/qa/check_a.py`, and `src/qa/mech_check.py` once `eng-mech-checks` is done) and pass their report to it. Fixes are made by Opus, not by you: send the findings to the drafting agent with SendMessage so it edits its own file; if it can't be reached, spawn a fresh `opus` fix agent with the card file, the transcript and the findings. Then rerun the mechanical checks.
4. **Audio** (since 3 Nov 2026 automatic for plain-date lessons): the workflow `.github/workflows/audio.yml` runs when card files are pushed, copies the lesson's Opus part(s) from wifaq-data into `hidaya4/audio/`, rebuilds and pushes (the Claude sandbox blocks that copy for runs). Do NOT copy audio yourself for a plain-date key; check a minute later that the commit "audio: new lessons" landed. Since 6 Nov 2026 the script also handles keys with a suffix (two recordings on one date, e.g. `2025-04-20-diyat`): add the key to `LESSON_FILES` (Drive id of the recording) and `LESSON_SUFFIX` in `h4_data.py` before pushing the card file, and the workflow finds the recording through wifaq-data `status/recording_ids.csv`; split parts become `<key>-p1.ogg`, `<key>-p2.ogg`. Never copy audio yourself. Same-date lessons: key them by the queue id's suffix (`2025-09-27-ashriba` → `hidaya4/audio/2025-09-27-ashriba.ogg`); extend `h4_data.py` the first time this happens, keeping old keys working.
5. **Exam marks**: if `src/data/h4_exam.json` has `teacher` entries for this lesson, check after the build that each sits on the card that covers that masala (`h4_data.attach_exam`: the card of that lesson whose start `ts` is the last one at or before the flag). If the transcript was re-transcribed since 8 Oct, find the remark again in the new transcript («اہم», «مشہور», «بہت ضروری», «ذہن میں رکھیں») and correct its `ts`; keep `said` as the teacher's exact words.
6. **Build, check, push**: `python3 build_site.py`, Playwright screenshots at 390×844 of the changed kitab page (contents view, one fasl, the recordings sheet), then commit and push. One commit per lesson, message `cards: <kitab> <date> (<n> cards)`.
7. Set the item to `done` with `cards: <n>` and a one-line `qa` summary, clear its claim, push the queue. Then the next lesson.

Hard rules (from the user): every line traceable to the teacher or the book; never invent a timestamp; the teacher's own examples; quality over speed; colleagues' page numbers; don't card a lesson whose transcript is not repaired; Hidaya 3 from this year's recordings first (5a).

## 5a. Hidaya 3 (since 3 Nov 2026, the user's decision in a chat)

**Sources.** The user puts this year's (1448) class recordings in Drive `My Drive/input_audio/` (now `input_audio/Hidayah salis/`, names like `Hidaya Saalis 20 Sep 2026.m4a`). The GitHub Daily finds them by itself (`daily_config.json → new_recordings`), writes a first transcript `transcripts/ہدایہ جلد ثالث/<date> ہدایہ جلد ثالث 1448.md` (header `- سال: 1448 (اس سال کی کلاس)`, `- راستہ:` the input_audio path), adds an inventory row, repairs it and makes its Opus copy (`opus_only` keeps Hidaya 3 Opus to this year's files plus the last-year files you list). `daily_done.md` shows them as `new:` lines.

1. **This year's recording wins.** For any passage a this-year recording covers, card from it, never from last year's.
2. **Last year's only for holes this year's class has already passed:** a passage before the end of the latest this-year recording that no this-year recording covers (the class was not recorded, or the user didn't upload it). Before carding such a passage from last year's vault (`سابعہ`, the old link), look in input_audio again (the user may have added the missing class). If the last-year lesson has no transcript yet, add `{"path": "/content/drive/MyDrive/سابعہ/…", "book": "ہدایہ جلد ثالث", "date": "YYYY-MM-DD"}` to `daily_config.json → transcribe` and its file name to `opus_only["ہدایہ جلد ثالث"]`, and card it once the Daily has transcribed and repaired it. Label such cards' lesson as last year's on the page.
3. **Since 13 Dec 2026 (user, chat; answers q-h3-lastyear): card last year's recordings in BOOK ORDER for every passage this year's cards don't cover, in parallel with the four books** (up to `max_lessons_per_run` Hidaya 3 lessons a night, besides the books' audio budget). Items `h3-2025-*` (63 + 07-06) are queued; the Daily transcribes them; `eng-h3-buyu-map` maps كتاب البيوع and vol 6 first. A this-year recording uploaded later still wins for its passage. *Old rule, kept for history:* Passages this year's class hasn't reached: wait (the user's answer, 3 Nov). Don't card them from last year's, even if nothing else is ready. If the class stops recording for a long time or the exam gets close (from 15 Dec), ask on the panel whether to fill the rest from last year's.
4. **Free the user's Drive.** When a this-year lesson is `done` (cards pushed), its transcript repaired, and its Opus part(s) are in wifaq-data `audio/ہدایہ جلد ثالث/` (check `audio/index.csv`), move its original recording from input_audio to the Drive trash with `mcp__Google_Drive__trash_file` (find the file id with `search_files` by name inside the input_audio folder `1d_0Fu9CVU2r_-_TShi-H8X8u1ocWQo1a` or its subfolders). Record `"trashed": "<date>"` on the queue item and mention it in the runs line. One lesson's recording only after that lesson is done; if one recording feeds two queue items, trash it after both. Never trash: anything outside input_audio, any last-year vault file (it isn't the user's), a recording no queue item uses (ask on the panel instead), or a file whose Opus copy you could not confirm. Trash empties itself after 30 days; the user can empty it sooner to free the space at once.
5. Ids: `h3-<date>-1448` for this year's, `h3-<date>` for last year's. `eng-h3-setup`, `eng-h3-queue` and `eng-h3-audio` in the queue set up the pages, the lesson list and the audio; do them before the first Hidaya 3 lesson. Full QA for the first 3 Hidaya 3 lessons (`qa_rule`).

## 5b. Tibyan, Baydawi, Taysir, Nukhba: the lean flow (since 1 Dec 2026, the user's decision)

The user (1 Dec): "we need more cards in a given time, but do not compromise quality that much"; the exam starts 9 Jan 2027. Order: التبیان → بیضاوی → تیسیر مصطلح الحدیث → شرح نخبۃ الفکر (`settings.book_order`, after h3; a book with nothing ready never holds the next one up). Source: last year's vault recordings. The Daily makes their first transcripts (all 92 put on `daily_config.json → transcribe` on 1 Dec, in this book order) and repairs them. Queue ids `<slug>-<date>` (`-2` for a second recording on a date); slugs `tibyan`, `baydawi`, `taysir`, `nukhba`.

**What is cut compared with Hidaya** (so a night carries about twice the lessons): no OCR or page map (cards are placed by `topic` = a heading of the book's contents list, Baydawi by `ayah`; the page shown is the heading's page), no sharh S-tags, no Drive, one pack file per drafting agent instead of many reads, mechanical checks by code, QA that fixes in place instead of a separate fix round, a short brief instead of HANDOVER, screenshots only when a book's page is first built. **What is kept**: Opus drafts and Opus checks every substantive line; every line tagged to the teacher (`U`) or the book as he read it (`R`); never an invented timestamp; the teacher's own examples; his slips in `NOTES`, not as fact.

1. **Readiness** (section 3, every run): for each `wait_transcript`/`redo` item of these books, `prep_pack.find_transcript(item)` finds its transcript by the `- راستہ:` line (sparse-checkout the book's transcripts folder in wifaq-data first). It becomes `ready` when the transcript has a `- وقت:` line and its latest `timestamp_fix.csv` row is `fixed` ≥ `settings.ready_pct` (65%) (a `- خلا:` gap follows rule 3a). Record `repair`.
2. **Setup** (eng items, cheap; do them first when lessons wait on them): `eng-toc-<book>` writes `src/cards/books/<slug>_toc.py` from the contents photos; `eng-books-site` builds the pages once. A lesson needs its book's toc before drafting; card files may be pushed before `eng-books-site` is done (they go live when it is).
3. **Budget**: per run up to `settings.lean.max_audio_minutes_per_run` minutes of recordings of these books (instead of `max_lessons_per_run`, which still caps Hidaya), none started after `stop_new_lesson_after`. A **batch** = consecutive ready lessons of one book, at most `max_minutes_per_draft_agent` minutes together (a 48-min lesson alone, three 17-min lessons together). Up to `parallel_draft_agents` batches at a time.
4. **Pack** (you): `python3 src/auto/prep_pack.py <id> [<id> …]` → `.cache/pack/<first id>/pack.md` (brief, template, contents list, previous lesson's last cards, transcripts, next lesson's opening lines).
5. **Draft**: one sub-agent per batch, `model: "opus"`, prompt only: "You are in /home/claude/wifaq-cards. Read .cache/pack/<id>/pack.md once and follow the brief in it exactly." Don't add HANDOVER, style files or other reading.
6. **Mechanical check** (you): `python3 src/qa/mech_books.py <card file> --windows` for each lesson. ERROR lines go back to the drafter with SendMessage (one round); WARN lines go to QA.
7. **QA and fix**: one fresh sub-agent per batch, `model: "opus"`, that did not draft it. It reads only the card file(s), `.cache/pack/<book>-<date>/qa_windows.md` (the transcript cut per card) and the mech report. `focused` (default): every `masala`, `dalil`, `ikhtilaf`, `faida` line and every Arabic quote, against the window: wrong definition/ruling/condition, wrong or missing attribution, a «قيل» view stated flat, a teacher slip as fact, a quote that isn't what he read, a ts that doesn't say the line. `full` (each book's first 3 lessons, `qa_rule`): also `tamheed` and `lughat`. It fixes the file itself with Edit, reruns `mech_books.py`, and reports in one line: wrong lines found by kind, all fixed. If one lesson had 3 or more wrong substantive lines, the next batch of that book gets `full` QA.
8. **Build and push**: once `eng-books-site` is done, `python3 src/cards/build_site.py` and check by grep that the book's pages hold the new cards (no screenshots unless `settings.lean.screenshots` says so). One commit per batch, `cards: <book> <dates> (<n> cards)`, push; set the items `done` with `cards` and a one-line `qa`; push the queue.
9. **Audio**: in this site repo, `<slug>/audio/`, published by `audio.yml` like Hidaya's (`eng-audio-books`; the Daily makes the Opus copies). The site must stay under 1 GB: the workflow stops at 950 MB and leaves a panel note. Since 28 Dec 2026 (user) the site audio is 10 kbps: `publish_audio.py` re-encodes every copy at `SITE_KBPS`. Mishkat audio waits for a second repo later. Until `eng-audio-books` is done, cards show the timestamp only.
10. **Past papers**: `eng-papers-all` puts the exam-history marks on every paper's pages from `src/data/past_paper_tiers.md`; once done, every build marks new cards by itself, so lessons never wait for it. Do it before more lessons when it is still `todo` (it is the user's priority, 2 Dec).

## 5c. Recordings follow the cards (user, 4 Dec 2026, standing)

For Tibyan, Baydawi, Taysir and Nukhba, a lesson is finished only when its recording is live next to its cards, as for Hidaya. First do `eng-audio-books` (it is first in the queue, and covers every lesson carded so far: tibyan 03-01, 03-02, 03-08, 03-09, 03-15 and all of taysir), then after each batch confirm the audio commit landed and say so in the runs line. Never leave carded lessons without audio.

## 5d. Mishkat 1 and 2 from Mazahir Haq (since 5 Dec 2026, the user's decision)

The user (5 Dec): make the Mishkat cards from **مظاہر حق جدید** (Dar ul Isha'at, 5 vols, scanned, in wifaq-data `refs/mazahir-haq/`), not from the class recordings: a card per hadith with the hadith (Arabic), its translation, a short تشریح (like the hifz page's «تشریح») and the hard words with meanings (like Hidaya's لغات), arranged كتاب → باب → الفصل الأول/الثاني/الثالث with the running hadith number, and the past-paper marks (`src/data/past_paper_tiers.md`). **Gemini does the bulk for free in GitHub Actions; Claude only checks and builds** (the weekly Claude limit is the constraint: 10% used on the first day of the 5 Dec week).

**Copyright (decided 5 Dec):** the book's imprint says «جملہ حقوق ملکیت بحق دار الاشاعت کراچی محفوظ ہیں» and the site is public. So the public cards never carry Mazahir Haq's translation or commentary verbatim beyond a short quoted phrase: translation and تشریح are written fresh, faithful to Mazahir Haq's meaning and keeping its key terms, each card citing «مظاہر حق ج N ص M» so students can read the original. Its full OCR text stays in the private wifaq-data. The Arabic hadith text comes from the digital Mishkat used for the hifz page (public domain), not from the scans.

1. **OCR (Gemini `gemini-3.1-flash-lite` since 13 Dec: own quota, matched 3.7 Flash 98.7–99% on a 3-page test; `eng-mishkat-ocr`)**: pages of Mazahir Haq → `wifaq-data/refs/mazahir-haq/ocr/v<N>/p<NNNN>.md` (Urdu and Arabic exactly, with the book's hadith numbers, باب/فصل headings and the labels ترجمہ/تشریح/لغات kept). A daily page budget that leaves the transcription of the four books its quota first.
2. **Draft (Gemini, `eng-mishkat-cards`)**: one request per باب (or part of it): the OCR pages of that باب + the Arabic hadith with numbers → JSON per hadith `{n, kitab, bab, fasl, title, tarjuma, tashreeh (≤ 4 short lines), lughat: [[ar, ur], …], ref: "ج1 ص86", notes}` in wifaq-data `mishkat/cards/`. The prompt states the copyright rule above.
3. **Check (Claude, night run)**: a script checks every card (number sequence vs the digital Mishkat, every field, length limits, ref page inside the باب's OCR pages, no run of 12+ words copied from the OCR). Then one Opus agent per batch compares cards with the OCR pages: **every** hadith in an A-tier past-paper topic, and **1 in 10** of the rest (more if it finds errors: ≥ 2 wrong cards in a sample → check that whole باب). It fixes what it finds.
4. **Publish**: copy checked cards into `src/cards/mishkat/` and build `mishkat1/`, `mishkat2/` pages (كتاب → باب → فصل, page/number jump, past-paper chips per باب; the hifz page stays). No Mishkat audio yet (5c of the books doesn't apply; a second repo later).
5. **Order**: first the one-باب test (`eng-mishkat-test`, approved by the user 13 Dec: scale up, the checked test cards may go public); then A-tier kitabs (Mishkat 1: الإيمان، الصلاة، البيوع، الطهارة، الزكاة; Mishkat 2: النكاح، الفتن، القصاص), then the rest in book order.
6. **Budget**: the Mishkat check takes at most a third of a night run; the four books keep priority.

## 5e. Cards for passages no recording covers (user, 20 Dec 2026)

The user (chat, 20 Dec): fill the parts of the syllabus that no class recording covers from the book itself, the way Hidaya 4's gaps were done on 7 Nov (`h4_sharh_*.py`, HANDOVER §13). Items have `kind: "norec"`; work them in `settings.norec_order` (A-tier first). Recorded lessons keep priority, but every night also does **up to 2 norec items** (or one item's first part when it is big) once their `needs` are met, besides the usual lesson budget. They stop for nothing but `needs`: the exam starts 9 Jan 2027.

1. **Files**: `LESSON = None`, `SOURCE = "book"`, one file per item, e.g. `src/cards/h3/h3_norec_dawa.py`, `src/cards/books/baydawi/baydawi_norec_2-6-20.py`, `src/cards/books/tibyan/tibyan_norec_ch8-10.py`. Extend `h3_data.lesson_files()` and `books_data.lesson_files()` to load `*_norec_*.py` after the dated files (as `h4_data` does with `h4_sharh_*`), with no lesson date, ts or audio: the card head shows «ریکارڈنگ نہیں» and the note «یہ کارڈ کتاب (اور حاشیے) سے بنے ہیں؛ تمہید Claude کی لکھی ہوئی ہے». Keep every existing page byte-identical (test before/after).
2. **Sources and tags**: Hidaya 3 = matn + Bushra footnotes from wifaq-data `ocr/Al Hidayah Vol-6` (K tags, S tags for footnotes). Baydawi = the OpenITI text (`eng-baydawi-text`; tag the book's words as the book, not R, since no teacher read them). Tibyan/Taysir = the user's photos (both books are in copyright: on the public site no run of more than a short phrase copied beyond the Arabic headings and definitions being studied; explanations in Claude's own words, citing the page). Claude's own explanation lines are tagged `A`. Never invent a ruling, attribution or ikhtilaf that the book or its footnotes do not give.
3. **Card shape**: as for recorded cards of that book (Hidaya: تمہید (A) → مسئلہ → دلیل/اختلاف → لغات; Baydawi: by verse group with `ayah`, تفسیر / نحو، بلاغت، قراءت; Tibyan/Taysir: by `topic` heading). Weight to the past-paper topics of `src/data/past_paper_tiers.md`: every A-topic gets full cards; C kitabs (المكاتب، الولاء، المأذون) may be brief.
4. **Drafting and QA**: Opus drafts, a fresh Opus agent QA-checks **every** line against the source (full QA: there is no teacher to fall back on). Mechanical checks as for the book. Commit `cards: <book> norec <item> (<n> cards)`; set the item `done` with `cards` and `qa`.
5. **Photos**: `tibyan-norec-ch8-10` and `taysir-norec-jarh` wait for the user's photos in Drive `from-me/`; when the photos are there, catalogue them in `from-me.md` and set the item `ready`. If they are still missing on 28 Dec, put one short panel note asking for them.
6. A later recording or transcript that turns out to cover a norec passage wins: card it from the recording and drop the norec cards for that passage.

## 6. Engineering items

`eng` items in the queue say what they need (`needs`) and what done means (`done_when`). Work on one only when its needs are met. Test like the earlier sessions did (local build, Playwright, byte-compare of pages that should not change). Record the result in HANDOVER and close the item.

## 7. Asking the user

Ask only when the answer changes what gets built and a wrong guess would be costly to undo: design of a new kind of page, which edition or numbering to follow, what to drop or simplify, anything that contradicts a recorded decision. Do not ask about things you can test or decide from HANDOVER (code structure, file names, ids, retries).

To ask: `ArtifactData set` a document in `questions` with
`{"q": "<question, in Urdu if the user wrote in Urdu, else plain English>", "why": "<one line: what depends on it>", "options": ["<recommended> (recommended)", "<other>", ...], "asked": "<ISO time>", "by_run": "<date time>", "state": "open", "answer": ""}`.
Then carry on with other work; never wait inside a run. Mention the question in the run summary so the notification shows it. The run that later sees the answer applies it (section 2).

## 8. End of every run (also when stopping early)

1. Clear your remaining claims; push `queue.json`.
2. Prepend one line to `runs.md`: `- 8 Oct, 1:52 pm · 2 lessons (الأضحية 08-09, 08-10) · 14 cards · QA: 0 wrong rulings, 5 nits fixed · asked: 0 · next: الكراهية 08-30`.
3. Update HANDOVER section 4 (what is live) and section 8 (backlog) if they changed. Copy HANDOVER to the project doc `claude/HANDOVER.md` when the Projects tool is available.
4. `ArtifactData set` `status/now` (format in section 9).
5. Final message (it becomes the notification): 2–4 short lines — what went live, open questions for the user, anything the user must do (for example "Run the Wifaq Daily notebook today"). Times in 12-hour format.

## 9. Formats

`status/now`:
```json
{"updated": "8 Oct 2026, 1:52 pm", "last_run": "<one line as in runs.md>",
 "books": [{"name": "ہدایہ جلد رابع", "done": 19, "ready": 45, "redo": 20, "total": 84}],
 "user_todo": ["<short Urdu/English line>"], "next": "<what the next run will do>"}
```

`daily_config.json` (Drive, `Wifaq 1448/automation/`):
```json
{"updated": "...", "redo": [{"book": "ہدایہ جلد رابع", "file": "2025-08-16 الهدايه الرابع كتاب الكراهية.md"}],
 "repair_books": ["ہدایہ جلد رابع", "مشکوٰۃ المصابیح جلد اول"], "opus_books": ["ہدایہ جلد رابع"],
 "skip_books": ["ہدایہ جلد ثالث"]}
```

## 10. Never

- Never force-push, rewrite history, or delete anything in Drive, except moving consumed this-year recordings from input_audio to the trash (5a.4). Drive writes only inside `Wifaq 1448/automation/`.
- Never publish transcripts or OCR text in the public repo (the repo is public; `.cache/` is gitignored for that reason).
- Never add back what HANDOVER section 9 says was removed (original-file downloads, file picker, Drive time links).
- Never change the scheduled tasks themselves; ask the user through the panel if the schedule should change.
- Never run more than 4 sub-agents at once.
