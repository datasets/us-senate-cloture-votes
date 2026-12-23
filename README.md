The US Senate has held about 330 votes to end debate since January 2025, about three times as many as in 2007–08. Nearly three in four were on nominations. This dataset lists every such vote, known as a cloture vote, since 1987, with totals for each two-year Congress.

Updated monthly from Voteview's list of Senate roll calls. The present Congress, the 119th, isn't over: it runs until 3 January 2027.

A senator can hold up a decision by keeping debate going, which is called a filibuster. Cloture is the vote that stops it. On bills it takes three fifths of all senators, normally 60.

## What stands out

- **The growth is in nominations.** They had 80 cloture votes from 1987 to 2012, and about 1,200 since. The rules changed in 2013 (see below).
- **Votes on bills peaked earlier.** There were 121 on bills and treaties in 2015–16, against 80 so far in 2025–26.
- **On bills, about half succeed.** The Senate has agreed to end debate in about 560 of 1,120 votes since 1987. In 1995–96 it was 9 of 48.
- **More yes than no is often not enough.** About 500 votes failed although more senators voted yes than no, because they needed 60.
- **One bill can take many votes.** A government funding bill had 15 in October and November 2025, more than any other bill here.

## When the rules changed

- **21 November 2013:** nominations, except to the Supreme Court, [need only a majority](https://www.everycrsreport.com/reports/R43331.html) of those voting.
- **6 April 2017:** the same [applies to the Supreme Court](https://www.everycrsreport.com/reports/R44819.html).
- **3 April 2019:** the threshold stayed the same, but debate after cloture on most nominations was [cut from 30 hours to two](https://www.everycrsreport.com/reports/RL31980.html).
- **11 and 17 September 2025:** a majority can end debate on [many nominees at once](https://www.everycrsreport.com/reports/R48729.html), first on the resolution that groups them and then on the group. This leaves out judges and the most senior posts, such as cabinet secretaries.

Bills still need three fifths. We found no later change in the roll calls up to 20 December 2026.

## Data

- `data/by-congress.csv`: votes held, agreed and rejected in each Congress, and how many were on nominations.
- `data/cloture-votes.csv`: one row per vote, with the date, question, subject, yes and no votes, number needed and result. It doesn't show how each senator voted.

## Caveats

- **Totals before and after November 2013 aren't like for like.** More votes don't by themselves mean more filibusters.
- **A cloture vote is not a filibuster.** The Congressional Research Service (CRS) [warns](https://www.everycrsreport.com/reports/RL32878.html) that either can happen without the other.
- **These are votes held, not motions filed.** Many motions are withdrawn or overtaken before a vote.
- **A group of nominees counts as one vote.** Six successful votes since September 2025 covered about 480 people.
- **We corrected some of Voteview's labels.** Its file calls 19 cloture votes only "On the Motion", though its fuller wording says what they were. For 12 votes, its number needed didn't fit the Senate's rules.
- **Our counts are close to published ones.** For 1987 to 2024 they are within one of [Brookings' table](https://www.brookings.edu/wp-content/uploads/2026/04/6-7-Full.pdf), once its count of one 1993 vote as five is allowed for.

## Source and licence

Source: Lewis, Jeffrey B., Keith Poole, Howard Rosenthal, Adam Boche, Aaron Rudkin, and Luke Sonnet (2026). [Voteview: Congressional Roll-Call Votes Database](https://voteview.com/data), retrieved 23 December 2026. Rule changes are from CRS reports.

Licence: Voteview states none for this data. Its download page says only: "Please cite the dataset as:", followed by the citation above. The votes themselves are public record. DataHub's own compilation and notes are under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

## Upkeep

A job runs on the 6th of each month: `scripts/fetch.py`, then `scripts/build.py` (Python 3, standard library only). It stops if roll calls are missing or a result doesn't fit the votes cast. If the Senate changes its rules again, update `scripts/build.py` and the list above.
