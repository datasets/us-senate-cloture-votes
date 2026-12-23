"""Download Voteview's Senate roll calls and keep the rows that are, or might be, cloture votes.
    python3 scripts/fetch.py        (standard library only)

Voteview's file (15 MB, every Senate roll call since 1789) is not kept. Its address, size and hash go
into archive/sources.json, and two extracts are written:
  archive/roll-calls.csv      roll calls since the 100th Congress (1987) labelled as cloture votes, plus
                              those labelled only "On the Motion" or "On the Motion to Proceed"
  archive/full-questions.csv  the full wording of those vaguely labelled ones, or their title if that is what says cloture, from Voteview's API.
                              The file's short label hides about 20 cloture votes. Only new ones are asked for.
No individual senator's vote is kept.
"""
import csv, datetime, hashlib, io, json, pathlib, sys, time, urllib.request

csv.field_size_limit(10**7)
ARCHIVE = pathlib.Path(__file__).resolve().parent.parent / "archive"
UA = "datahub-commons-refresh/1.0 (+https://github.com/datasets)"
URL = "https://voteview.com/static/data/out/rollcalls/Sall_rollcalls.csv"
API = "https://voteview.com/api/download?rollcall_id="
KEEP = ["congress", "rollnumber", "date", "session", "clerk_rollnumber", "majority_requirement", "yea_count",
        "nay_count", "bill_number", "vote_result", "vote_desc", "vote_question", "dtl_desc"]
VAGUE = {"On the Motion", "On the Motion to Proceed"}


def get(url):
    for attempt in range(1, 6):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=150) as r:
                return r.read()
        except Exception as e:  # noqa: BLE001 - retry network errors, then fail loudly
            if attempt == 5:
                sys.exit(f"fetch: {url[:120]}: {e}")
            time.sleep(8 * attempt)


def vid(r):
    return f"RS{int(r['congress']):03d}{int(r['rollnumber']):04d}"


body = get(URL)
rows = [r for r in csv.DictReader(io.StringIO(body.decode("utf-8"))) if int(r["congress"]) >= 100]
if not rows or any(k not in rows[0] for k in KEEP):
    sys.exit("fetch: Voteview's columns changed")
by = {}
for r in rows:
    by.setdefault(int(r["congress"]), []).append(int(r["rollnumber"]))
for c, n in by.items():
    if sorted(n) != list(range(1, len(n) + 1)):
        sys.exit(f"fetch: roll calls missing or repeated in the {c}th Congress")

keep = []
for r in rows:
    label = (r["vote_question"] + r["vote_result"]).lower()
    old = r["congress"] == "100" and "cloture" in r["dtl_desc"].lower()
    if "cloture" in label or old or r["vote_question"] in VAGUE:
        keep.append({"id": vid(r), **{k: r[k] for k in KEEP}})

qfile = ARCHIVE / "full-questions.csv"
full = {r["id"]: r["question"] for r in csv.DictReader(open(qfile))} if qfile.exists() else {}
todo = [r["id"] for r in keep if r["vote_question"] in VAGUE and r["id"] not in full]
for i in range(0, len(todo), 40):
    for x in json.loads(get(API + ",".join(todo[i:i + 40])))["rollcalls"]:
        title, text = x.get("vote_title") or "", x.get("vote_question_text") or ""
        # one vote (RS1120040) is a cloture vote by its title only; votes to reconsider mention cloture later in the title
        full[x["id"]] = " ".join((title if title.lower().startswith("motion to invoke cloture") else text or title).split())
    time.sleep(1)
missing = [i for i in todo if not full.get(i)]
if missing:
    sys.exit(f"fetch: no full question for {missing[:10]}")

ARCHIVE.mkdir(exist_ok=True)
with open(ARCHIVE / "roll-calls.csv", "w", newline="") as f:
    w = csv.DictWriter(f, ["id"] + KEEP, lineterminator="\n")
    w.writeheader()
    w.writerows(keep)
with open(qfile, "w", newline="") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(["id", "question"])
    w.writerows(sorted(full.items()))
last = {}
for r in rows:
    last[int(r["congress"])] = max(last.get(int(r["congress"]), ""), r["date"])
meta = {"retrieved": datetime.date.today().isoformat(), "userAgent": UA,
        "rollCalls": {str(c): {"count": len(n), "last": last[c]} for c, n in sorted(by.items())},
        "files": [{"name": "Sall_rollcalls.csv", "url": URL, "bytes": len(body), "sha256": hashlib.sha256(body).hexdigest(), "kept": "extract only"},
                  {"name": "full-questions.csv", "url": API + "<ids>", "kept": "question text only"}]}
(ARCHIVE / "sources.json").write_text(json.dumps(meta, indent=2) + "\n")
print(f"{len(rows)} roll calls since 1987, {len(keep)} kept, {len(todo)} full questions fetched, last {rows[-1]['date']}")
