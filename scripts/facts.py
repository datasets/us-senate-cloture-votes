"""Print the figures quoted in README.md, datapackage.json, the chart titles and the promotion pack, from data/.
    python3 scripts/facts.py
"""
import collections, csv, pathlib

D = pathlib.Path(__file__).resolve().parent.parent / "data"
C = list(csv.DictReader(open(D / "by-congress.csv")))
V = list(csv.DictReader(open(D / "cloture-votes.csv")))
P = {int(r["congress"]): r for r in csv.DictReader(open(D.parent / "archive" / "published-counts.csv"))}
print("Congress: votes, agreed | nominations, agreed | group resolutions | legislation and treaties, agreed | only a majority needed")
for r in C:
    p = P.get(int(r["congress"]))
    print(r["congress"], r["years"], r["status"], "to", r["last_roll_call"] + ":", r["cloture_votes"], r["agreed"], "|", r["on_nominations"], r["on_nominations_agreed"], "|",
          r["on_group_resolutions"], "|", r["on_legislation_and_treaties"], r["on_legislation_and_treaties_agreed"], "|", r["needing_only_a_majority"],
          f"| published {p['cloture_votes']}, {p['cloture_invoked']}" if p else "")
s = lambda k, rs=C: sum(int(r[k]) for r in rs)
last, old = C[-1], next(r for r in C if r["years"] == "2007–08")
print("rows:", len(V), len(C))
print(f"2025-26 over 2007-08: {int(last['cloture_votes']) / int(old['cloture_votes']):.2f}; nominations' share in 2025-26: {int(last['on_nominations']) / int(last['cloture_votes']):.3f}")
print(f"legislation and treaties since 1987: {s('on_legislation_and_treaties')} votes, {s('on_legislation_and_treaties_agreed')} agreed")
print("nominations, 1987 to 2012:", s("on_nominations", C[:13]), "| from 2013:", s("on_nominations", C[13:]))
half = [v for v in V if v["needed"].startswith("majority")]
print("needing only a majority:", len(half), "rejected:", [(v["date"], v["yes_votes"], v["no_votes"]) for v in half if v["result"] == "rejected"])
n13 = [v for v in V if v["congress"] == "113" and "nomination" in v["vote_on"]]
print("2013-14 nomination votes needing three fifths / a majority:", collections.Counter(v["needed"] for v in n13))
print("2013-11-21 votes:", [(v["roll_call_number"], v["yes_votes"], v["no_votes"], v["needed"], v["subject"][:40]) for v in V if v["date"] == "2013-11-21"])
print("group votes:", [(v["date"], v["nominees"], v["yes_votes"], v["no_votes"], v["result"]) for v in V if v["vote_on"] == "group of nominations"])
g = [int(v["nominees"]) for v in V if v["vote_on"] == "group of nominations" and v["congress"] == "119" and v["result"] == "agreed"]
print("119th: groups agreed", len(g), "covering", sum(g))
print("group resolutions:", [(v["date"], v["yes_votes"], v["no_votes"], v["result"]) for v in V if v["vote_on"].startswith("resolution")])
print("most votes on one item:", collections.Counter((v["congress"], v["item_number"]) for v in V if v["item_number"]).most_common(6))
print("ties agreed:", sum(v["yes_votes"] == v["no_votes"] and v["result"] == "agreed" for v in V))
print("two thirds needed:", [(v["date"], v["item_number"]) for v in V if v["needed"].startswith("two")])
print("three fifths needed, yes votes among those agreed, lowest:", min(int(v["yes_votes"]) for v in V if v["needed"].startswith("three") and v["result"] == "agreed"))
short = [v for v in V if v["needed"].startswith("three") and v["result"] == "rejected" and int(v["yes_votes"]) > int(v["no_votes"])]
print("rejected though more voted yes than no:", len(short), "of", sum(v["needed"].startswith("three") for v in V))
last_leg = [v for v in V if v["congress"] == "119" and v["vote_on"] in ("legislation", "treaty")]
print("119th legislation, by item:", collections.Counter(v["item_number"] for v in last_leg).most_common(5))
