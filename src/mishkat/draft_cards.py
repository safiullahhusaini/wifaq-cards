#!/usr/bin/env python3
"""Draft Mishkat cards from Mazahir Haq OCR with Gemini (AUTOMATION 5d.2), kitab by kitab.
Runs in GitHub Actions (mishkat.yml, task=cards). Everything it writes stays in the PRIVATE repo wifaq-data.

    draft_cards.py --data <wifaq-data> --kitab "كتاب الإيمان" --slug iman --first 11 [--per 3] [--budget 30] [--locate-only]

Arabic: the OpenITI Shamela text (refs/mishkat-arabic; numbering as on the hifz page). The Mazahir Haq scans
number differently, so each hadith's pages are found by matching its Arabic in the OCR, in order.
Output: mishkat/cards/<slug>.json {"cards": [...]}, added to on every run; hadith already there are skipped.
A night run checks the cards (Claude) before any of them is published."""
import argparse, json, os, re, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
ARABIC = "refs/mishkat-arabic/0741KhatibTabrizi.MishkatMasabih.Shamela0008360-ara1"
VOLS = {"1": 2}  # printed page = PDF page - this

PROMPT = """You are drafting Urdu study cards for madrasa students from the commentary «مظاہر حق جدید» on Mishkat al-Masabih.
Below are (A) the Arabic of a few hadith with their numbers, and (B) the OCR text of the commentary pages (each page starts with its PDF page number; the printed book page = PDF page - 2).
The commentary numbers the hadith differently from (A): match each hadith by its Arabic words, not by its number.
Work on ONE hadith at a time, using only the commentary that stands under that hadith.
Return a JSON array with one object per hadith in (A), in order:
{"n": <number from (A)>, "title": "short Urdu heading", "tarjuma": "plain Urdu translation of the Arabic, in your own words",
 "tashreeh": [{"line": "one short Urdu line: a main point of Mazahir Haq's explanation", "anchor": "4 to 8 words copied exactly from (B) that show the point", "page": <PDF page of the anchor>}],
 "lughat": [["hard Arabic word from the hadith", "Urdu meaning"]],
 "ref": "ج1 ص<printed page or range>", "notes": "anything doubtful: OCR unclear, hadith not found in these pages; else empty"}
Rules:
- COPYRIGHT: the book is in print and the cards are public. Translate tarjuma from the Arabic in (A) yourself; do NOT copy or lightly reword the book's translation. Translate every sentence, adding nothing. Write tarjuma and tashreeh lines freshly in your own words; never copy more than a short phrase (under 10 words in a row) into them.
- At most 4 tashreeh lines and 3 to 8 lughat. Include the book's main conclusion about the hadith.
- Faithful only: every point must come from the commentary under that hadith. Add nothing from your own knowledge.
- Keep every attribution exactly as the book gives it (who holds which view); never state one scholar's view as settled.
- If the commentary does not explain a hadith (for example a second narration), give an empty tashreeh and say so in notes.
- Plain Urdu, short sentences. Output only the JSON."""


def norm(s):
    s = re.sub(r"[\u0610-\u061A\u064B-\u065F\u0670\u06D6-\u06ED\u0640]", "", s)
    for a, b in (("أ", "ا"), ("إ", "ا"), ("آ", "ا"), ("ٱ", "ا"), ("ى", "ي"), ("ی", "ي"), ("ے", "ي"), ("ک", "ك"),
                 ("ہ", "ه"), ("ۃ", "ه"), ("ة", "ه"), ("ھ", "ه"), ("ۂ", "ه")):
        s = s.replace(a, b)
    return " ".join(re.findall(r"[\u0621-\u064A]+", s))


def arabic(data):
    """[{n, kitab, bab, fasl, ar}] in book order."""
    out, kitab, bab, fasl, cur = [], None, None, None, None
    for l in open(os.path.join(data, ARABIC), encoding="utf-8"):
        l = l.rstrip("\n")
        if l.startswith("### |"):
            t = l.lstrip("#| ").strip()
            m = re.match(r"^(\d+)\s*-", t)
            if m:
                cur = {"n": int(m.group(1)), "kitab": kitab, "bab": bab, "fasl": fasl, "ar": ""}
                out.append(cur); continue
            if t.startswith("["): continue
            cur = None
            if t.startswith("كتاب"): kitab, bab, fasl = t, None, None
            elif t.startswith("باب"): bab, fasl = t, None
            elif "الفصل" in t[:12]: fasl = t
            continue
        if cur is not None and (l.startswith("#") or l.startswith("~~")):
            s = re.sub(r"ms\d+|PageV\d+P\d+|\[\d+\]|\((صحيح|ضعيف|حسن|لم تتم دراسته)[^)]*\)", "", l.lstrip("#~ ")).strip()
            if s: cur["ar"] = (cur["ar"] + " " + s).strip()
    return out


def key(h):
    """The words of the hadith used to find it: from the first quote mark (the matn) if there is one."""
    ar = h["ar"]
    i = ar.find("«")
    matn = ar[i:] if i >= 0 and len(norm(ar[i:])) >= 40 else ar
    return norm(matn)[:90]


def locate(hadith, pages):
    """{n: PDF page where its Arabic starts, or None}. Searches forward from the last hit."""
    from rapidfuzz import fuzz
    nums = sorted(pages)
    text = {p: norm(pages[p]) for p in nums}
    at, last = {}, 0
    for h in hadith:
        k, best = key(h), (0, None)
        window = [i for i in range(last, min(last + 25, len(nums)))]
        for i in window:
            p = nums[i]
            t = text[p] + " " + (text[nums[i + 1]][:200] if i + 1 < len(nums) else "")
            sc = fuzz.partial_ratio(k, t) if len(k) >= 20 else 0
            if sc > best[0] + 2: best = (sc, i)
        if best[0] >= 78:
            last = best[1]; at[h["n"]] = nums[best[1]]
        else:
            at[h["n"]] = None
    return at


def main():
    a = argparse.ArgumentParser()
    a.add_argument("--data", required=True); a.add_argument("--kitab", default="كتاب الإيمان"); a.add_argument("--slug", default="iman")
    a.add_argument("--first", type=int, default=11); a.add_argument("--per", type=int, default=3); a.add_argument("--budget", type=int, default=30)
    a.add_argument("--models", default="gemini-3.8-flash,gemini-3.7-flash,gemini-3.6-flash")
    a.add_argument("--locate-only", action="store_true")
    a = a.parse_args()
    hadith = [h for h in arabic(a.data) if h["kitab"] == a.kitab]
    if not hadith: sys.exit(f"no hadith under {a.kitab}")
    ocr = os.path.join(a.data, "refs/mazahir-haq/ocr/v1")
    pages = {int(f[1:5]): open(os.path.join(ocr, f), encoding="utf-8").read() for f in os.listdir(ocr) if re.match(r"p\d{4}\.md$", f)}
    first_page = next((p for p in sorted(pages) if norm(a.kitab) in norm(pages[p][:400])), min(pages))
    pages = {p: t for p, t in pages.items() if p >= first_page}
    at = locate(hadith, pages)
    found = sum(1 for v in at.values() if v)
    prev = first_page
    for h in hadith:  # a second narration the search cannot find sits under the hadith before it
        at[h["n"]] = at[h["n"]] or prev
        prev = at[h["n"]]
    print(f"{a.kitab}: {len(hadith)} hadith ({hadith[0]['n']}-{hadith[-1]['n']}), {found} located in the OCR from PDF p.{first_page}", flush=True)
    out = os.path.join(a.data, "mishkat", "cards", a.slug + ".json")
    cards = json.load(open(out, encoding="utf-8"))["cards"] if os.path.exists(out) else []
    have = {c["n"] for c in cards}
    todo = [h for h in hadith if h["n"] >= a.first and h["n"] not in have]
    if a.locate_only:
        print(" ".join(f"{h['n']}:{at[h['n']]}" for h in hadith)); return

    from ocr_pages import clients
    from google.genai import types
    calls, dead = 0, set()
    last_page = max(pages)
    for i in range(0, len(todo), a.per):
        if calls >= a.budget: break
        chunk = todo[i:i + a.per]
        lo = at[chunk[0]["n"]]
        after = [at[h["n"]] for h in hadith if h["n"] > chunk[-1]["n"]]
        hi = min(after[0] if after else last_page, lo + 9)
        if not after and hi >= last_page: break  # the OCR has not reached the end of this stretch yet
        content = (PROMPT + "\n\n(A) HADITH\n" + "\n\n".join(f"### {h['n']}\n{h['ar']}" for h in chunk) + "\n\n(B) COMMENTARY\n"
                   + "\n".join(f"===== PDF page {p} =====\n{pages[p]}" for p in range(lo, hi + 1) if p in pages))
        got = None
        for m in a.models.split(","):
            for lab, c in clients():
                if got or lab + m in dead or calls >= a.budget: continue
                calls += 1
                try:
                    r = c.models.generate_content(model=m, contents=[content], config=types.GenerateContentConfig(
                        temperature=0.2, max_output_tokens=32768, response_mime_type="application/json",
                        http_options=types.HttpOptions(timeout=600000)))
                    got = json.loads(r.text); assert isinstance(got, list) and got
                    who = lab + m
                except Exception as e:
                    got = None
                    print(f"  {lab}{m}: {str(e)[:160]}", flush=True)
                    if any(x in str(e) for x in ("429", "404", "403", "RESOURCE_EXHAUSTED")): dead.add(lab + m)
                    time.sleep(5)
        if not got: break
        by_n = {h["n"]: h for h in chunk}
        for c in got:
            h = by_n.get(c.get("n"))
            if not h: continue
            for t in c.get("tashreeh", []):
                t["anchor_found"] = norm(t.get("anchor", "")) != "" and any(norm(t["anchor"]) in norm(pages.get(p, "")) for p in range(lo, hi + 1))
            c.update(ar=h["ar"], bab=h["bab"], fasl=h["fasl"], pdf_pages=[lo, hi], model=who)
            cards.append(c)
        cards.sort(key=lambda c: c["n"])
        os.makedirs(os.path.dirname(out), exist_ok=True)
        json.dump({"kitab": a.kitab, "cards": cards}, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print(f"  {who}: hadith {chunk[0]['n']}-{chunk[-1]['n']} (PDF {lo}-{hi})", flush=True)
    print(f"{len(cards)} cards in {out} · {calls} requests", flush=True)


if __name__ == "__main__":
    sys.path.insert(0, HERE)
    main()
