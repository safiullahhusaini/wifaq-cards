"""Compact view of queue.json for a run's cold start (1 Dec 2026): settings + open items only, one line each.

    python3 src/auto/open_items.py            # instead of reading the whole queue.json (it holds ~250 done items)
"""
import json, os, collections

q = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "queue.json"), encoding="utf-8"))
print("settings:", json.dumps({k: v for k, v in q["settings"].items() if not k.endswith("note")}, ensure_ascii=False))
c = collections.Counter((i.get("book") or "eng", i.get("state")) for i in q["items"])
print("counts:", ", ".join(f"{b}/{s} {n}" for (b, s), n in sorted(c.items(), key=str)))
for i in q["items"]:
    if i.get("state") in ("done", "skip"):
        continue
    if i.get("state") == "wait_transcript" and i.get("book") in q["settings"].get("lean", {}).get("books", []):
        continue   # counted above; prep_pack / the readiness step look them up when needed
    extra = " · ".join(str(i[k]) for k in ("date", "minutes", "repair", "needs") if i.get(k))
    print(f"- {i['id']} [{i.get('state')}] {extra} {('· claim ' + i['claim']['run']) if i.get('claim') else ''}"
          f" {('· ' + (i.get('title') or '')[:160]) if i.get('kind') == 'eng' else ''}")
