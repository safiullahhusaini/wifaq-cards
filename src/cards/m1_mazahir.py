"""مشکوٰۃ ۱: hadith cards from مظاہر حق جدید (AUTOMATION 5d). Own-words translation and تشریح (the book is in print),
checked against the scanned pages; the Arabic is the digital Mishkat text of the hifz page (m1_hifz_data).
Cards: mishkat/<kitab>.json. Writes mishkat1_mazahir.html in artifact form (build_site wraps it)."""
import html, json, os
from m1_hifz_data import H

HERE = os.path.dirname(os.path.abspath(__file__))
# past-paper marks of single hadith topics (src/data/past_paper_tiers.md, مشکوٰۃ ۱, الإيمان)
MARKS = {2: "حدیثِ جبریل، علاماتِ قیامت: ۱۴۳۲", 5: "شعبِ ایمان، حیا: ۱۴۳۷", 7: "محبتِ رسول ﷺ: ۱۴۴۱"}
ARABIC = {n: (isnad, matn, takhrij) for g, n, s, isnad, matn, takhrij, note, ai in H if g == "iman"}
e = html.escape

STYLE = """<title>مشکوٰۃ: كتاب الإيمان</title>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Amiri:wght@400;700&family=Noto+Nastaliq+Urdu:wght@400;600&display=swap">
<style>
/* one right-to-left column of hadith cards */
:root { --paper:#FDFCFB; --surface:#FFF; --ink:#1F1A1B; --muted:#6E6566; --rule:#E9E3E2; --matn:#A3211A; --book:#2B4B7E; --ai:#8A5A00; --ai-tint:#FBF0DA;
  --urdu:"Noto Nastaliq Urdu","Noto Naskh Arabic",serif; --ar:Amiri,"Noto Naskh Arabic",serif; }
@media (prefers-color-scheme: dark) { :root:not([data-theme="light"]) { color-scheme:dark; --paper:#141112; --surface:#1D191A; --ink:#EFE9E8; --muted:#A99F9F; --rule:#342E2F; --matn:#F07B6F; --book:#93B2EA; --ai:#E7B25B; --ai-tint:#34290F; } }
:root[data-theme="dark"] { color-scheme:dark; --paper:#141112; --surface:#1D191A; --ink:#EFE9E8; --muted:#A99F9F; --rule:#342E2F; --matn:#F07B6F; --book:#93B2EA; --ai:#E7B25B; --ai-tint:#34290F; }
* { box-sizing:border-box; }
body { margin:0; background:var(--paper); color:var(--ink); font-family:var(--urdu); }
.wrap { max-width:720px; margin:0 auto; padding:20px 16px 48px; }
nav { display:flex; flex-wrap:wrap; gap:4px 16px; font-size:13px; }
nav a { color:var(--book); }
h1 { color:var(--matn); font-family:var(--ar); font-size:32px; margin:8px 0; line-height:1.6; }
.note { background:var(--ai-tint); color:var(--ai); border-radius:8px; padding:8px 14px; font-size:14px; line-height:2.4; margin:0; }
.jump { display:flex; flex-wrap:wrap; gap:6px; margin-top:12px; }
.jump a { color:var(--matn); border:1px solid var(--rule); border-radius:8px; padding:0 12px; text-decoration:none; font-size:14px; line-height:2.2; }
article { background:var(--surface); border:1px solid var(--rule); border-radius:8px; padding:12px 16px; margin-top:14px; line-height:2.4; min-width:0; overflow-wrap:break-word; }
h2 { font-size:17px; margin:0; line-height:2.3; } .n { color:var(--matn); }
h3 { font-size:13px; color:var(--book); margin:10px 0 0; }
p { margin:4px 0; } ul { margin:4px 0; padding-inline-start:20px; }
.ar { font-family:var(--ar); font-size:22px; line-height:2.1; } .ar small { color:var(--muted); font-size:14px; }
.pm { display:inline-block; color:var(--matn); border:1px solid var(--matn); border-radius:999px; padding:0 10px; font-size:12px; line-height:2.2; margin:2px 0; }
dl { margin:4px 0; display:grid; gap:2px; } dl div { display:flex; flex-wrap:wrap; gap:4px 12px; align-items:baseline; }
dt { font-family:var(--ar); font-size:19px; color:var(--matn); } dd { margin:0; }
.ref { color:var(--muted); font-size:13px; }
</style>
"""


def card(c):
    isnad, matn, takhrij = ARABIC.get(c["n"]) or ("", c["ar"], "")
    mark = f'<span class="pm">★ پرچوں میں: {e(MARKS[c["n"]])}</span>' if c["n"] in MARKS else ""
    return (f'<article id="h{c["n"]}"><h2><span class="n">{c["n"]}</span> {e(c["title"])}</h2>{mark}\n'
            f'<p class="ar" lang="ar">{e(isnad)} {e(matn)} <small>{e(takhrij)}</small></p>\n'
            f'<h3>ترجمہ</h3><p>{e(c["tarjuma"])}</p>\n'            + ('<h3>تشریح</h3><ul>' + "".join(f"<li>{e(t)}</li>" for t in c["tashreeh"]) + "</ul>\n" if c["tashreeh"]
               else '<p class="ref">مظاہر حق میں اس روایت کی الگ تشریح نہیں۔</p>\n') +
            '<h3>لغات</h3><dl>' + "".join(f'<div><dt lang="ar">{e(a)}</dt><dd>{e(u)}</dd></div>' for a, u in c["lughat"]) + "</dl>\n"
            f'<p class="ref">مظاہر حق {e(c["ref"].replace("مظاہر حق", "").strip())}</p></article>')


def main():
    cards = json.load(open(os.path.join(HERE, "mishkat", "iman.json"), encoding="utf-8"))
    home = os.environ.get("CARDS_HOME", "../")
    jump = "".join(f'<a href="#h{c["n"]}">{c["n"]}</a>' for c in cards)
    page = (STYLE + '<div class="wrap" dir="rtl" lang="ur">\n'
            f'<nav><a href="{e(home)}">تمام پرچے</a><a href="hifz.html">حفظ الأحاديث</a></nav>\n'
            f'<h1>كتاب الإيمان · حدیث {cards[0]["n"]} تا {cards[-1]["n"]}</h1>\n'
            '<p class="note">ترجمہ اور تشریح AI نے مظاہر حق جدید سے اپنے الفاظ میں لکھے ہیں اور دوسرے AI نے اصل صفحات سے ملا کر درست کیے ہیں۔ امتحان سے پہلے اصل کتاب سے ملا لیں۔</p>\n'
            '<p class="pm">کتاب الإيمان پرچوں میں: ★ A (۳ یا زیادہ بار)</p>\n'
            f'<div class="jump">{jump}</div>\n' + "\n".join(map(card, cards)) + "\n</div>\n")
    with open(os.path.join(HERE, "mishkat1_mazahir.html"), "w", encoding="utf-8") as f:
        f.write(page)


if __name__ == "__main__":
    main()
