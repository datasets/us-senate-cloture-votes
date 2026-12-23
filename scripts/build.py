"""Build data/cloture-votes.csv and data/by-congress.csv from archive/.
    python3 scripts/build.py        (standard library only; run scripts/fetch.py first)

Stops if a row can't be read, a result doesn't fit the votes cast and the number needed, a count drifts from
the published one, or a new kind of item appears.
"""
import collections, csv, datetime, json, pathlib, re, sys

csv.field_size_limit(10**7)
ROOT = pathlib.Path(__file__).resolve().parent.parent
rows = list(csv.DictReader(open(ROOT / "archive" / "roll-calls.csv")))
full = {r["id"]: r["question"] for r in csv.DictReader(open(ROOT / "archive" / "full-questions.csv"))}
src = json.loads((ROOT / "archive" / "sources.json").read_text())
published = {int(r["congress"]): (int(r["cloture_votes"]), int(r["cloture_invoked"]))
             for r in csv.DictReader(open(ROOT / "archive" / "published-counts.csv"))}
FIFTHS, THIRDS, HALF = "three fifths of all senators", "two thirds of those voting", "majority of those voting"
RULE = {"3/5": FIFTHS, "2/3": THIRDS, "1/2": HALF}
NOMINATIONS_CHANGE, GROUPS_CHANGE = "2013-11-21", "2025-09-11"
# Bills that would change the Senate's standing rules need two thirds. Voteview marks two others so by mistake.
RULES_BILLS = {("109", "S2349"), ("110", "S1")}
# One vote on five State Department nominees (CRS report RL32878, note 9; Brookings Vital Statistics table 6-7, note a).
GROUPS = {"RS1030349": 5}


def stop(msg):
    sys.exit("build: " + msg)


def years(c):
    y = 1787 + 2 * c
    return f"{y}–{y + 1}" if (y + 1) % 100 == 0 else f"{y}–{(y + 1) % 100:02d}"


def number(s):
    return str(int(float(s))) if s else ""


out = []
for r in rows:
    label = (r["vote_question"] + r["vote_result"]).lower()
    old = r["congress"] == "100"
    if old:
        if not r["dtl_desc"].startswith("TO INVOKE CLOTURE"):
            continue
        question = "To invoke cloture"
    elif "cloture" in label:
        question = r["vote_question"]
    elif re.search("motion to invoke cloture", full.get(r["id"], ""), re.I):
        question = full[r["id"]]
    elif "cloture" in full.get(r["id"], "").lower():
        stop(f"{r['id']}: unclear question {full[r['id']]}")
    else:
        continue
    c, yes, no, item, desc = int(r["congress"]), int(r["yea_count"]), int(r["nay_count"]), r["bill_number"], " ".join(r["vote_desc"].split())
    # what the vote was on
    prefix = re.match(r"[A-Z]*", item).group()
    nominees = ""
    if old:
        desc = re.sub(r"^TO INVOKE CLOTURE, THERE ?BY LIMITING DEBATE,? ON ", "", " ".join(r["dtl_desc"].split()))
        desc = re.sub(r"\s*MOTION (ADOPTED|REJECTED),.*$", "", desc)
        on = "nomination" if re.match(r"(CONFIRMING|THE CONFIRMATION OF) ", desc) else "legislation"
    elif prefix == "PN":
        on = "nomination"
        n = GROUPS.get(r["id"]) or desc.count("; and ") + 1
        if n > 1:
            on, nominees, desc = "group of nominations", n, f"{n} nominees considered together"
    elif prefix == "SRES" and "en bloc consideration" in desc:
        on = "resolution to group nominations"
    elif prefix == "TREATYDOC":
        on = "treaty"
    elif prefix in ("S", "HR", "SRES", "SJRES", "HJRES", "SCONRES", "HCONRES"):
        on = "legislation"
    else:
        stop(f"{r['id']}: new kind of item {item!r}")
    if on == "nomination":
        nominees = 1
    # how many yes votes were needed
    if old:
        needed = FIFTHS
    else:
        needed = RULE.get(r["majority_requirement"]) or stop(f"{r['id']}: requirement {r['majority_requirement']!r}")
        may_be_half = (on in ("nomination", "group of nominations") and r["date"] >= NOMINATIONS_CHANGE) or \
                      (on == "resolution to group nominations" and r["date"] >= GROUPS_CHANGE)
        if (needed == HALF and not may_be_half) or (needed == THIRDS and (r["congress"], item) not in RULES_BILLS):
            needed = FIFTHS
    if old:
        agreed = "MOTION ADOPTED" in r["dtl_desc"] or ("MOTION REJECTED" not in r["dtl_desc"] and yes >= 60)
    elif re.search(r"(Agreed to|Rejected)$", r["vote_result"]):
        agreed = r["vote_result"].endswith("Agreed to")
    else:
        stop(f"{r['id']}: result {r['vote_result']!r}")
    # 59 is enough when two or more seats are vacant; a tie is settled by the Vice President
    if {FIFTHS: yes >= 60, THIRDS: yes >= 2 * no, HALF: yes > no}[needed] != agreed and not (needed == HALF and yes == no):
        stop(f"{r['id']}: {yes}-{no} doesn't fit {agreed} with {needed}")
    out.append({"vote_id": r["id"], "congress": c, "years": years(c), "date": r["date"],
                "session": number(r["session"]) or (1 if r["date"] < "1988" else 2), "roll_call_number": number(r["clerk_rollnumber"]),
                "question": question, "vote_on": on, "item_number": "" if on == "group of nominations" else item, "subject": desc,
                "nominees": nominees, "needed": needed, "yes_votes": yes, "no_votes": no, "result": "agreed" if agreed else "rejected"})
out.sort(key=lambda x: (x["congress"], x["vote_id"]))
if len({x["vote_id"] for x in out}) != len(out):
    stop("vote_id repeats")

NOM = ("nomination", "group of nominations")
cong = []
for c in range(100, max(map(int, src["rollCalls"])) + 1):
    v = [x for x in out if x["congress"] == c]
    n = lambda f: sum(1 for x in v if f(x))
    ends = f"{1789 + 2 * c}-01-03"
    done = src["retrieved"] >= ends
    cong.append({"congress": c, "years": years(c), "first_year": 1787 + 2 * c, "status": "complete" if done else "unfinished",
                 "last_roll_call": src["rollCalls"][str(c)]["last"], "cloture_votes": len(v),
                 "agreed": n(lambda x: x["result"] == "agreed"), "rejected": n(lambda x: x["result"] == "rejected"),
                 "on_nominations": n(lambda x: x["vote_on"] in NOM), "on_nominations_agreed": n(lambda x: x["vote_on"] in NOM and x["result"] == "agreed"),
                 "on_group_resolutions": n(lambda x: x["vote_on"] == "resolution to group nominations"),
                 "on_legislation_and_treaties": n(lambda x: x["vote_on"] in ("legislation", "treaty")),
                 "on_legislation_and_treaties_agreed": n(lambda x: x["vote_on"] in ("legislation", "treaty") and x["result"] == "agreed"),
                 "needing_only_a_majority": n(lambda x: x["needed"] == HALF)})
    if c in published:
        # Brookings counts the 1993 vote on five nominees as five votes
        want = published[c][0] - (4 if c == 103 else 0)
        if abs(len(v) - want) > 1 or abs(cong[-1]["agreed"] - published[c][1]) > 1:
            stop(f"{c}th Congress: {len(v)} votes, {cong[-1]['agreed']} agreed; published {published[c]}")
if len(cong) < 20 or len(out) < 2400:
    stop("too few rows")

(ROOT / "data").mkdir(exist_ok=True)
for name, rs in (("cloture-votes", out), ("by-congress", cong)):
    with open(ROOT / "data" / f"{name}.csv", "w", newline="") as f:
        w = csv.DictWriter(f, list(rs[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rs)
    print(name, len(rs))
