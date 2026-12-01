"""Mechanical checks for a Tibyan/Baydawi/Taysir/Nukhba card file (lean flow, 1 Dec 2026).

    python3 src/qa/mech_books.py <card file> [--windows] [--data /home/claude/wifaq-data]

Checks by code what QA need not read for: every U/R timestamp is a real transcript line (R on an «ع:» line),
cards in time order, each card's `start` heard near its ts, `topic` is a heading of the book's contents list
(Baydawi: `ayah` like 2:8-9), every line tagged, line timestamps inside the card's stretch, share of A lines.
--windows also writes .cache/pack/<book>-<lesson>/qa_windows.md: the transcript cut per card, for the QA agent.
Exit code 1 when an ERROR line was printed.
"""
import os, re, runpy, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "auto"))
import prep_pack as pp

try:
    from rapidfuzz import fuzz
    def sim(a, b): return fuzz.partial_ratio(a, b)
except ImportError:
    import difflib
    def sim(a, b):
        a, b = (a, b) if len(a) <= len(b) else (b, a)
        return max((difflib.SequenceMatcher(None, a, b[i:i + len(a)]).ratio() * 100
                    for i in range(0, max(1, len(b) - len(a) + 1), 3)), default=0)

AR = re.compile(r"[ً-ٰٟـ]")   # harakat, tatweel


def norm_ar(s):
    s = AR.sub("", pp.nfc(s))
    return s.replace("أ", "ا").replace("إ", "ا").replace("آ", "ا").replace("ى", "ي").replace("ة", "ه")


def main(argv):
    data = pp.DATA
    if "--data" in argv:
        i = argv.index("--data"); data = argv[i + 1]; argv = argv[:i] + argv[i + 2:]
    windows = "--windows" in argv
    path = [a for a in argv if not a.startswith("--")][0]
    d = runpy.run_path(path)
    slug, key, cards = d["BOOK"], d["LESSON"], d["CARDS"]
    item = next((i for i in pp.book_items(slug) if pp.item_key(i) == key), None)
    errs, warns = [], []
    if not item:
        print(f"ERROR no queue item for {slug} {key}"); return 1
    tp = pp.find_transcript(item, data)
    if not tp:
        print("ERROR transcript not found"); return 1
    body = pp.split(open(tp, encoding="utf-8").read())[1]
    st = pp.stamps(body)
    heads = {pp.nfc(h) for _, _, h in pp.toc(slug)}
    n_lines = n_a = 0
    last = -1
    starts = [pp.secs(c["ts"]) if c.get("ts") in st else None for c in cards]
    for k, c in enumerate(cards, 1):
        tag = f"card {k} ({c.get('ts')})"
        for f in ("ts", "title", "start", "topic"):
            if not c.get(f):
                errs.append(f"{tag}: empty {f}")
        if c.get("ts") not in st:
            errs.append(f"{tag}: card ts is not a transcript line")
        else:
            s0 = pp.secs(c["ts"])
            if s0 < last:
                warns.append(f"{tag}: starts before the previous card")
            last = s0
            near = " ".join(v.replace("ع:", "") for t, v in st.items() if "ع:" in v and abs(pp.secs(t) - s0) <= 180)
            if c.get("start") and near and sim(norm_ar(c["start"]), norm_ar(near)) < 75:
                warns.append(f"{tag}: `start` not found in the «ع:» lines within 3 min")
        if heads and pp.nfc(c.get("topic")) not in heads:
            errs.append(f"{tag}: topic «{c.get('topic')}» is not a heading of {slug}_toc.py")
        if slug == "baydawi" and not re.fullmatch(r"\d{1,3}:\d{1,3}(-\d{1,3})?", c.get("ayah") or ""):
            errs.append(f"{tag}: ayah must look like 2:8-9")
        lo = (starts[k - 1] or 0) - 90
        hi = next((s for s in starts[k:] if s is not None), 10 ** 6) + 180
        for sec in ("tamheed", "masala", "dalil", "ikhtilaf", "faida", "lughat"):
            for row in c.get(sec) or []:
                text, tags = (row[0], row[-1]) if sec != "lughat" else (row[0] + " = " + row[1], row[-1])
                n_lines += 1
                if not tags:
                    errs.append(f"{tag} {sec}: untagged line «{text[:40]}»")
                for t in tags:
                    if t["t"] == "a":
                        n_a += 1
                    elif t["t"] in ("u", "r"):
                        if t["v"] not in st:
                            errs.append(f"{tag} {sec}: {t['t'].upper()}({t['v']}) is not a transcript line")
                        else:
                            if t["t"] == "r" and "ع:" not in st[t["v"]]:
                                warns.append(f"{tag} {sec}: R({t['v']}) is not an «ع:» line")
                            if starts[k - 1] is not None and not lo <= pp.secs(t["v"]) <= hi:
                                warns.append(f"{tag} {sec}: {t['v']} lies outside this card's stretch")
                    else:
                        errs.append(f"{tag} {sec}: unknown tag {t}")
    for e in errs:
        print("ERROR", e)
    for w in warns:
        print("WARN ", w)
    print(f"{len(cards)} cards · {n_lines} lines · {n_a} A-tagged · {len(d.get('GAPS', []))} gaps · {len(d.get('NOTES', []))} notes"
          f" · {len(errs)} errors · {len(warns)} warnings")
    if windows:
        out, keys = [], sorted(st, key=pp.secs)
        for k, c in enumerate(cards):
            a = starts[k] or 0
            b = next((s for s in starts[k + 1:] if s is not None), 10 ** 6)
            out += [f"## card {k + 1} · {c.get('ts')} · {c.get('title')}"] + \
                   [f"[{t}] {st[t]}" for t in keys if a <= pp.secs(t) < b] + [""]
        wd = os.path.join(pp.REPO, ".cache", "pack", f"{slug}-{key}")
        os.makedirs(wd, exist_ok=True)
        open(os.path.join(wd, "qa_windows.md"), "w", encoding="utf-8").write("\n".join(out))
        print("windows:", os.path.join(wd, "qa_windows.md"))
    return 1 if errs else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
