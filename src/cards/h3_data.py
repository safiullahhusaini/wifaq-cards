"""Hidaya 3: gather every lesson's cards (h3/h3_<key>.py), place them in Bushra vol 5 (printed pages), and split them
by kitab -> bab/fasl in book order. Positions are Bushra vol-5 printed pages (+ fraction); since 6 Nov 2026 the pages
shown are the colleagues' 4-vol edition, interpolated linearly between the headings of h3_toc.COLLEAGUE (each card
also shows its Bushra page).

Lesson keys: this year's class = "<date>-1448" (e.g. 2026-07-11-1448), last year's = "<date>" (e.g. 2025-02-22),
plus an optional "-<suffix>" for a second recording on one date. Audio: <repo>/hidaya3/audio/<key>.ogg, or
<key>-1.ogg, <key>-2.ogg … (split; starts from audio/parts.json, else summed durations), as on hidaya4.

build() -> {"lessons": {...}, "kitabs": [ {slug, title, page_from, page_to, units, cards, gaps} ]}
"""
import glob, json, math, os, re, runpy

HERE = os.path.dirname(os.path.abspath(__file__))
import h3_pagemap as pm
import h3_toc

pm.set_running(h3_toc.RUNNING)
pm.set_running(h3_toc.RUNNING6, vol6=True)
MONTHS = ["جنوری", "فروری", "مارچ", "اپریل", "مئی", "جون", "جولائی", "اگست", "ستمبر", "اکتوبر", "نومبر", "دسمبر"]
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
AUDIO_DIR = os.path.join(REPO, "hidaya3", "audio")
SOURCES = {"this-year": "اس سال کی کلاس", "last-year": "پچھلے سال کی کلاس"}
V5 = "٥"
V6 = "٦"
V6BASE = pm.V6     # vol-6 positions = 1000 + printed page (cards give `v6`, the printed page)


def v5_label(a, b):
    """Bushra label for positions a..b (v5 printed pages, or V6BASE + printed page for vol 6)."""
    vol, off = (V6, V6BASE) if a >= V6BASE else (V5, 0)
    a, b = a - off, b - off
    return f"بشریٰ ج{vol} ص {a}" if a == b else f"بشریٰ ج{vol} ص {a}–{b}"


def label_of(key, source):
    y, m, d = map(int, key[:10].split("-"))
    s = f"{d} {MONTHS[m - 1]} {y}" if d != 1 else f"یکم {MONTHS[m - 1]} {y}"
    return f"{s}، {SOURCES[source]}"


def _dur(path):
    import subprocess
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path],
                       capture_output=True, text=True)
    return float(r.stdout.strip() or 0)


def web_parts(key, all_keys):
    one = os.path.join(AUDIO_DIR, f"{key}.ogg")
    if os.path.exists(one):
        return [(f"{key}.ogg", 0.0, one)]
    pat = re.compile(re.escape(key) + r"-p?(\d{1,2})\.ogg$")    # parts are 1–2 digits, so 2025-07-11 never takes 2025-07-11-1448
    others = {f"{k}.ogg" for k in all_keys if k != key}
    parts = sorted((p for p in glob.glob(os.path.join(AUDIO_DIR, f"{key}-*.ogg"))
                    if pat.search(os.path.basename(p)) and os.path.basename(p) not in others),
                   key=lambda p: int(pat.search(os.path.basename(p)).group(1)))
    known = {}
    pj = os.path.join(AUDIO_DIR, "parts.json")
    if os.path.exists(pj):
        with open(pj, encoding="utf-8") as f:
            known = json.load(f)
    out, start = [], 0.0
    for p in parts:
        name = os.path.basename(p)
        st = float(known.get(name, start))
        out.append((name, round(st, 2), p))
        start = st + _dur(p)
    return out


# ---- headings in book order: (position, level, title, page)
_TOC_ALL = list(h3_toc.TOC) + [(h[0], h[1], h[2] + V6BASE, *h[3:]) for h in h3_toc.TOC6]     # vol 5, then vol 6 (positions 1000 + page)
_COL_ALL = list(h3_toc.COLLEAGUE) + list(h3_toc.COLLEAGUE6)
_HPOS = [pm.heading_pos(h[2], h[3], h[4] if len(h) > 4 else None) for h in _TOC_ALL]


def _anchors(pairs):
    """sorted (position, colleagues' page) anchors; equal positions keep the first page"""
    out = []
    for x, y in sorted(set(pairs)):
        if not out or x > out[-1][0] + 1e-9:
            out.append((x, y))
    return out


# anchors position -> colleagues' page (headings + end of each volume's matn), one list per volume
_N5 = len(h3_toc.TOC)
_A = _anchors(list(zip(_HPOS[:_N5], h3_toc.COLLEAGUE)) + [(h3_toc.LAST_TEXT_PAGE + 1.0, h3_toc.COLLEAGUE_END)])
_A6 = _anchors(list(zip(_HPOS[_N5:], h3_toc.COLLEAGUE6)) + [(V6BASE + h3_toc.LAST_TEXT_PAGE6 + 1.0, h3_toc.COLLEAGUE6_END)])


def colleague(pos):
    """position -> colleagues' page as a float (linear between heading anchors of its volume)."""
    A = _A6 if pos >= V6BASE else _A
    if pos <= A[0][0]:
        (x0, y0), (x1, y1) = A[0], A[1]
    elif pos >= A[-1][0]:
        (x0, y0), (x1, y1) = A[-2], A[-1]
    else:
        i = next(k for k in range(1, len(A)) if A[k][0] >= pos)
        (x0, y0), (x1, y1) = A[i - 1], A[i]
    return y0 + (pos - x0) * (y1 - y0) / (x1 - x0)


HEADS = sorted(((pos, i, h[0], h[1], _COL_ALL[i]) for i, (pos, h) in enumerate(zip(_HPOS, _TOC_ALL))))
HEADS = [(pos, lv, t, p) for pos, _, lv, t, p in HEADS]


def unit_of(pos):
    """-> (kitab, bab, fasl, page of the unit's heading) for a position."""
    kitab = bab = fasl = None
    kp = bp = fp = None
    for o, level, title, p in HEADS:
        if o > pos + 1e-6:
            break
        if level == 1:
            kitab, bab, fasl, kp, bp, fp = title, None, None, p, None, None
        elif level == 2:
            bab, fasl, bp, fp = title, None, p, None
        else:
            fasl, fp = title, p
    return kitab, bab, fasl, (fp or bp or kp)


def pages_from(lo, hi, floor_page=None):
    """v5 positions lo..hi -> list of colleagues' pages."""
    a = math.floor(colleague(lo) + 1e-6)
    b = max(a, math.floor(colleague(hi) - 1e-6))
    if floor_page:
        a = max(a, floor_page); b = max(b, a)
    return list(range(a, b + 1))


def plabel(ps):
    return str(ps[0]) if len(ps) == 1 else f"{ps[0]}–{ps[-1]}"


def convert_tags(items, lo, hi):
    """K5(v5 page) -> the site's book-page chip in colleagues' pages (that v5 page, clipped to the card's range)."""
    out = []
    for it in items or []:
        *head, ss = it
        new = []
        for s in ss:
            if s.get("t") in ("k5", "k6"):
                p = int(s["v"]) + (V6BASE if s["t"] == "k6" else 0)
                a, b = max(lo, p), min(hi, p + 1.0)
                if a >= b:
                    a, b = p, p + 1.0
                new.append({"t": "k", "v": plabel(pages_from(a, b))})
            else:
                new.append(s)
        out.append((*head, new))
    return out


def lesson_files():
    return sorted(glob.glob(os.path.join(HERE, "h3", "h3_20*.py")))


def norec_files():
    return sorted(glob.glob(os.path.join(HERE, "h3", "h3_norec_*.py")))


def lesson_cards():
    cards, gaps, notes, meta = [], [], [], {}
    for f in lesson_files() + norec_files():
        d = runpy.run_path(f)
        key = d["LESSON"]
        if key is None:      # no recording (h3_norec_*.py, AUTOMATION 5e): cards from the book + footnotes, shown as «ریکارڈنگ نہیں»
            if not os.path.basename(f).startswith("h3_norec_"):
                raise ValueError(f"{f}: LESSON = None only in h3_norec_*.py")
        else:
            if os.path.basename(f) != f"h3_{key}.py":
                raise ValueError(f"{f}: LESSON = {key!r} must match the file name h3_<LESSON>.py")
            src = d.get("SOURCE", "this-year" if key.split("-")[3:4] == ["1448"] else "last-year")
            if src not in SOURCES:
                raise ValueError(f"{f}: SOURCE must be one of {list(SOURCES)}")
            meta[key] = {"source": src, "file": d.get("RECORDING", ""), "minutes": d.get("MINUTES")}
        for i, c in enumerate(d["CARDS"]):
            vb = V6BASE if "v6" in c else 0        # vol-6 cards give `v6` (+ `v6_end`, `v6_frac`, `v6_end_frac`), positions 1000 + page
            vk = "v6" if vb else "v5"
            lo, hit = pm.pos_of(int(c[vk]) + vb, c.get("start"), c.get(vk + "_frac") or 0.0)
            ve, vf = int(c.get(vk + "_end") or c[vk]) + vb, c.get(vk + "_end_frac")
            hi = ve + (1.0 if vf is None else vf)
            if hi <= lo + 0.05:
                hi = lo + 0.25
            v5a = hit[1] if hit else int(c[vk]) + vb
            card = dict(c)
            card.update(lesson=key, off=lo, end=hi, src=f"{os.path.basename(f)}#{i + 1}", found=bool(hit),
                        v5a=v5a, v5b=max(v5a, ve if (vf is None or vf > 0.02) else ve - 1))
            for k in ("tamheed", "masala", "dalil", "ikhtilaf", "faida", "lughat"):
                card[k] = convert_tags(c.get(k), lo, hi)
            cards.append(card)
        for rng, text in d.get("GAPS", []):
            if not re.match(r"\s*v[56]", rng):
                continue
            gb = V6BASE if rng.strip().startswith("v6") else 0
            plain = re.sub(r"\([^)]*\)", " ", re.sub(r"^\s*v[56]\s*", "", rng))
            nums = [int(x) for x in re.findall(r"(?<![\d.])\d{1,4}(?![\d.])", plain)]
            if nums:
                a, b = nums[0] + gb, nums[-1] + gb
                gaps.append({"lesson": key, "off": a, "end": b + 1.0, "mid": (a + b + 1) / 2, "v5": (a, b), "text": text})
        notes += [(key, n) for n in d.get("NOTES", [])]
    return cards, gaps, notes, meta


def build():
    cards, gaps, notes, meta = lesson_cards()
    cards.sort(key=lambda c: c["off"])
    for n, c in enumerate(cards):
        kitab, bab, fasl, upage = unit_of(c["off"])
        c["kitab"], c["bab"], c["fasl"] = kitab, bab, fasl
        nxt = cards[n + 1]["off"] if n + 1 < len(cards) else None
        hi = c["end"]
        if nxt is not None and abs(nxt - hi) < 0.3:      # neighbours touch: don't double-claim a page
            hi = nxt
        nh = next((o for o, *_ in HEADS if o > c["off"] + 1e-6), None)
        if nh is not None and hi > nh:
            hi = nh
        c["pages"] = pages_from(c["off"], hi, upage)
    keys = sorted({c["lesson"] for c in cards if c["lesson"]})
    lessons = {}
    for key in keys:
        M = meta[key]
        L = {"file": M["file"] or f"{key}.m4a", "minutes": float(M["minutes"]) if M.get("minutes") else None,
             "id": "", "size_mb": None, "label": label_of(key, M["source"]), "source": M["source"]}
        parts = web_parts(key, keys)
        if parts:
            L["web"] = [{"src": f"audio/{name}", "start": st, "mb": round(os.path.getsize(fp) / 1e6, 1)} for name, st, fp in parts]
            L["web_mb"] = round(sum(os.path.getsize(p) for _, _, p in parts) / 1e6, 1)
            L["_files"] = {f"audio/{name}": p for name, _, p in parts}
        lessons[key] = L
    kitabs = []
    toc = _TOC_ALL
    CP = _COL_ALL
    for i, (level, title, _v5page, *_) in enumerate(toc):
        if level != 1:
            continue
        page = CP[i]
        nxt = next((CP[j] for j in range(i + 1, len(toc)) if toc[j][0] == 1), h3_toc.COLLEAGUE6_END)
        units = []
        for j in range(i, len(toc)):
            lv, t = toc[j][0], toc[j][1]
            if lv == 1 and t != title:
                break
            units.append({"key": "u0" if lv == 1 else f"u{len(units)}", "level": lv, "title": t, "page": CP[j]})
        for j, u in enumerate(units):
            u["page_to"] = max((units[j + 1]["page"] if j + 1 < len(units) else nxt) - 1, u["page"])
        kc = [c for c in cards if c["kitab"] == title]
        for c in kc:
            unit = c["fasl"] or c["bab"] or c["kitab"]
            c["unit"] = next(u["key"] for u in units if u["title"] == unit)
        kg = []
        for g in gaps:
            k, b, f, up = unit_of(g["off"] + 0.01)
            if k == title:
                ps = pages_from(g["off"], g["end"], up)
                kg.append({"unit": next(u["key"] for u in units if u["title"] == (f or b or k)),
                           "pages": plabel(ps), "page_list": ps, "v7": v5_label(*g["v5"]), "text": g["text"],
                           "lesson": g["lesson"]})
        kitabs.append({"slug": h3_toc.SLUGS.get(title, f"k{page}"), "title": title, "page_from": page, "page_to": nxt - 1,
                       "units": units, "cards": kc, "gaps": kg})
    return {"lessons": lessons, "kitabs": kitabs, "notes": notes}


if __name__ == "__main__":
    D = build()
    for o, lv, t, p in HEADS:
        print(f"  {o:8.3f} {'  ' * (lv - 1)}{t}")
    for k in D["kitabs"]:
        if not k["cards"]:
            continue
        print(f"== {k['title']} ({k['slug']}) {k['page_from']}–{k['page_to']}: {len(k['cards'])} cards, {len(k['gaps'])} gaps")
        for c in k["cards"]:
            print(f"   {plabel(c['pages']):>9}  {c['lesson'] or '':16} {c.get('ts') or '':8} {c['unit']} v5 {c['v5a']}–{c['v5b']} "
                  f"{'' if c['found'] else '(start not found)'} {c['title'][:50]}")
