#!/usr/bin/env python3
"""Rebuild the generated parts of README.md (diff block, recent commits, project tables).
Standard library only. Run: python3 scripts/render.py"""
import json, os, sys, urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CFG = json.loads((ROOT / "config.json").read_text())
README = ROOT / "README.md"


def api(url):
    req = urllib.request.Request(url, headers={"Accept": "application/vnd.github+json", "User-Agent": "profile-readme"})
    tok = os.environ.get("GITHUB_TOKEN")
    if tok:
        req.add_header("Authorization", f"Bearer {tok}")
    return json.load(urllib.request.urlopen(req, timeout=15))


def ago(iso):
    t = datetime.fromisoformat(iso.replace("Z", "+00:00"))
    s = int((datetime.now(timezone.utc) - t).total_seconds())
    for unit, sec in (("d", 86400), ("h", 3600), ("m", 60)):
        if s >= sec:
            return f"{s // sec}{unit}"
    return "now"


def clip(s, n):
    s = " ".join(str(s).split())
    return s if len(s) <= n else s[: n - 1] + "…"


def fetch_feed(limit=4):
    """Latest pushes to other public repos. The events API omits messages, so read each head commit."""
    try:
        events = api(f"https://api.github.com/users/{CFG['github_user']}/events/public?per_page=50")
    except Exception as e:
        print(f"feed fetch failed ({e})", file=sys.stderr)
        return None
    out, seen = [], set()
    for ev in events:
        repo = ev["repo"]["name"]
        if ev.get("type") != "PushEvent" or repo.lower() == CFG["profile_repo"].lower():
            continue
        head = ev["payload"].get("head")
        if not head or head in seen:
            continue
        seen.add(head)
        try:
            c = api(f"https://api.github.com/repos/{repo}/commits/{head}")
            lines = [l.strip() for l in c["commit"]["message"].splitlines() if l.strip()]
        except Exception:
            continue
        msg = lines[0]
        if msg.startswith("Merge pull request") and len(lines) > 1:
            msg = lines[1]  # the PR title beats "Merge pull request #8 from ..."
        out.append(dict(sha=head[:7], repo=repo.split("/")[-1], msg=msg, ago=ago(ev["created_at"])))
        if len(out) >= limit:
            break
    return out


def diff_block():
    removed = CFG.get("diff_removed", ["an idea in a notebook"])
    now = ", ".join(x.strip() for x in CFG["now"].replace(" and ", ",").split(",") if x.strip())
    added = [("name", CFG["name"]), ("role", CFG["role"]), ("how", CFG["how"]), ("now", now), ("open_to", CFG["open_to"])]
    projs = CFG["projects"][:4]
    user = CFG["github_user"].lower()
    L = ["```diff", f"diff --git a/idea.md b/{user}.md", "index 0000000..a1b2c3d 100644",
         f"@@ -1,{len(removed)} +1,{len(added)} @@ about"]
    L += [f"- {r}" for r in removed]
    L += [f"+ {k + ':':<9} {v}" for k, v in added]
    L.append(f"@@ -{len(removed)},0 +{len(added) + 1},{len(projs)} @@ projects")
    L += [f"+ {p['name']:<15} {p['status']}" for p in projs]
    L += ["\\ No newline at end of file", "```"]
    return "\n".join(L)


def commits_block(feed, stamp):
    L = ["```console", "$ git log --oneline"]
    if feed:
        L += [f"{e['sha']} {clip(e['repo'] + ': ' + e['msg'], 80)}  ({e['ago']})" for e in feed]
    else:
        L.append("(no recent public pushes)")
    L += [f"# live · updated {stamp}", "```"]
    return "\n".join(L)


def projects_table():
    rows = ["| Project | Status | What it does |", "|---|---|---|"]
    for p in CFG["projects"]:
        name = f"[{p['name']}]({p['url']})" if p.get("url") else f"{p['name']} (private)"
        rows.append(f"| {name} | {p['status']} | {p.get('desc') or p['line']} |")
    return "\n".join(rows)


def recent_repos_table():
    try:
        repos = api(f"https://api.github.com/users/{CFG['github_user']}/repos?per_page=100&sort=pushed")
    except Exception as e:
        print(f"repo fetch failed ({e})", file=sys.stderr)
        return None
    skip = {n.lower() for n in CFG.get("table_exclude", [])}
    rows = []
    for r in repos:
        if r["fork"] or r["archived"] or r["name"].lower() in skip or not r.get("description"):
            continue
        if (datetime.now(timezone.utc) - datetime.fromisoformat(r["pushed_at"].replace("Z", "+00:00"))).days > CFG.get("table_max_age_days", 365):
            continue
        desc = " ".join(r["description"].split()).replace("|", "/")
        if len(desc) > 110:
            desc = desc[:110].rsplit(" ", 1)[0].rstrip(".,:") + "…"
        rows.append(f"| [{r['name']}]({r['html_url']}) | {desc} | {r.get('language') or ''} | {ago(r['pushed_at'])} ago |")
        if len(rows) >= CFG.get("table_repos", 5):
            break
    return "| Repo | What it does | Language | Last push |\n|---|---|---|---|\n" + "\n".join(rows)


def fill(text, name, content):
    a, b = f"<!-- {name}:START -->", f"<!-- {name}:END -->"
    if content is None or a not in text or b not in text:
        return text
    return text[: text.index(a) + len(a)] + "\n" + content + "\n" + text[text.index(b):]


if __name__ == "__main__":
    text = README.read_text(encoding="utf-8")
    stamp = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    feed = fetch_feed()
    text = fill(text, "HERO", diff_block())
    if feed is not None:  # keep the previous commits block if GitHub could not be reached
        text = fill(text, "COMMITS", commits_block(feed, stamp))
    text = fill(text, "PROJECTS", projects_table())
    text = fill(text, "REPOS", recent_repos_table())
    README.write_text(text, encoding="utf-8")
    print("README.md updated")
