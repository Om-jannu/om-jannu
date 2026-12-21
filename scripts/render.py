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



def alerts_block():
    now = ", ".join(f"**{x.strip()}**" for x in CFG["now"].replace(" and ", ",").split(",") if x.strip())
    return f"> [!NOTE]\n> Now building {now}.\n\n> [!TIP]\n> {CFG['open_to']}. Say hi through any link above."


def latest_tag(url):
    """Latest GitHub release tag for a public project, or None."""
    if not url:
        return None
    try:
        return api(url.replace("https://github.com/", "https://api.github.com/repos/") + "/releases/latest")["tag_name"]
    except Exception:
        return None


def graph_block():
    L = ["```mermaid", "gitGraph", '   commit id: "idea"']
    for p in CFG["projects"][:4]:
        name = p["name"]
        tag = latest_tag(p.get("url")) if p["status"] == "live" else None
        L += [f'   branch "{name}"', f'   checkout "{name}"', f'   commit id: "{name}: {p["status"]}"']
        L.append("   checkout main")
        if p["status"] == "live":
            L.append(f'   merge "{name}"' + (f' tag: "{tag}"' if tag else ""))
    L += [f'   commit id: "{CFG["open_to"]}" tag: "now"', "```"]
    return "\n".join(L)


def neofetch_block():
    """Avatar as braille art next to profile facts and live GitHub numbers (diff block, so GitHub colours it green)."""
    try:
        u = api(f"https://api.github.com/users/{CFG['github_user']}")
        repos = api(f"https://api.github.com/users/{CFG['github_user']}/repos?per_page=100")
    except Exception as e:
        print(f"neofetch fetch failed ({e})", file=sys.stderr)
        return None
    art = (Path(__file__).parent / "avatar.txt").read_text(encoding="utf-8").splitlines()
    now = datetime.now(timezone.utc)
    created = datetime.fromisoformat(u["created_at"].replace("Z", "+00:00"))
    months = (now.year - created.year) * 12 + now.month - created.month
    stars = sum(r["stargazers_count"] for r in repos)
    site = (u.get("blog") or "").replace("https://", "")
    insta = CFG["links"]["Instagram"].replace("https://www.", "").rstrip("/")
    facts = [("header", f"{CFG['github_user']}@github"),
             ("OS", "macOS"), ("Uptime", f"{months // 12} years, {months % 12} months"),
             ("Name", CFG["name"]), ("Role", CFG["role"].rstrip(".").split(".")[0]), ("How", CFG["how"]),
             ("Now", CFG["now"].replace(" and ", ", ")), ("Open to", CFG["open_to"].replace("Open to ", "")),
             ("header", "Contact"), ("Website", site), ("Instagram", insta), ("Location", (u.get("location") or "").title()),
             ("header", "GitHub Stats"), ("Repos", u["public_repos"]), ("Stars", stars), ("Followers", u["followers"]), ("Following", u["following"])]
    # YAML block: GitHub colours "key:" green and the value blue, so art + label render green, values blue.
    width = 46
    n = max(len(art), len(facts))
    off = (n - len(art)) // 2
    out = ["```yaml"]
    for i in range(n):
        a = art[i - off] if 0 <= i - off < len(art) else "\u2800" * len(art[0])
        k, v = facts[i] if i < len(facts) else ("", "")
        if k == "header":
            label = f"\u2500 {v}"
            out.append(f"{a}  {label}: " + "\u2500" * (width - len(label) - 2))
        elif k:
            v = str(v)
            out.append(f"{a}  {k}: " + "." * (width - len(k) - len(v) - 3) + f" {v}")
        else:
            out.append(f"{a}  _:")
    out.append("```")
    return "\n".join(out)


def stat_block():
    """Net `git diff --stat` per repo over the last N days, from the GitHub compare API."""
    days = CFG.get("stat_days", 30)
    since = (datetime.now(timezone.utc) - __import__("datetime").timedelta(days=days)).strftime("%Y-%m-%dT%H:%M:%SZ")
    try:
        repos = api(f"https://api.github.com/users/{CFG['github_user']}/repos?per_page=100&sort=pushed")
    except Exception as e:
        print(f"stat fetch failed ({e})", file=sys.stderr)
        return None
    skip = {n.lower() for n in CFG.get("table_exclude", [])}
    rows = []
    for r in repos:
        if r["fork"] or r["pushed_at"] < since or r["name"].lower() in skip:
            continue
        try:
            commits = api(f"https://api.github.com/repos/{r['full_name']}/commits?since={since}&author={CFG['github_user']}&per_page=100")
            if not commits:
                continue
            base = commits[-1]["parents"][0]["sha"] if commits[-1]["parents"] else None
            if not base:
                continue
            cmp = api(f"https://api.github.com/repos/{r['full_name']}/compare/{base}...{commits[0]['sha']}")
        except Exception:
            continue
        add = sum(f["additions"] for f in cmp["files"])
        dele = sum(f["deletions"] for f in cmp["files"])
        rows.append((r["name"], add, dele))
        if len(rows) >= CFG.get("stat_repos", 5):
            break
    rows.sort(key=lambda x: -(x[1] + x[2]))
    if not rows:
        return "```console\n$ git diff --stat\n(no public changes in the last %d days)\n```" % days
    width = max(len(n) for n, _, _ in rows)
    peak = max(a + d for _, a, d in rows)
    L = ["```console", f"$ git diff --stat HEAD@{{{days}.days.ago}}"]
    for n, a, d in rows:
        bar = max(1, round(28 * (a + d) / peak))
        plus = round(bar * a / (a + d)) if a + d else 0
        L.append(f" {n:<{width}} | {a + d:>6} {'+' * plus}{'-' * (bar - plus)}")
    ta, td = sum(r[1] for r in rows), sum(r[2] for r in rows)
    L += [f" {len(rows)} repos changed, {ta:,} insertions(+), {td:,} deletions(-)", "```"]
    return "\n".join(L)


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
    text = fill(text, "NEOFETCH", neofetch_block())
    text = fill(text, "STAT", stat_block())
    text = fill(text, "PROJECTS", projects_table())
    text = fill(text, "REPOS", recent_repos_table())
    README.write_text(text, encoding="utf-8")
    print("README.md updated")
