# <Book> · cards drafted from the <KEY> lesson (transcript "<file>.md")
BOOK = "<slug>"                  # tibyan | baydawi | taysir | nukhba
LESSON = "<KEY>"                 # the recording date, e.g. "2025-03-08" (second recording on a date: "2025-03-08-2")
RECORDING = "<recording file name>"
MINUTES = None                   # length of the recording in minutes


def U(ts):                       # the teacher says this at this transcript timestamp
    return {"t": "u", "v": ts}


def R(ts):                       # the book's Arabic, as the teacher reads it at this timestamp (an «ع:» line)
    return {"t": "r", "v": ts}


A = {"t": "a", "v": ""}          # your own wording, nothing supports it: use rarely

CARDS = [
    {
        "topic": "…",                       # exact heading text from the pack's contents list
        "ayah": "",                         # Baydawi only: "2:8-9"
        "ts": "0:00:08",                    # where the teacher starts this sub-topic
        "title": "…",                       # short Urdu title
        "start": "…",                       # first words of the passage as he read it
        "tamheed": [("…", [U("0:00:08")])],
        "masala": [("…", [U("0:01:00"), R("0:00:40")])],
        "dalil": [],
        "ikhtilaf": [],
        "faida": [],
        "lughat": [("…", "…", [U("0:01:00")])],
    },
]
GAPS = []    # [("<heading or verse>", "what the book has there and why the recording doesn't explain it")]
NOTES = []   # for Claude only: teacher-vs-book conflicts, garbled quotes, anything doubtful
