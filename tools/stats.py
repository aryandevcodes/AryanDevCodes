#!/usr/bin/env python3
"""Draws assets/stats/dashboard.svg from live GitHub data. Standard library only.

  python3 tools/stats.py --placeholder      # "awaiting first sync" card
  GITHUB_TOKEN=... python3 tools/stats.py   # real data (what the Action runs)
"""
import json, os, sys, datetime, urllib.request
from pathlib import Path
from pixel import *

USER = "AryanDevCodes"
OUT = Path(__file__).resolve().parent.parent / "assets/stats/dashboard.svg"
QUERY = """query($login:String!){user(login:$login){
 followers{totalCount} following{totalCount}
 repositories(first:100,ownerAffiliations:OWNER,isFork:false,privacy:PUBLIC,orderBy:{field:PUSHED_AT,direction:DESC}){
  totalCount nodes{name pushedAt stargazerCount forkCount languages(first:10,orderBy:{field:SIZE,direction:DESC}){edges{size node{name}}}}}
 contributionsCollection{totalCommitContributions totalPullRequestContributions totalIssueContributions
  contributionCalendar{totalContributions weeks{contributionDays{contributionCount weekday}}}}}}"""

def fetch():
    req = urllib.request.Request("https://api.github.com/graphql",
        data=json.dumps({"query": QUERY, "variables": {"login": USER}}).encode(),
        headers={"Authorization": "bearer " + os.environ["GITHUB_TOKEN"], "User-Agent": USER})
    res = json.load(urllib.request.urlopen(req, timeout=30))
    if res.get("errors"):
        sys.exit(f"GitHub API error: {res['errors']}")   # keeps the last good card
    return res["data"]["user"]

def frame(h, title):
    s = Svg(440, h, title)
    s.rect(0, 0, 440, h, BRD); s.rect(1, 1, 438, h-2, BG2); s.rect(1, 1, 438, 18, SURF)
    s.text(11, 7, "[06]", CYA); s.text(41, 7, "GITHUB ACTIVITY", TXT)
    return s

def placeholder():
    s = frame(80, "GitHub activity: awaiting first sync")
    for y, t, c in ((32, "AWAITING FIRST SYNC", PUR), (48, "NO NUMBERS SHOWN UNTIL REAL DATA ARRIVES.", MUT),
                    (60, "RUN THE PIXEL STATS ACTION ONCE.", MUT)):
        s.text(220 - width(t)//2, y, t, c)
    s.save(OUT)

def render(u):
    cc, repos = u["contributionsCollection"], u["repositories"]
    cal = cc["contributionCalendar"]
    s = frame(252, f"{USER}: GitHub activity and repository statistics")
    s.text(14, 27, f"{cal['totalContributions']} CONTRIBUTIONS / LAST 12 MONTHS", GRN)
    weeks = cal["weeks"][-53:]
    peak = max((d["contributionCount"] for w in weeks for d in w["contributionDays"]), default=0) or 1
    shades = (SURF, "#2E2A5E", "#5B4B9E", PUR, CYA)
    for i, w in enumerate(weeks):
        for d in w["contributionDays"]:
            n = d["contributionCount"]
            level = 0 if not n else min(4, 1 + int(3.999 * n / peak))
            s.rect(35 + i*7, 40 + d["weekday"]*7, 6, 6, shades[level])
    s.text(14, 97, "LANGUAGES BY CODE SIZE", CYA)
    sizes = {}
    for r in repos["nodes"]:
        for e in r["languages"]["edges"]:
            sizes[e["node"]["name"]] = sizes.get(e["node"]["name"], 0) + e["size"]
    total = sum(sizes.values()) or 1
    for i, (name, v) in enumerate(sorted(sizes.items(), key=lambda kv: -kv[1])[:5]):
        y = 110 + i*11; pct = 100*v/total
        s.text(14, y, name[:11], TXT); s.rect(84, y+1, 90, 5, SURF)
        s.rect(84, y+1, max(1, round(0.9*pct)), 5, (PUR, CYA, GRN, PNK, MUT)[i])
        s.text(180, y, f"{pct:.0f}%", MUT)
    s.text(230, 97, "REPOSITORY STATS", CYA)
    rows = (("PUBLIC REPOS", repos["totalCount"]),
            ("STARS", sum(r["stargazerCount"] for r in repos["nodes"])),
            ("FORKS", sum(r["forkCount"] for r in repos["nodes"])),
            ("FOLLOWERS", u["followers"]["totalCount"]),
            ("FOLLOWING", u["following"]["totalCount"]),
            ("COMMITS / YR", cc["totalCommitContributions"]),
            ("PRS / YR", cc["totalPullRequestContributions"]),
            ("ISSUES / YR", cc["totalIssueContributions"]))
    for i, (k, v) in enumerate(rows):
        y = 110 + i*10
        s.text(230, y, k, MUT); s.text(426 - width(str(v)), y, str(v), TXT)
    s.rect(14, 197, 412, 1, BRD)
    s.text(14, 204, "RECENTLY PUSHED", CYA)
    recent = [r for r in repos["nodes"] if r["name"] != USER][:2]
    for i, r in enumerate(recent):
        s.text(120, 204 + i*11, f"{r['name'][:36]}  {r['pushedAt'][:10]}", TXT)
    s.text(14, 240, f"SYNCED {datetime.date.today().isoformat()}", MUT)
    s.save(OUT)

if __name__ == "__main__":
    OUT.parent.mkdir(parents=True, exist_ok=True)
    placeholder() if "--placeholder" in sys.argv else render(fetch())
