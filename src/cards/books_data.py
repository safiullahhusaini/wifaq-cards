"""Tibyan, Baydawi, Taysir, Nukhba (lean flow, AUTOMATION 5b): gather a book's card files and place them under the
headings of its contents list.

Contents: src/cards/books/<slug>_toc.py, HEADINGS = [(page, level, title)] in book order (page may be None, e.g.
Baydawi where no page is known). Cards: src/cards/books/<slug>/<slug>_<key>.py (books/TEMPLATE.py). A card sits under
the heading whose title equals its `topic` (when a title occurs twice, the first one at or after the previous card's
heading in the same lesson); the page it shows is that heading's page (heading-level, not the card's own page).
Baydawi cards are ordered by `ayah` ("2:8-9") within their heading. Key = recording date ("2025-03-08", or
"2025-03-08-2" for a second recording on a date); all are last year's class.

build(slug) -> {"slug", "name", "lessons", "heads", "tops": [{slug, title, page_from, page_to, units, cards}], "cards", "gaps", "notes"}
"""
import glob, json, os, re, runpy, unicodedata

HERE = os.path.dirname(os.path.abspath(__file__))
BOOKS_DIR = os.path.join(HERE, "books")
MONTHS = ["جنوری", "فروری", "مارچ", "اپریل", "مئی", "جون", "جولائی", "اگست", "ستمبر", "اکتوبر", "نومبر", "دسمبر"]

# slug -> (name on the site, paper number on the home page); order = the home page's order within a paper
BOOKS = {
    "tibyan": ("التبیان فی علوم القرآن", "1"),
    "taysir": ("تیسیر مصطلح الحدیث", "1"),
    "nukhba": ("شرح نخبۃ الفکر", "1"),
    "baydawi": ("تفسیر بیضاوی", "2"),
}
# section labels per book (masala and dalil differ; the rest are shared)
LABELS = {
    "taysir": ("تعریف و حکم", "مثال و دلیل"),
    "nukhba": ("تعریف و حکم", "مثال و دلیل"),
    "tibyan": ("اصل بات", "دلیل و مثال"),
    "baydawi": ("تفسیر", "نحو، بلاغت، قراءت"),
}


def sections(slug):
    m, d = LABELS[slug]
    return [("tamheed", "تمہید"), ("masala", m), ("dalil", d), ("ikhtilaf", "اختلاف"), ("faida", "فائدہ")]


def nfc(s):
    return re.sub(r"\s+", " ", unicodedata.normalize("NFC", s or "")).strip()


def label_of(key):
    y, m, d = map(int, key[:10].split("-"))
    s = f"{d} {MONTHS[m - 1]} {y}" if d != 1 else f"یکم {MONTHS[m - 1]} {y}"
    return f"{s}، پچھلے سال کی کلاس"


def headings(slug):
    p = os.path.join(BOOKS_DIR, f"{slug}_toc.py")
    if not os.path.exists(p):
        return [], {}
    d = runpy.run_path(p)
    return [(pg, int(lv), nfc(t)) for pg, lv, t in d.get("HEADINGS", [])], d.get("SLUGS", {})


REPO = os.path.abspath(os.path.join(HERE, "..", ".."))


def web_parts(slug, key):
    """Opus copies of a lesson on this site: <slug>/audio/<key>.ogg, or <key>-p1.ogg, <key>-p2.ogg ... (starts in
    <slug>/audio/parts.json, written by src/colab/daily/publish_audio.py). -> [(file name, start seconds, path)]"""
    adir = os.path.join(REPO, slug, "audio")
    one = os.path.join(adir, f"{key}.ogg")
    if os.path.exists(one):
        return [(f"{key}.ogg", 0.0, one)]
    pat = re.compile(re.escape(key) + r"-p(\d{1,2})\.ogg$")
    parts = sorted((p for p in glob.glob(os.path.join(adir, f"{key}-p*.ogg")) if pat.search(os.path.basename(p))),
                   key=lambda p: int(pat.search(os.path.basename(p)).group(1)))
    known = {}
    pj = os.path.join(adir, "parts.json")
    if os.path.exists(pj):
        with open(pj, encoding="utf-8") as f:
            known = json.load(f)
    return [(os.path.basename(p), round(float(known.get(os.path.basename(p), 0.0)), 2), p) for p in parts]


def lesson_files(slug):
    # dated lessons first, then the no-recording files (AUTOMATION 5e): <slug>_norec_<item>.py, LESSON = None
    return (sorted(glob.glob(os.path.join(BOOKS_DIR, slug, f"{slug}_20*.py")))
            + sorted(glob.glob(os.path.join(BOOKS_DIR, slug, f"{slug}_norec_*.py"))))


NOREC_NOTE = "اس حصے کی ریکارڈنگ نہیں ہے۔ یہ کارڈ کتاب (اور حاشیے) سے بنے ہیں؛ تمہید Claude کی لکھی ہوئی ہے۔"


def ayah_key(a):
    m = re.fullmatch(r"\s*(\d+):(\d+)(?:-(\d+))?\s*", a or "")
    return (int(m.group(1)), int(m.group(2)), int(m.group(3) or m.group(2))) if m else (999, 999, 999)


def ayah_label(a):
    s, f, t = ayah_key(a)
    if s == 999:
        return None
    return f"آیت {f}" if f == t else f"آیات ⁦{f}–{t}⁩"


def build(slug):
    name = BOOKS[slug][0]
    heads, slugs = headings(slug)
    D = {"slug": slug, "name": name, "lessons": {}, "heads": heads, "tops": [], "cards": [], "gaps": [], "notes": []}
    files = lesson_files(slug)
    if not files:
        return D
    if not heads:
        raise ValueError(f"{slug}: card files exist but src/cards/books/{slug}_toc.py has no HEADINGS")
    by_title = {}
    for i, (_, _, t) in enumerate(heads):
        by_title.setdefault(t, []).append(i)
    cards, prev = [], 0      # prev: heading of the previous card (lessons in date order = book order)
    for f in files:
        d = runpy.run_path(f)
        key = d["LESSON"]
        norec = key is None and d.get("SOURCE") == "book"
        if norec:
            key = os.path.basename(f)[len(slug) + 1:-3]      # "norec_<item>", only used for notes and sorting
        if os.path.basename(f) != f"{slug}_{key}.py" or d.get("BOOK", slug) != slug:
            raise ValueError(f"{f}: BOOK/LESSON must match the file name {slug}_<LESSON>.py")
        if not norec:
          D["lessons"][key] = {"file": d.get("RECORDING") or f"{key}.m4a",
                             "minutes": float(d["MINUTES"]) if d.get("MINUTES") else None,
                             "id": "", "size_mb": None, "label": label_of(key), "source": "last-year"}
        wp = [] if norec else web_parts(slug, key)
        if wp:
            D["lessons"][key]["web"] = [{"src": f"audio/{n}", "start": st, "mb": round(os.path.getsize(fp) / 1e6, 1)} for n, st, fp in wp]
            D["lessons"][key]["web_mb"] = round(sum(os.path.getsize(fp) for _, _, fp in wp) / 1e6, 1)
        for n, c in enumerate(d["CARDS"]):
            hits = by_title.get(nfc(c.get("topic")))
            if not hits:
                raise ValueError(f"{f} card {n + 1}: topic «{c.get('topic')}» is not a heading of {slug}_toc.py")
            hi = next((h for h in hits if h >= prev), hits[0])
            prev = hi
            card = dict(c, lesson=key, head=hi, src=f"{os.path.basename(f)}#{n + 1}")
            if norec:
                card.update(lesson=None, ts=None, norec=c.get("norec") or NOREC_NOTE)
            cards.append(card)
        for where, text in d.get("GAPS", []):
            hits = by_title.get(nfc(where))     # a heading; else (a verse, a passage) the lesson's last card's heading
            D["gaps"].append({"lesson": key, "head": hits[0] if hits else (prev if d["CARDS"] else None),
                              "where": where, "text": text})
        D["notes"] += [(key, x) for x in d.get("NOTES", [])]

    def tsec(ts):
        return sum(int(x) * k for x, k in zip(ts.split(":"), (3600, 60, 1))) if ts and ts.count(":") == 2 else 0
    cards.sort(key=lambda c: (c["head"], ayah_key(c.get("ayah")) if slug == "baydawi" else (0,), c["lesson"] or "~", tsec(c.get("ts"))))
    D["cards"] = cards

    # top-level headings (the smallest level in the list); headings before the first one join it
    top = min(lv for _, lv, _ in heads)
    starts = [i for i, (_, lv, _) in enumerate(heads) if lv == top]
    if starts[0] != 0:
        starts[0] = 0
    used = set()
    for n, a in enumerate(starts):
        b = starts[n + 1] if n + 1 < len(starts) else len(heads)
        units = []
        for i in range(a, b):
            pg, lv, t = heads[i]
            units.append({"key": f"u{i - a}", "level": max(1, min(3, lv - top + 1)), "title": t, "page": pg, "i": i})
        for j, u in enumerate(units):
            nxt = next((heads[k][0] for k in range(u["i"] + 1, len(heads)) if heads[k][0] is not None), None)
            u["page_to"] = max(nxt - 1, u["page"]) if (u["page"] is not None and nxt is not None) else u["page"]
        key_of = {u["i"]: u["key"] for u in units}
        tc = [c for c in cards if a <= c["head"] < b]
        for c in tc:
            c["unit"] = key_of[c["head"]]
            pg = heads[c["head"]][0]
            c["pages"] = [pg] if pg is not None else []
        tg = [dict(g, unit=key_of[g["head"]]) for g in D["gaps"] if g["head"] is not None and a <= g["head"] < b]
        title = heads[a][2]
        s = slugs.get(title) or (f"p{heads[a][0]}" if heads[a][0] is not None else f"h{a + 1}")
        while s in used:
            s += "b"
        used.add(s)
        pages = [u["page"] for u in units if u["page"] is not None]
        D["tops"].append({"slug": s, "title": title, "page_from": min(pages) if pages else None,
                          "page_to": max(u["page_to"] for u in units if u["page"] is not None) if pages else None,
                          "units": units, "cards": tc, "gaps": tg})
    return D


if __name__ == "__main__":
    for slug in BOOKS:
        D = build(slug)
        print(f"== {slug}: {len(D['heads'])} headings, {len(D['cards'])} cards, {len(D['lessons'])} lessons")
        for t in D["tops"]:
            if t["cards"]:
                print(f"   {t['slug']:8} {t['title']} ({t['page_from']}–{t['page_to']}): {len(t['cards'])} cards")
