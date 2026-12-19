#!/usr/bin/env python3
"""Checks drafted Mishkat cards (wifaq-data mishkat/cards/<slug>.json) by code: sequence, fields, lengths, and
no run of 12+ words copied from the scanned commentary (copyright rule, AUTOMATION 5d).
    python3 src/qa/mech_mishkat.py <cards.json> <wifaq-data> [first] [last]"""
import json, os, re, sys

def words(s):
    return re.findall(r"\w+", re.sub(r"[\u064B-\u065F\u0670]", "", s))

def main(path, data, first=1, last=10**6):
    raw = json.load(open(path, encoding="utf-8")); raw = raw["cards"] if isinstance(raw, dict) else raw
    cards = [c for c in raw if first <= c["n"] <= last]
    errs, prev = [], None
    for c in cards:
        n = c["n"]
        if prev and n != prev + 1: errs.append((n, "number gap after", prev))
        prev = n
        for f in ("title", "tarjuma", "ar", "ref", "lughat"):
            if not c.get(f): errs.append((n, "missing", f))
        if len(c.get("tashreeh", [])) > 4: errs.append((n, "more than 4 tashreeh lines"))
        lo, hi = c.get("pdf_pages", [1, 0])
        src = []
        for p in range(lo, hi + 1):
            f = os.path.join(data, "refs/mazahir-haq/ocr/v1", f"p{p:04d}.md")
            if os.path.exists(f): src += words(open(f, encoding="utf-8").read())
        grams = {tuple(src[i:i + 12]) for i in range(len(src) - 11)}
        lines = [t["line"] if isinstance(t, dict) else t for t in c.get("tashreeh", [])]
        for label, text in [("tarjuma", c.get("tarjuma", ""))] + [(f"tashreeh {i + 1}", t) for i, t in enumerate(lines)]:
            w = words(text)
            if any(tuple(w[i:i + 12]) in grams for i in range(len(w) - 11)):
                errs.append((n, "12+ words copied from the book", label))
    print(f"{len(cards)} cards, {len(errs)} problems")
    for x in errs: print(*x)

if __name__ == "__main__":
    a = sys.argv[1:]
    main(a[0], a[1], *map(int, a[2:]))
