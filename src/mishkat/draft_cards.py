#!/usr/bin/env python3
"""Draft Mishkat cards from Mazahir Haq OCR with Gemini (AUTOMATION 5d.2). Runs in GitHub Actions (mishkat.yml, task=cards).
Test batch (eng-mishkat-test): كتاب الإيمان, hadith 2–10, whose checked Arabic is in src/cards/m1_hifz_data.py.
Usage: draft_cards.py --data <wifaq-data checkout> [--pages 88-101] [--models m1,m2]
Writes <data>/mishkat/cards/iman-test.json (private repo)."""
import argparse, json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, "..", "cards"))
from ocr_pages import clients
from m1_hifz_data import H
from google.genai import types

PROMPT = """You are drafting Urdu study cards for madrasa students from the commentary «مظاہر حق جدید» on Mishkat al-Masabih.
Below are (A) the Arabic of each hadith with its number, and (B) the OCR text of the commentary pages (each page starts with its PDF page number; the printed book page = PDF page - 2).
Return a JSON array with one object per hadith number in (A), in order:
{"n": int, "title": "short Urdu heading", "tarjuma": "plain Urdu translation of the Arabic",
 "tashreeh": ["at most 4 short Urdu lines: the main points of Mazahir Haq's explanation of THIS hadith"],
 "lughat": [["hard Arabic word from the hadith", "Urdu meaning"], ...3 to 8],
 "ref": "ج1 ص<printed page or range>", "notes": "anything doubtful: OCR unclear, hadith not found in these pages; else empty"}
Rules:
- COPYRIGHT: the book is in print and the cards are public. Write translation and tashreeh freshly in your own words. Never copy more than a short phrase (under 10 words in a row) from the commentary. Keep its key terms and its meaning.
- Faithful only: every point of tashreeh must come from the commentary text for that hadith. Add nothing from your own knowledge. Attribute a view exactly as the book does.
- If the commentary does not cover a hadith separately (e.g. a second narration), say what the book says about it and note that.
- Plain Urdu, short sentences. Output only the JSON."""

def main():
    a = argparse.ArgumentParser()
    a.add_argument("--data"); a.add_argument("--pages", default="88-101")
    a.add_argument("--models", default="gemini-3.8-flash,gemini-3.7-flash,gemini-3.6-flash")
    a = a.parse_args()
    lo, hi = (int(x) for x in a.pages.split("-"))
    hadith = "\n\n".join(f"### {n}\n{isnad} {matn} {takhrij}" for g, n, s, isnad, matn, takhrij, note, ai in H if g == "iman")
    pages = []
    for p in range(lo, hi + 1):
        f = os.path.join(a.data, "refs/mazahir-haq/ocr/v1", f"p{p:04d}.md")
        if os.path.exists(f):
            pages.append(f"===== PDF page {p} =====\n" + open(f, encoding="utf-8").read())
    print(f"{len(pages)} pages, {sum(map(len, pages))} chars", flush=True)
    content = PROMPT + "\n\n(A) HADITH\n" + hadith + "\n\n(B) COMMENTARY\n" + "\n".join(pages)
    for m in a.models.split(","):
        for lab, c in clients():
            try:
                c2 = c
                r = c2.models.generate_content(model=m, contents=[content], config=types.GenerateContentConfig(
                    temperature=0.2, max_output_tokens=32768, response_mime_type="application/json",
                    http_options=types.HttpOptions(timeout=600000)))
                cards = json.loads(r.text)
                assert isinstance(cards, list) and cards
            except Exception as e:
                print(f"  {lab}{m}: {str(e)[:200]}", flush=True); continue
            out = os.path.join(a.data, "mishkat", "cards", "iman-test.json")
            os.makedirs(os.path.dirname(out), exist_ok=True)
            json.dump({"model": lab + m, "pages": a.pages, "cards": cards}, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
            print(f"{lab}{m}: {len(cards)} cards -> {out}")
            return
    sys.exit("no model answered")

if __name__ == "__main__":
    main()
