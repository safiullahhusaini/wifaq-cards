"""Three hifz PDFs (by narrator) from the site's checked data: Arabic (Bushra-checked), Urdu translation, short تشریح (Mazahir Haq)."""
# Needs: npm install @fontsource/amiri @fontsource/noto-nastaliq-urdu @fontsource/noto-naskh-arabic in /home/claude/hpdf (FONTS), and an out/ folder. Built 31 Dec 2026 at the user's request: 3 PDFs by narrator (Abu Hurayra; 2–3 each; one each).
import sys, html, asyncio
sys.path.insert(0, "/home/claude/wifaq-cards/src/cards")
from m1_hifz_data import H, R, S  # noqa
from m1_hifz_tr import TR
from m1_hifz_sharh import SHARH
from playwright.async_api import async_playwright

FONTS = "/home/claude/hpdf/node_modules/@fontsource"
E = html.escape
BUSHRA = lambda g, n: n - 1 if g == "lisan" else n
KITAB = {"iman": ("ایمان", "#1f5fa8", "#e8f0fb"), "itisam": ("کتاب و سنت", "#1d7a55", "#e6f4ee"),
         "ilm": ("علم", "#a0620c", "#fbf1e2"), "lisan": ("حفظِ لسان", "#a8323a", "#fbeaeb")}
# Titles: Mazahir Haq's heading where it has one (SHARH[n][2]); else a short topic line.
OWN_TITLE = {3: "حدیثِ جبریل: حضرت ابو ہریرہؓ کی روایت", 140: "دین میں نئی بات مردود ہے", 141: "بہترین کلام اور بہترین طریقہ",
             142: "اللہ کے نزدیک سب سے ناپسندیدہ تین آدمی", 143: "نافرمانی جنت سے انکار ہے", 198: "دین کی بات آگے پہنچاؤ",
             199: "جھوٹی حدیث بیان کرنے والا", 200: "دین کی سمجھ اللہ کی عطا ہے", 201: "لوگ کانوں کی طرح ہیں",
             202: "قابلِ رشک دو آدمی", 203: "مرنے کے بعد جاری رہنے والے تین اعمال", 4820: "بہت لعنت کرنے والے نہ گواہ نہ سفارشی",
             4827: "منہ پر تعریف کی ممانعت"}
NOTE = {3: "یہ حدیثِ جبریل (نمبر 2، تیسری فائل میں) کی دوسری روایت ہے؛ کتاب میں صرف اس کا فرق لکھا ہے۔",
        8: "«وَعَنْهُ» یعنی حضرت انس رضی اللہ عنہ سے (پچھلی حدیث 7 کے راوی)۔",
        4817: "«وَعَنْهُ» یعنی حضرت ابو ذر رضی اللہ عنہ سے (پچھلی حدیث 4815 کے راوی)۔",
        4822: "«وَعَنْهُ» یعنی حضرت ابو ہریرہ رضی اللہ عنہ سے (پچھلی حدیث 4820 کے راوی)۔",
        4818: "یہ حدیث حضرت انس رضی اللہ عنہ سے بھی ہے؛ اسی لیے دوسری فائل میں حضرت انسؓ کے حصے میں اس کا حوالہ ہے۔"}

rows = {n: dict(g=g, n=n, b=BUSHRA(g, n), s=s, i=i, m=m, t=t, ai=ai) for g, n, s, i, m, t, note, ai in H}

def card(n, idx):
    r = rows[n]; name, col, tint = KITAB[r["g"]]
    v, pages, mzh, pts = SHARH[n]
    title = mzh or OWN_TITLE[n]
    tak = r["t"] if r["t"] not in ("", "~") else ""
    tr = TR[n]
    tr = tr.replace("(اس روایت میں یہ ہے:) ", "")
    lead = r["s"] + (" سے روایت ہے کہ " if tr.startswith(("رسول اللہ", "میں نے", "ایک", "ایک دن")) else " سے روایت ہے: ")
    note = f'<p class="note">{E(NOTE[n])}</p>' if n in NOTE else ""
    return f'''<article class="card" style="--c:{col};--t:{tint}">
  <header><span class="num">{r["b"]}</span><h2>{E(title)}</h2><span class="tag">{name}</span></header>
  <div class="body">
    <div class="sah">{E(r["s"])} <span class="mno">· مشکوٰۃ {r["b"]}</span></div>
    <div class="ar"><span class="isnad">{E(r["i"])}</span> {E(r["m"])}{(' <span class="tk">' + E(tak) + '</span>') if tak else ''}</div>
    {note}
    <h3>اردو ترجمہ</h3>
    <p class="ur">{E(lead + tr)}</p>
    <h3>تشریح <span class="src">(مظاہر حق جدید، جلد {v}، صفحہ {pages})</span></h3>
    {''.join(f'<p class="sh">{E(p)}</p>' for p in pts)}
  </div>
</article>'''

SECTIONS = [
    ("1", "حضرت ابو ہریرہ رضی اللہ عنہ کی احادیث",
     [("حضرت ابو ہریرہ رضی اللہ عنہ", [3, 5, 10, 143, 201, 203, 4813, 4819, 4821, 4822, 4828, 4830]),
      ("حضرت انس اور حضرت ابو ہریرہ رضی اللہ عنہما (مشترک)", [4818])]),
    ("2", "دو یا تین احادیث والے راوی",
     [("حضرت عبد اللہ بن مسعود رضی اللہ عنہ", [202, 4814, 4824]), ("حضرت عبد اللہ بن عمر رضی اللہ عنہما", [4, 4815]),
      ("حضرت عبد اللہ بن عمرو رضی اللہ عنہما", [6, 198]), ("حضرت انس رضی اللہ عنہ", [7, 8]),
      ("حضرت عائشہ رضی اللہ عنہا", [140, 4829]), ("حضرت ابو ذر رضی اللہ عنہ", [4816, 4817])]),
    ("3", "ایک ایک حدیث والے راوی",
     [("", [2, 9, 141, 142, 199, 200, 4812, 4820, 4823, 4825, 4826, 4827])]),
]
EXTRA = {"2": '<p class="xref">حضرت انس رضی اللہ عنہ کی ایک اور حدیث «الْمُسْتَبَّانِ مَا قَالَا…» (مشکوٰۃ 4817) حضرت ابو ہریرہؓ کے ساتھ مشترک ہے: پہلی فائل میں دیکھیں۔</p>'}

CSS = f"""
@font-face {{ font-family: Amiri; src: url(file://{FONTS}/amiri/files/amiri-arabic-400-normal.woff2); font-weight: 400; }}
@font-face {{ font-family: Amiri; src: url(file://{FONTS}/amiri/files/amiri-arabic-700-normal.woff2); font-weight: 700; }}
@font-face {{ font-family: Nastaliq; src: url(file://{FONTS}/noto-nastaliq-urdu/files/noto-nastaliq-urdu-arabic-400-normal.woff2); font-weight: 400; }}
@font-face {{ font-family: Nastaliq; src: url(file://{FONTS}/noto-nastaliq-urdu/files/noto-nastaliq-urdu-arabic-700-normal.woff2); font-weight: 700; }}
@font-face {{ font-family: Naskh; src: url(file://{FONTS}/noto-naskh-arabic/files/noto-naskh-arabic-arabic-400-normal.woff2); font-weight: 400; }}
@font-face {{ font-family: Naskh; src: url(file://{FONTS}/noto-naskh-arabic/files/noto-naskh-arabic-arabic-700-normal.woff2); font-weight: 700; }}
@page {{ size: A4; margin: 14mm 13mm 16mm; }}
* {{ box-sizing: border-box; }}
body {{ margin: 0; direction: rtl; font-family: Nastaliq, Naskh, serif; color: #1d1d1f; -webkit-print-color-adjust: exact; print-color-adjust: exact; }}
.cover {{ border: 2px solid #1d1d1f; border-radius: 14px; padding: 10px 18px 12px; margin-bottom: 14px; }}
.cover .kick {{ font-family: Naskh; font-size: 12px; color: #555; margin: 0; }}
.cover h1 {{ font-size: 24px; margin: 4px 0 0; line-height: 2; font-weight: 700; }}
.cover h2 {{ font-size: 17px; margin: 0; line-height: 2.1; color: #a8323a; }}
.cover table {{ width: 100%; border-collapse: collapse; margin-top: 6px; font-size: 12.5px; }}
.cover td {{ border-top: 1px solid #ddd; padding: 2px 6px; line-height: 2.1; vertical-align: top; }}
.cover td.n {{ font-family: Naskh; width: 52px; color: #555; }}
.cover .fine {{ font-size: 11px; color: #555; line-height: 2.1; margin: 8px 0 0; }}
.grp {{ font-size: 18px; font-weight: 700; margin: 16px 0 8px; padding: 0 10px; border-inline-start: 5px solid #1d1d1f; line-height: 2.2; break-after: avoid; }}
.xref {{ font-size: 12.5px; background: #f3f3f5; border-radius: 8px; padding: 4px 12px; line-height: 2.2; margin: 0 0 12px; }}
.card {{ border: 1.5px solid var(--c); border-radius: 12px; margin: 0 0 14px; overflow: hidden; break-inside: auto; }}
.card header, .card .sah, .card .ar {{ break-inside: avoid; break-after: avoid; }}
.card .ur, .card .sh {{ orphans: 2; widows: 2; }}
.card.long {{ break-inside: auto; }}
.card header {{ background: var(--c); color: #fff; display: flex; align-items: center; gap: 10px; padding: 2px 12px; }}
.card .num {{ font-family: Naskh; font-weight: 700; background: #fff; color: var(--c); border-radius: 999px; min-width: 44px; text-align: center; font-size: 13px; padding: 1px 6px; }}
.card h2 {{ font-size: 15.5px; margin: 0; flex: 1; line-height: 2.2; font-weight: 700; }}
.card .tag {{ font-size: 11px; background: rgba(255,255,255,.22); border-radius: 999px; padding: 0 10px; line-height: 2.2; }}
.card .body {{ padding: 6px 14px 10px; }}
.sah {{ font-size: 12.5px; color: var(--c); line-height: 2; font-weight: 700; }}
.mno {{ font-family: Naskh; font-weight: 400; color: #777; font-size: 11px; }}
.ar {{ font-family: Amiri, serif; font-size: 19.5px; line-height: 2.05; background: var(--t); border-radius: 10px; padding: 6px 14px; margin: 4px 0 6px; text-align: justify; }}
.ar .tk {{ color: var(--c); font-size: 16px; white-space: nowrap; }}
.note {{ font-size: 11.5px; color: #555; line-height: 2.1; margin: 0 0 4px; }}
h3 {{ font-size: 12px; color: var(--c); margin: 6px 0 0; line-height: 2; font-weight: 700; break-after: avoid; }}
h3 .src {{ font-family: Naskh; font-weight: 400; color: #777; font-size: 10.5px; }}
.ur {{ font-size: 13.5px; line-height: 2.25; margin: 0; text-align: justify; }}
.sh {{ font-size: 12.5px; line-height: 2.2; margin: 0 0 2px; text-align: justify; padding-inline-start: 12px; position: relative; }}
.sh::before {{ content: "◂"; position: absolute; inset-inline-start: 0; color: var(--c); font-size: 9px; top: 3px; }}
"""

def doc(part, subtitle, groups):
    allns = [n for _, ns in groups for n in ns]
    toc = "".join(f'<tr><td class="n">{rows[n]["b"]}</td><td>{E(SHARH[n][2] or OWN_TITLE[n])}</td><td>{E(rows[n]["s"])}</td></tr>' for n in allns)
    body = []
    idx = 0
    for gname, ns in groups:
        if gname:
            body.append(f'<div class="grp">{E(gname)} <span style="font-size:13px;font-weight:400">({len(ns)})</span></div>')
        if part == "2" and gname.startswith("حضرت انس"):
            body.append(EXTRA["2"])
        for n in ns:
            idx += 1
            c = card(n, idx)
            if n in (2, 5, 7, 4824, 4825, 4828, 4829, 4830):
                c = c.replace('class="card"', 'class="card long"', 1)
            body.append(c)
    return f'''<!DOCTYPE html><html lang="ur" dir="rtl"><head><meta charset="utf-8"><style>{CSS}</style></head><body>
<section class="cover">
  <p class="kick">مشکوٰۃ المصابیح · حفظِ احادیث (38) · عالمیہ سالِ اول، وفاق المدارس 1448ھ · فائل {part} از 3</p>
  <h1>حفظِ احادیث، راویوں کے لحاظ سے</h1>
  <h2>{E(subtitle)} ({len(allns)} احادیث)</h2>
  <table>{toc}</table>
  <p class="fine">متن اور حدیث نمبر: مکتبۃ البشریٰ کے نسخۂ مشکوٰۃ سے ملائے ہوئے۔ ترجمہ AI کا لکھا ہوا ہے اور مظاہر حق کے ترجمے سے معنی کے لحاظ سے ملایا گیا ہے؛
  تشریح مظاہر حق جدید (دار الاشاعت) کی شرح کا مختصر خلاصہ ہے (AI کا لکھا)، ہر جگہ جلد اور صفحہ درج ہے؛ عنوانات اکثر مظاہر حق سے۔
  باب حفظ اللسان کے اعراب AI کے ہیں: اپنے نسخے سے ملا لیں۔ آن لائن صفحہ: safiullahhusaini.github.io/wifaq-cards</p>
</section>
{''.join(body)}
</body></html>'''

async def main():
    names = {"1": "Hifz Ahadith 1 - Abu Hurairah.pdf", "2": "Hifz Ahadith 2 - Two or three each.pdf", "3": "Hifz Ahadith 3 - One each.pdf"}
    assert sorted(n for _, _, gs in SECTIONS for _, ns in gs for n in ns) == sorted(rows), "every hadith exactly once"
    async with async_playwright() as p:
        b = await p.chromium.launch()
        pg = await b.new_page()
        for part, sub, groups in SECTIONS:
            path = f"/home/claude/hpdf/part{part}.html"
            open(path, "w", encoding="utf-8").write(doc(part, sub, groups))
            await pg.goto("file://" + path)
            await pg.evaluate("document.fonts.ready")
            await pg.wait_for_timeout(500)
            await pg.pdf(path=f"/home/claude/hpdf/out/{names[part]}", format="A4", print_background=True,
                         prefer_css_page_size=True, display_header_footer=True, header_template="<span></span>",
                         footer_template='<div style="width:100%;text-align:center;font-size:9px;color:#888;"><span class="pageNumber"></span> / <span class="totalPages"></span></div>')
            print(part, "ok")
        await b.close()

asyncio.run(main())
