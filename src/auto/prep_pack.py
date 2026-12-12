"""Lesson pack for the four last-year books (Tibyan, Baydawi, Taysir, Nukhba): lean card flow since 1 Dec 2026.

    python3 src/auto/prep_pack.py <queue id> [<queue id> ...] [--data /home/claude/wifaq-data]

Writes .cache/pack/<first id>/pack.md: the brief, the card template, the lesson facts, the book's contents list,
the previous lesson's last cards, each lesson's transcript, and the next lesson's opening lines. A drafting agent
reads only this file (one read instead of many). Ids must be consecutive lessons of one book.
mech_books.py imports the helpers below.
"""
import glob, json, os, re, runpy, sys, unicodedata

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
QUEUE = os.path.join(REPO, "src", "auto", "queue.json")
BOOKS_DIR = os.path.join(REPO, "src", "cards", "books")
DATA = "/home/claude/wifaq-data"
SLUGS = {"tibyan": "التبیان فی علوم القرآن", "baydawi": "بیضاوی (ربع پارہ اول)",
         "taysir": "تیسیر مصطلح الحدیث", "nukhba": "شرح نخبۃ الفکر"}
TS_LINE = re.compile(r"^\[(\d+:\d\d:\d\d)\]\s?(.*)$")


def nfc(s):
    return unicodedata.normalize("NFC", s or "").strip()


def queue_items():
    return json.load(open(QUEUE, encoding="utf-8"))["items"]


def book_items(slug):
    return [i for i in queue_items() if i.get("book") == slug and i.get("kind") != "eng"]


def find_transcript(item, data=DATA):
    """Transcript whose '- راستہ:' header line is the item's recording path (fallback: same file name)."""
    folder_names = [d for d in os.listdir(os.path.join(data, "transcripts"))
                    if not d.startswith("_") and (nfc(SLUGS[item["book"]]).split(" (")[0] in nfc(d))]
    want, base, loose = nfc(item.get("path")), nfc(os.path.basename(item.get("path") or item.get("file", ""))), None
    for d in folder_names:
        for p in sorted(glob.glob(os.path.join(data, "transcripts", d, "*.md"))):
            head = open(p, encoding="utf-8").read(3000)
            m = re.search(r"^- راستہ:\s*(.+)$", head, re.M)
            if m and nfc(m.group(1)) == want:
                return p
            if m and base and nfc(os.path.basename(m.group(1))) == base:
                loose = loose or p
    return loose


def split(text):
    """(header lines, body lines) of a transcript file."""
    head, _, body = text.partition("\n---\n")
    return head.strip().splitlines(), body.strip().splitlines()


def stamps(body):
    """{ts: line text} for body lines '[h:mm:ss] text' (lines sharing a ts are joined, so an «ع:» line is not lost)."""
    out = {}
    for l in body:
        m = TS_LINE.match(l.strip())
        if m:
            out[m.group(1)] = f"{out[m.group(1)]} / {m.group(2)}" if m.group(1) in out else m.group(2)
    return out


def secs(ts):
    h, m, s = (int(x) for x in ts.split(":"))
    return h * 3600 + m * 60 + s


def toc(slug):
    """[(page, level, title)] from src/cards/books/<slug>_toc.py, or []."""
    p = os.path.join(BOOKS_DIR, f"{slug}_toc.py")
    return list(runpy.run_path(p).get("HEADINGS", [])) if os.path.exists(p) else []


def card_file(slug, key):
    return os.path.join(BOOKS_DIR, slug, f"{slug}_{key}.py")


def item_key(item):
    return item.get("key") or item["date"]


def main(argv):
    data = DATA
    if "--data" in argv:
        i = argv.index("--data"); data = argv[i + 1]; argv = argv[:i] + argv[i + 2:]
    ids = argv
    allq = queue_items()
    byid = {i["id"]: i for i in allq}
    items = [byid[i] for i in ids]
    slug = items[0]["book"]
    assert all(i["book"] == slug for i in items), "one book per pack"
    seq = book_items(slug)
    pos = [seq.index(i) for i in items]
    out = [f"# Pack {ids[0]} · {SLUGS[slug]} · {len(items)} lesson(s)", "",
           "Read all of this once, then write the card file(s). Paths are relative to the wifaq-cards repo root.", ""]
    out += ["## Brief", open(os.path.join(BOOKS_DIR, "BRIEF.md"), encoding="utf-8").read(), "",
            "## Template (src/cards/books/TEMPLATE.py)", "```python",
            open(os.path.join(BOOKS_DIR, "TEMPLATE.py"), encoding="utf-8").read(), "```", ""]
    t = toc(slug)
    out += ["## Contents of the book (page · heading); use these exact headings as `topic`"]
    out += [f"- {p} · {'  ' * (lv - 1)}{h}" for p, lv, h in t] or ["(contents list not made yet: use the teacher's own heading words)"]
    out.append("")
    prev = next((seq[k] for k in range(pos[0] - 1, -1, -1) if seq[k].get("state") == "done"), None)
    out.append("## Previous lesson's last cards")
    if prev and os.path.exists(card_file(slug, item_key(prev))):
        for c in runpy.run_path(card_file(slug, item_key(prev)))["CARDS"][-2:]:
            out.append(f"- {prev['id']} · {c.get('ts')} · {c.get('topic')} {c.get('ayah') or ''} · {c.get('title')} · «{c.get('start')}»")
    else:
        out.append("(none carded yet: this lesson may be the first of the book)")
    out.append("")
    for it in items:
        p = find_transcript(it, data)
        out += [f"## Lesson {it['id']} → write {os.path.relpath(card_file(slug, item_key(it)), REPO)}",
                f"LESSON = \"{item_key(it)}\" · RECORDING = \"{os.path.basename(it.get('path') or it.get('file', ''))}\" · MINUTES = {it.get('minutes')}"]
        if not p:
            out += ["(NO TRANSCRIPT FOUND: stop and tell Claude)", ""]
            continue
        head, body = split(open(p, encoding="utf-8").read())
        out += [l for l in head if l.startswith(("- وقت:", "- خلا:", "- دورانیہ:"))]
        out += [f"Transcript: {p}", "```"] + body + ["```", ""]
    nxt = seq[pos[-1] + 1] if pos[-1] + 1 < len(seq) else None
    out.append("## Next lesson's opening lines (your last card ends before this)")
    np_ = find_transcript(nxt, data) if nxt else None
    out += (["```"] + split(open(np_, encoding="utf-8").read())[1][:12] + ["```"]) if np_ else ["(not available)"]
    d = os.path.join(REPO, ".cache", "pack", ids[0])
    os.makedirs(d, exist_ok=True)
    open(os.path.join(d, "pack.md"), "w", encoding="utf-8").write("\n".join(out) + "\n")
    os.makedirs(os.path.join(BOOKS_DIR, slug), exist_ok=True)
    print(os.path.join(d, "pack.md"), f"{sum(len(x) for x in out) // 1000} k chars")


if __name__ == "__main__":
    main(sys.argv[1:])
