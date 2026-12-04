"""Past-paper marks (eng-papers-all, 5 Dec 2026): which topics the Wifaq papers asked, on every book's pages.

Source of every mark: src/data/past_paper_tiers.md (tier A = asked in 3+ exams, B = 1–2, C = never; years 1430–1441
and 1447; 1442–1446 missing). Per book, src/data/papers_<slug>.json maps those topics to the book's own headings:
  {"book", "paper", "source", "tier", "exams", "parts": [{title, tier, exams, headings}],
   "topics": [{topic, tier, years, gist, headings, cover?, taysir_headings?}], "doubtful": [...], "unmatched": [...]}
  headings: exact heading texts of the book's toc (books/<slug>_toc.py, h3_toc.TOC titles); a text that occurs twice
  is written "text @<page>"; Baydawi: ayah ranges "2:6-7" (matched against each card's `ayah`).
  cover: "subtree" (default: the heading and every heading under it, for the cards) or "self" (only that heading's own
  cards, e.g. a kitab's opening masala). taysir_headings (Nukhba only): the same topic in Taysir, shown there as
  «نخبہ کے پرچوں میں» (same paper, Taysir is in the syllabus only since 1447).
check() re-reads past_paper_tiers.md and reports any topic whose tier or years differ from it (never invent a year).

Used by books_site.py and h3_site.py on every build, so new cards get their marks by themselves:
  heads_marks(slug, heads) -> {heading index: [mark]}, mark = {"k": "own"|"nukhba", "t": tier, "y": [years], "n": topic, "g": gist}
  EDITS: kitab_template.html string edits (chip on the toc rows, badge + gist on the cards).
"""
import json, os, re, sys, unicodedata

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.abspath(os.path.join(HERE, "..", "data"))
TIERS_MD = os.path.join(DATA, "past_paper_tiers.md")
UD = "۰۱۲۳۴۵۶۷۸۹"
LEGEND = ("پچھلے پرچوں کے نشان: «★ A» = تین یا زیادہ امتحانوں میں آیا، «B» = ایک دو بار، جس عنوان پر نشان نہیں وہ کبھی نہیں آیا (C)۔ "
          "سال 1430–1441 اور 1447 کے پرچوں سے («الجواب للموقوف علیہ» اور 1447 کا پرچہ)؛ 1442–1446 کے پرچے دستیاب نہیں۔")


def nfc(s):
    return re.sub(r"\s+", " ", unicodedata.normalize("NFC", s or "")).strip()


def udigits(s):
    return "".join(UD[int(ch)] if ch.isdigit() and ch.isascii() else ch for ch in str(s))


def years_text(ys):
    return "، ".join(udigits(y) for y in ys)


def load(slug):
    p = os.path.join(DATA, f"papers_{slug}.json")
    if not os.path.exists(p):
        return None
    with open(p, encoding="utf-8") as f:
        return json.load(f)


def _mark(t, kind):
    return {"k": kind, "t": t["tier"], "y": list(t["years"]), "n": t["topic"], "g": t.get("gist") or ""}


def _index(heads):
    """heads: [(page, level, title)] -> {"title": [i], "title @page": [i]}"""
    ix = {}
    for i, (pg, _, t) in enumerate(heads):
        ix.setdefault(nfc(t), []).append(i)
        ix.setdefault(f"{nfc(t)} @{pg}", []).append(i)
    return ix


def _subtree(heads, i):
    lv = heads[i][1]
    out = [i]
    for j in range(i + 1, len(heads)):
        if heads[j][1] <= lv:
            break
        out.append(j)
    return out


def _place(heads, entries, kind, key, rows, cards):
    ix = _index(heads)
    for t in entries:
        for h in t.get(key) or []:
            hits = ix.get(nfc(h))
            if not hits:
                print(f"papers: heading «{h}» ({t['topic']}) not in the contents list", file=sys.stderr)
                continue
            if len(hits) > 1 and "@" not in h:
                print(f"papers: heading «{h}» occurs {len(hits)} times; write it as «{h} @<page>»", file=sys.stderr)
            i = hits[0]
            m = _mark(t, kind)
            rows.setdefault(i, []).append(m)
            for j in (_subtree(heads, i) if t.get("cover", "subtree") == "subtree" else [i]):
                lst = cards.setdefault(j, [])
                if not any(x["n"] == m["n"] and x["k"] == kind for x in lst):
                    lst.append(m)


def heads_marks(slug, heads):
    """-> (rows, cards): rows = {i: marks} for the contents rows (only the headings named in the json);
    cards = {i: marks} for the cards under heading i (named heading + its subtree, unless cover = self)."""
    rows, cards = {}, {}
    P = load(slug)
    if P:
        _place(heads, P["topics"], "own", "headings", rows, cards)
    if slug == "taysir":
        N = load("nukhba")
        if N:
            _place(heads, N["topics"], "nukhba", "taysir_headings", rows, cards)
    return rows, cards


def ayah_marks(slug, ayah):
    """Baydawi: marks of the topics whose ayah range overlaps the card's `ayah` ("2:8-9")."""
    P = load(slug)
    m = re.fullmatch(r"\s*(\d+):(\d+)(?:-(\d+))?\s*", ayah or "")
    if not P or not m:
        return []
    s, a, b = int(m.group(1)), int(m.group(2)), int(m.group(3) or m.group(2))
    out = []
    for t in P["topics"]:
        for h in t.get("headings") or []:
            r = re.fullmatch(r"\s*(\d+):(\d+)(?:-(\d+))?\s*", h)
            if r and int(r.group(1)) == s and int(r.group(2)) <= b and a <= int(r.group(3) or r.group(2)):
                out.append(_mark(t, "own"))
                break
    return out


def merge(marks):
    """Several marks for one card -> one badge per kind: {"k", "t" (best tier), "y" (all years), "items": [{n, t, y, g}]}"""
    out = []
    for kind in ("own", "nukhba"):
        ms = [m for m in marks if m["k"] == kind]
        if not ms:
            continue
        ys = sorted({y for m in ms for y in m["y"]})
        out.append({"k": kind, "t": "A" if any(m["t"] == "A" for m in ms) else "B", "y": [udigits(y) for y in ys],
                    "items": [{"n": m["n"], "t": m["t"], "y": years_text(m["y"]), "g": m["g"]} for m in ms]})
    return out


def chip_html(m):
    """Contents-page chip for a heading row (Python pages)."""
    import html
    star = "<bdi dir='rtl'>★ A</bdi>" if m["t"] == "A" else "<bdi dir='rtl'>B</bdi>"
    if m["k"] == "nukhba":
        return (f'<span class="pmc nk" title="{html.escape(m["n"])}: {html.escape(m["g"])}">نخبہ کے پرچوں میں: '
                f'{star} · {years_text(m["y"])}</span>')
    return f'<span class="pmc {m["t"].lower()}" title="{html.escape(m["n"])}: {html.escape(m["g"])}">{star} · {years_text(m["y"])}</span>'


def tier_chip_html(tier, exams, label=""):
    star = f"<bdi dir=rtl>{'★ A' if tier == 'A' else tier}</bdi>"
    return f'<span class="pmc {tier.lower()}">{label}{star} · {udigits(exams)} امتحان</span>'


CHIP_CSS = """
.pmc { display: inline-block; font-size: 12px; font-weight: 700; line-height: 1.7; border-radius: 999px; padding: 0 9px; white-space: nowrap;
  font-family: var(--ui, inherit); color: var(--matn); border: 1px solid var(--matn); background: transparent; }
.pmc.a { color: #fff; background: var(--matn); }
.pmc.nk { font-weight: 600; border-style: dashed; }
.pmlegend { margin: 6px 0 0; color: var(--muted); font-size: 12.5px; line-height: 1.9; }"""

# kitab_template.html edits (books_site and h3_site; the template file itself and Hidaya 4 stay unchanged)
JS_CHIP = ('const PMU = (u) => (u.pm || []).map((m) => `<span class="pmc ${m.k === "nukhba" ? "nk" : m.t.toLowerCase()}" title="${esc(m.n)}: ${esc(m.g)}">'
           '${m.k === "nukhba" ? "نخبہ کے پرچوں میں: " : ""}<bdi dir="rtl">${m.t === "A" ? "★ A" : "B"}</bdi> · ${m.y.join("، ")}</span>`).join("");\n')
EDITS = [
    ('.toc .sub .pxn {', CHIP_CSS.strip() + "\n.badge.paper.pmk { color: var(--matn); border-color: var(--matn); }\n"
     ".badge.paper.pmk.hot { color: #fff; background: var(--matn); }\n.badge.paper.pmk.nk { border-style: dashed; }\n"
     ".paperq.pmq { border-inline-start-color: var(--matn); background: var(--matn-tint); }\n.paperq.pmq .py { color: var(--matn); }\n"
     ".paperq.pmq .pt { font-family: var(--urdu); font-size: 15px; line-height: 2.1; }\n.toc .sub .pxn {"),
    ('$("toc").innerHTML = UNITS.map((u) => {', JS_CHIP + '$("toc").innerHTML = UNITS.map((u) => {'),
    ('    : `<span class="none">${gapsOf(u.key).length ? "ریکارڈنگ نہیں ملی" : "ابھی کارڈ نہیں"}</span>`;',
     '    : `<span class="none">${gapsOf(u.key).length ? "ریکارڈنگ نہیں ملی" : "ابھی کارڈ نہیں"}</span>`;\n  const pmu = PMU(u);'),
    ('    <div class="sub">${sub}</div></li>`;', '    <div class="sub">${sub}${pmu}</div></li>`;'),
    ('  const paperList = pq.length ?',
     '  const pmb = (c.pm || []).map((m, j) => `<button type="button" class="badge paper pmk${m.t === "A" ? " hot" : ""}${m.k === "nukhba" ? " nk" : ""}" aria-expanded="false" '
     'aria-controls="pm${i + 1}-${j}" aria-label="یہ موضوع وفاق کے پرچوں میں آیا، تفصیل دیکھیں">${m.k === "nukhba" ? "نخبہ کے پرچوں میں" : "پرچوں میں"}: ${m.y.join("، ")}</button>`).join("");\n'
     '  const pmList = (c.pm || []).map((m, j) => `<div class="paperq pmq" id="pm${i + 1}-${j}" hidden><ul>${m.items.map((x) =>\n'
     '    `<li><span class="py"><bdi dir="rtl">${x.t === "A" ? "★ A" : "B"}</bdi> · ${esc(x.n)} · ${esc(x.y)}</span>${x.g ? `<span class="pt">مثال: «${esc(x.g)}»</span>` : ""}</li>`).join("")}</ul>'
     '<p class="psrc">${m.k === "nukhba" ? "شرح نخبۃ الفکر کے پرچے (اسی پرچے کی کتاب)؛ " : ""}«★ A» = تین یا زیادہ امتحان، «B» = ایک دو بار؛ سال 1430–1441 اور 1447 (1442–1446 کے پرچے دستیاب نہیں)</p></div>`).join("");\n'
     '  const paperList = pq.length ?'),
    ('<div class="card-head">${pg}${c.v7 ? `<span class="v7">${iso(esc(c.v7))}</span>` : ""}<span class="cnum">${esc(ONE)} ${i + 1}</span>${badges}${head}</div>\n    ${paperList}',
     '<div class="card-head">${pg}${c.v7 ? `<span class="v7">${iso(esc(c.v7))}</span>` : ""}<span class="cnum">${esc(ONE)} ${i + 1}</span>${badges}${pmb}${head}</div>\n    ${paperList}${pmList}'),
]


def apply_edits(tpl, edits):
    for old, new in edits:
        if tpl.count(old) != 1:
            raise ValueError(f"kitab_template.html changed: cannot apply the edit for {old[:60]!r}")
        tpl = tpl.replace(old, new)
    return tpl


# ---------- check against past_paper_tiers.md
def parse_md():
    """-> [(section, topic, tier, [years], example wording)] from every «topic — years» in the file (tier: the nearest A/B before it)."""
    out, sec = [], ""
    for line in open(TIERS_MD, encoding="utf-8"):
        line = line.rstrip("\n")
        if line.startswith("#"):
            sec = line.lstrip("# ").strip()
            continue
        if not line.startswith("- "):
            continue
        body = line[2:]
        for m in re.finditer(r"(?:^|[·;:]\s*)(?:([AB])\s+)?([^·;—]+?)\s+—\s+([\d,\s]+\d)(?:\s*·\s*«([^»]+)»)?", body):
            topic, tier = nfc(m.group(2)), m.group(1)
            k = re.fullmatch(r"[^():]+\([^)]*\):\s*(?:([AB])\s+)?(.*)", topic)     # «kitab (A, 6/12): B topic»
            if k:
                tier, topic = k.group(1) or tier, nfc(k.group(2))
            out.append((sec, topic, tier, [int(y) for y in re.findall(r"\d{4}", m.group(3))], m.group(4) or ""))
    return out


def check(verbose=True):
    md = parse_md()
    bad = 0
    for fn in sorted(os.listdir(DATA)):
        if not (fn.startswith("papers_") and fn.endswith(".json")):
            continue
        P = json.load(open(os.path.join(DATA, fn), encoding="utf-8"))
        for t in P["topics"]:
            hits = [x for x in md if x[1] == nfc(t.get("md_topic") or t["topic"]) and x[3] == t["years"]]
            ok = bool(hits) and t["tier"] == ("A" if len(t["years"]) >= 3 else "B")
            if not ok:
                bad += 1
                if verbose:
                    print(f"papers check: {fn}: «{t['topic']}» {t['tier']} {t['years']} not found as such in past_paper_tiers.md")
    return bad


if __name__ == "__main__":
    n = check()
    print("papers check:", "all topics match past_paper_tiers.md" if not n else f"{n} mismatches")
