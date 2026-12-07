#!/usr/bin/env python3
"""OCR of Mazahir Haq pages with Gemini (AUTOMATION 5d.1). Runs in GitHub Actions (mishkat.yml); keys come from env.
Usage: ocr_pages.py --data <wifaq-data checkout> --vol N --pages 86-91 --models m1,m2 --out refs/mazahir-haq/ocr_test
       (--out dir gets <model>/v<N>/p<NNNN>.md in test mode when several models are given; otherwise <out>/v<N>/p<NNNN>.md)
       --budget N: stop after N pages (daily mode: next pages without a file, in order from --pages)."""
import argparse, glob, os, subprocess, sys, time, tempfile
from google import genai
from google.genai import types

PROMPT = """This image is one scanned page of the Urdu book «مظاہر حق جدید» (a commentary on Mishkat al-Masabih, Dar ul Isha'at).
Copy the page's text EXACTLY as printed: Urdu in Urdu script, Arabic in Arabic script with its harakat. Do not translate, summarise, correct or add anything.
- Keep the hadith numbers as printed, the باب / فصل / كتاب headings, and the labels ترجمہ / تشریح / لغات / حدیث where they appear.
- Put a blank line between paragraphs. Mark footnotes with «حاشیہ:» on their own line.
- If a word is unreadable write [؟]. If the page is blank or only a title, write [خالی صفحہ].
- Output only the page text, no comments."""

def clients():
    cl = []
    k = os.environ.get("GEMINI_API_KEY")
    if k: cl.append(("", genai.Client(api_key=k, http_options=types.HttpOptions(timeout=100000))))
    k = os.environ.get("VERTEX_API_KEY")
    if k: cl.append(("vx:", genai.Client(vertexai=True, api_key=k, http_options=types.HttpOptions(timeout=100000))))
    return cl

def render(pdf, page, tmp):
    base = os.path.join(tmp, f"p{page}")
    subprocess.run(["pdftoppm", "-r", "150", "-jpeg", "-jpegopt", "quality=80", "-f", str(page), "-l", str(page), pdf, base], check=True)
    f = glob.glob(base + "*.jpg")[0]
    return open(f, "rb").read()

def ocr(cls, models, img, dead):
    for m in models:
        for lab, c in cls:
            who = lab + m
            if who in dead: continue
            for attempt in range(5):
                try:
                    r = c.models.generate_content(model=m, contents=[PROMPT, types.Part.from_bytes(data=img, mime_type="image/jpeg")],
                                                  config=types.GenerateContentConfig(temperature=0.0, max_output_tokens=16384, thinking_config=types.ThinkingConfig(thinking_budget=0)))
                    t = (r.text or "").strip()
                    if t: return t, who
                    break
                except Exception as e:
                    s = str(e)
                    if lab == "vx:" and "429" in s[:60] and "try again" in s.lower() and attempt < 4:  # per-minute limit, not the day's quota
                        time.sleep(45 * (attempt + 1)); continue
                    if "429" in s[:60] or "RESOURCE_EXHAUSTED" in s or any(x in s[:60] for x in ("400", "401", "403", "404")) or "NOT_FOUND" in s:
                        print(f"  {who}: unavailable ({s[:90]})", flush=True); dead.add(who); break
                    print(f"  {who}: error {s[:140]} (attempt {attempt+1})", flush=True)
                    if attempt >= 1 and "429" not in s[:60]: break
                    time.sleep(10)
    return None, None

def main():
    a = argparse.ArgumentParser()
    a.add_argument("--data"); a.add_argument("--vol", type=int); a.add_argument("--pages"); a.add_argument("--models")
    a.add_argument("--out"); a.add_argument("--budget", type=int, default=10**6)
    a = a.parse_args()
    pdfs = sorted(glob.glob(os.path.join(a.data, "refs/mazahir-haq/*.pdf")))
    pdf = pdfs[a.vol - 1]
    lo, hi = (int(x) for x in a.pages.split("-"))
    models = a.models.split(",")
    test = len(models) > 1
    cls = clients(); dead = set(); done = 0
    print("pdf:", pdf, "lanes:", [l or "aistudio" for l, _ in cls], flush=True)
    with tempfile.TemporaryDirectory() as tmp:
        for p in range(lo, hi + 1):
            targets = [(m, os.path.join(a.data, a.out, m, f"v{a.vol}", f"p{p:04d}.md")) for m in models] if test else \
                      [(None, os.path.join(a.data, a.out, f"v{a.vol}", f"p{p:04d}.md"))]
            if not test and os.path.exists(targets[0][1]): continue
            if done >= a.budget: break
            if all(lab + m in dead for m in models for lab, _ in cls): print(f"all lanes used up at p{p}", flush=True); break
            img = render(pdf, p, tmp)
            for m, path in targets:
                t, who = ocr(cls, [m] if m else models, img, dead)
                if t is None: print(f"p{p}: no answer", flush=True); continue
                os.makedirs(os.path.dirname(path), exist_ok=True)
                open(path, "w", encoding="utf-8").write(f"<!-- pdf-page {p}; {who} -->\n{t}\n")
                print(f"p{p}: {who} {len(t)} chars", flush=True)
            done += 1
if __name__ == "__main__": main()
