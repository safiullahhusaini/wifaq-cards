"""Pages of the four last-year books (Tibyan, Baydawi, Taysir, Nukhba): for each book with cards, <slug>/index.html
(the whole contents list: every heading with its page and card count) and one kitab_template.html page per top-level
heading (<slug>/<top>.html), its cards grouped by `topic` under the headings it contains.

pages() -> ({"taysir/index.html": html, "taysir/p11.html": html, ...}, {}, {slug: D})
A book with no card files gets no page and no home link (build_site removes its old pages).
Audio: lessons whose Opus copy is in <slug>/audio play in the page (AUDIO = False would hide the buttons again).
The template is not changed on disk (Hidaya pages stay byte-identical): the few differences are string edits below.
"""
import html, json, os
import books_data
import papers

HERE = os.path.dirname(os.path.abspath(__file__))
AUDIO = True    # Opus copies live in <slug>/audio (publish_audio.py); a lesson without one shows «ابھی نہیں لگی»
from h4_site import PAPER_CSS


def footer(slug):
    if slug == "baydawi":
        pages = ("صفحہ نمبر مکتبۃ البشریٰ کے نسخے کے ہیں، جہاں معلوم ہیں (بیضاوی کی فہرست نہیں، اس لیے سورت اور آیات کے حصے استاد کی ترتیب سے)۔ "
                 "کارڈ آیات کی ترتیب سے ہیں؛ ہر کارڈ پر اس کی آیات لکھی ہیں۔")
    else:
        pages = ("صفحہ نمبر مکتبۃ البشریٰ کے نسخے کی فہرست سے ہیں اور عنوان کے ہیں: ہر کارڈ پر اس عنوان کا صفحہ لکھا ہے جس کے تحت وہ آتا ہے، "
                 "کارڈ کا اپنا صفحہ نہیں۔ اصل جگہ کارڈ کی پہلی عربی سطر سے پہچانیں۔")
    return [
        pages,
        "«پچھلے سال کی کلاس» = پچھلے سال کی ریکارڈنگ۔ سبز وقت پر ٹیپ کریں تو استاد کی آواز وہیں سے چلتی ہے؛ جس سبق کی ریکارڈنگ ابھی نہیں لگی اس کا وقت صرف لکھا ہوتا ہے۔",
        "ٹرانسکرپٹ ریکارڈنگ سے Gemini نے بنایا اور اس کے وقت آواز سے ملا کر درست کیے گئے۔ کارڈ اسی ٹرانسکرپٹ سے بنے ہیں؛ ہر سطر کے آخر میں اس کا ماخذ ہے۔",
        "سبز = استاد کی بات (ریکارڈنگ کا وقت)، نیلا = کتاب کی عبارت جیسے استاد نے پڑھی، پیلا = AI کی لکھی ہوئی سطر، خود جانچیں۔",
    ]


# (old, new) string edits of kitab_template.html for these books; each old string must occur exactly once
EDITS = [
    # R = the book's Arabic as the teacher read it at a ts: a blue chip «کتاب (استاد کی قراءت)»
    ('  if (s.t === "s") return `<span class="chip s">',
     '  if (s.t === "r") return `<span class="chip k" title="استاد ${esc(s.v)} پر پڑھتے ہیں">کتاب (استاد کی قراءت)</span>`;\n'
     '  if (s.t === "s") return `<span class="chip s">'),
    ('<span class="lg" data-t="k"><span class="chip k">کتاب ص</span><span>متن</span></span>',
     '<span class="lg" data-t="r"><span class="chip k">کتاب (استاد کی قراءت)</span><span>متن</span></span>'),
]
NO_AUDIO_EDITS = [
    ('<button type="button" class="recbtn" id="recBtn" aria-haspopup="dialog">',
     '<button type="button" class="recbtn" id="recBtn" aria-haspopup="dialog" hidden>'),
    ('<button type="button" class="play" data-ts="${c.ts}" data-l="${l}" aria-label="${esc(LES[l].label)}، ${c.ts} سے سنیں">${ICON.play}${c.ts}</button>',
     '<span class="play nolink" title="ریکارڈنگ میں وقت">${c.ts}</span>'),
    ('return `<button type="button" class="chip u" data-ts="${s.v}" data-l="${s.l || lesson || ""}" title="یہاں سے سنیں">استاد ${s.v}</button>`;',
     'return `<span class="chip u nolink" title="ریکارڈنگ میں وقت">استاد ${s.v}</span>`;'),
    ('@media (max-width: 460px) {', '.nolink { cursor: default !important; }\n@media (max-width: 460px) {'),
]


def template():
    tpl = open(os.path.join(HERE, "kitab_template.html"), encoding="utf-8").read()
    for old, new in EDITS + papers.EDITS + ([] if AUDIO else NO_AUDIO_EDITS):
        if tpl.count(old) != 1:
            raise ValueError(f"kitab_template.html changed: cannot apply the books edit for {old[:60]!r}")
        tpl = tpl.replace(old, new)
    return tpl


def card_marks(c, slug, cmarks):
    """past-paper marks of a card: its heading's (and the headings above it), or for Baydawi its ayah's"""
    return papers.ayah_marks(slug, c.get("ayah")) if slug == "baydawi" else cmarks.get(c["head"], [])


def unit_marks(slug, u, rmarks, cards):
    """marks for a contents row: the headings named in papers_<slug>.json; Baydawi: those of the row's cards"""
    if slug != "baydawi":
        return rmarks.get(u["i"], [])
    seen, out = set(), []
    for c in cards:
        if c["unit"] == u["key"]:
            for m in papers.ayah_marks(slug, c.get("ayah")):
                if m["n"] not in seen:
                    seen.add(m["n"])
                    out.append(m)
    return out


def js_marks(ms):
    return [{"k": m["k"], "t": m["t"], "y": [papers.udigits(y) for y in m["y"]], "n": m["n"], "g": m["g"]} for m in ms]


def card_json(c, slug, cmarks=None):
    d = {k: c.get(k) for k in ("unit", "pages", "lesson", "ts", "title", "start", "norec") if c.get(k) is not None}
    pm = papers.merge(card_marks(c, slug, cmarks or {}))
    if pm:
        d["pm"] = pm
    if slug == "baydawi" and books_data.ayah_label(c.get("ayah")):
        d["badges"] = [books_data.ayah_label(c["ayah"])]
    for key, _ in books_data.sections(slug):
        d[key] = [{"x": t, "s": s} for t, s in (c.get(key) or [])]
    d["lughat"] = [{"ar": a, "ur": u, "s": s} for a, u, s in (c.get("lughat") or [])]
    return d


def gap_json(g, D):
    pg = D["heads"][g["head"]][0]
    title = D["heads"][g["head"]][2]
    text = g["text"] if books_data.nfc(g["where"]) == title else f"{g['where']}: {g['text']}"
    return {"unit": g["unit"], "pages": str(pg) if pg is not None else "", "page_list": [pg] if pg is not None else [],
            "v7": "", "text": text}


def book_pages(slug, tpl):
    D = books_data.build(slug)
    out = {}
    if not D["cards"]:
        return out, D
    name = D["name"]
    rmarks, cmarks = papers.heads_marks(slug, D["heads"])
    D["pm_rows"] = rmarks
    marked = bool(rmarks) or any(card_marks(c, slug, cmarks) for c in D["cards"])
    kit_index = [{"title": t["title"], "from": t["page_from"] or 0, "to": t["page_to"] or 0,
                  "href": f"{t['slug']}.html" if t["cards"] else None} for t in D["tops"]]
    for t in D["tops"]:
        if not t["cards"]:
            continue
        used = sorted({c["lesson"] for c in t["cards"] if c["lesson"]})
        data = {
            "book": {"book": name, "kitab": t["title"], "from": t["page_from"], "to": t["page_to"], "unit": "کارڈ", "unitOne": "کارڈ"},
            "home": "./", "homeLabel": name, "store": slug,
            "lessons": {k: D["lessons"][k] for k in used},
            "units": [dict({x: u[x] for x in ("key", "level", "title", "page", "page_to")},
                           **({"pm": js_marks(unit_marks(slug, u, rmarks, t["cards"]))} if unit_marks(slug, u, rmarks, t["cards"]) else {}))
                      for u in t["units"]],
            "cards": [card_json(c, slug, cmarks) for c in t["cards"]],
            "gaps": [gap_json(g, D) for g in t["gaps"]],
            "kitabs": kit_index, "sections": books_data.sections(slug), "quick": ["tamheed", "masala"],
            "footer": footer(slug) + ([papers.LEGEND] if marked else []),
        }
        out[f"{slug}/{t['slug']}.html"] = tpl.replace("__TITLE__", html.escape(f"{t['title']} · {name}")).replace(
            "__DATA__", json.dumps(data, ensure_ascii=False).replace("</", "<\\/"))
    out[f"{slug}/index.html"] = contents_page(D)
    return out, D


def pages():
    tpl = template()
    out, Ds = {}, {}
    for slug in books_data.BOOKS:
        o, D = book_pages(slug, tpl)
        out.update(o)
        Ds[slug] = D
    return out, {}, Ds


def book_tier(slug):
    """«★ A · ۱۳/۱۳ امتحان» for the whole book (from papers_<slug>.json), or "" """
    P = papers.load(slug)
    if not P or not P.get("tier"):
        return ""
    return f'<p class="pmlegend">پچھلے پرچوں میں یہ کتاب: {papers.tier_chip_html(P["tier"], P["exams"])}</p>'


def home_link(D):
    """(href, title, description, tags) for the home page's paper list, or None for a book without cards."""
    if not D["cards"]:
        return None
    n, les = len(D["cards"]), len(D["lessons"])
    tags = []   # no past-paper chip on the home page (user, 6 Dec 2026): the marks live inside the book pages only
    return (f"{D['slug']}/", D["name"], f"فہرست · {n} کارڈ · {les} {'سبق' if les == 1 else 'اسباق'} (پچھلے سال کی کلاس)", tags)


CONTENTS_CSS = """
.toc li.lv2 { padding-inline-start: 16px; }
.toc li.lv3 { padding-inline-start: 32px; }
.toc li.lv2 .tt { font-size: 19px; }
.toc li.lv3 .tt { font-size: 17.5px; }
.toc li.lv1 .tt { font-weight: 700; }
.note { margin: 6px 0 0; background: var(--ai-tint); border-radius: 8px; padding: 7px 12px; font-size: 13.5px; line-height: 1.9; }
@media (max-width: 460px) { .toc li.lv2 { padding-inline-start: 10px; } .toc li.lv3 { padding-inline-start: 20px; } }"""


def contents_page(D):
    slug, name = D["slug"], D["name"]
    rows = []
    rmarks = D.get("pm_rows") or {}
    any_pm = False
    for t in D["tops"]:
        for u in t["units"]:
            cs = [c for c in t["cards"] if c["unit"] == u["key"]]
            pms = unit_marks(slug, u, rmarks, t["cards"])
            any_pm = any_pm or bool(pms)
            pmc = "".join(papers.chip_html(m) for m in pms)
            pg = f'<span class="pp">{u["page"]}</span>' if u["page"] is not None else ""
            tt = f'<span class="tt" lang="ar">{html.escape(u["title"])}</span><span class="dots"></span>{pg}'
            if cs:
                les = len({c["lesson"] for c in cs if c["lesson"]})
                sub = f"<b>{len(cs)} کارڈ</b>، {les} {'سبق' if les == 1 else 'اسباق'}" if les else f"<b>{len(cs)} کارڈ</b>، کتاب سے"
                rows.append(f'<li class="lv{u["level"]}"><a class="row" href="{t["slug"]}.html#{u["key"]}">{tt}</a><div class="sub">{sub}{pmc}</div></li>')
            else:
                rows.append(f'<li class="lv{u["level"]}"><div class="row">{tt}</div><div class="sub">ابھی کارڈ نہیں{pmc}</div></li>')
    kit = json.dumps([{"t": t["title"], "f": t["page_from"], "to": t["page_to"], "h": f'{t["slug"]}.html' if t["cards"] else ""}
                      for t in D["tops"] if t["page_from"] is not None], ensure_ascii=False)
    paged = any(t["page_from"] is not None for t in D["tops"])
    total, nles = len(D["cards"]), len(D["lessons"])
    jump = ('<form class="jump" id="jump" role="search"><input inputmode="numeric" placeholder="صفحہ نمبر" aria-label="صفحہ نمبر">'
            '<button type="submit">کھولیں</button></form>') if paged else ""
    return f"""<title>{name} · تمہیدی کارڈ</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Amiri:wght@400;700&family=Noto+Naskh+Arabic:wght@400;600;700&display=swap">
<style>{PAPER_CSS}{CONTENTS_CSS}{papers.CHIP_CSS if any_pm else ""}</style>
<div class="wrap" dir="rtl" lang="ur">
  <header>
    <a class="homelink" href="../">→ تمام پرچے</a>
    <h1>{name}</h1>
    <p class="lead">عنوانات اسی ترتیب سے جیسے کتاب کی فہرست میں ہیں، ہر عنوان کے ساتھ اس کا صفحہ اور کارڈوں کی تعداد۔ اب تک {total} کارڈ، {nles} {'سبق' if nles == 1 else 'اسباق'} (پچھلے سال کی کلاس) سے۔</p>
    <p class="note">{html.escape(footer(slug)[0])}</p>{book_tier(slug) if any_pm else ""}
    {f'<p class="pmlegend">{html.escape(papers.LEGEND)}</p>' if any_pm else ""}
  </header>
  <div class="tochead">
    <h2>فہرست</h2>
    {jump}
  </div>
  <p class="msg" id="msg" hidden></p>
  <ol class="toc">
{chr(10).join("    " + r for r in rows)}
  </ol>
</div>
<script>
const KITABS = {kit};
const toLatin = (v) => String(v).replace(/[۰-۹]/g, (d) => "۰۱۲۳۴۵۶۷۸۹".indexOf(d)).replace(/[٠-٩]/g, (d) => "٠١٢٣٤٥٦٧٨٩".indexOf(d)).trim();
const J = document.getElementById("jump");
if (J) J.addEventListener("submit", (e) => {{
  e.preventDefault();
  const v = toLatin(e.target.querySelector("input").value || ""), msg = document.getElementById("msg");
  if (!/^\\d+$/.test(v)) return;
  const p = +v, k = [...KITABS].reverse().find((x) => x.f <= p && p <= x.to);
  if (k && k.h) {{ location.href = `${{k.h}}#p${{p}}`; return; }}
  msg.hidden = false;
  msg.textContent = k ? `صفحہ ${{p}} «${{k.t}}» میں ہے؛ اس کے کارڈ ابھی نہیں بنے۔` : `صفحہ ${{p}} اس فہرست میں نہیں۔`;
}});
</script>
"""


if __name__ == "__main__":
    out, _, Ds = pages()
    for k, v in out.items():
        print(k, len(v))
