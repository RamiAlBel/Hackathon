"""Turn registration and answer issues into data/teams.json and data/answers.json.

Runs in GitHub Actions on every new issue. Processes each open issue that carries a
kiwi marker and is not stored yet, commits the data files, then replies on the issue,
closes it and locks it. Answers are stored as the encrypted token only; the organiser's
private key, which never enters this repository, is needed to read them.
"""
import json, os, re, subprocess, sys, time, urllib.request

REPO = os.environ.get("REPO", "RamiAlBel/Hackathon")
TOKEN = os.environ.get("GH_TOKEN", "")
SITE = os.environ.get("SITE", "https://ramialbel.github.io/Hackathon/")
NAME_RE = re.compile(r"[^\W_][\w .'&+\-]{1,38}[\w.!)]")
TOKEN_RE = re.compile(r"KIWI1\.[A-Za-z0-9+/=]{100,700}\.[A-Za-z0-9+/=]{16}\.[A-Za-z0-9+/=]{20,2000}")


def clean(name): return re.sub(r"\s+", " ", name).strip()
def key(name): return clean(name).lower()


def field(body, label):
    m = re.search(r"\*\*" + re.escape(label) + r":\*\*[ \t]*(.*)", body or "")
    return clean(m.group(1)) if m else ""


def process(issues, teams, answers, state):
    """Pure logic. Returns (teams, answers, replies); replies are (issue number, text, reason)."""
    seen = {t["issue"] for t in teams} | {a["issue"] for a in answers}
    names = {key(t["name"]): t["name"] for t in teams}
    replies = []
    for it in sorted(issues, key=lambda i: (i["created_at"], i["number"])):
        n, body = it["number"], it.get("body") or ""
        if it.get("pull_request") or it["state"] != "open" or n in seen:
            continue
        user = it["user"]["login"]
        if "<!-- kiwi:register -->" in body:
            name = field(body, "Team name")
            if not NAME_RE.fullmatch(name):
                replies.append((n, f"Could not register `{name or '(empty)'}`: use 3 to 40 letters, digits, spaces or . _ ' & + -. Register again at {SITE}", "not_planned"))
            elif key(name) in names:
                replies.append((n, f"The team name **{names[key(name)]}** is already taken. Pick another at {SITE}", "not_planned"))
            else:
                members = field(body, "Members")[:200]
                teams.append({"name": name, "members": "" if members == "-" else members, "user": user, "created": it["created_at"], "issue": n})
                names[key(name)] = name
                replies.append((n, f"Team **{name}** is registered. Hand in your count at {SITE}", "completed"))
        elif "<!-- kiwi:answer -->" in body:
            team = field(body, "Team")
            tok = TOKEN_RE.search(body)
            if state.get("open") is False:
                replies.append((n, "Submissions are closed, so this answer was not stored.", "not_planned"))
            elif key(team) not in names:
                replies.append((n, f"There is no registered team called `{team}`. Register first at {SITE}", "not_planned"))
            elif not tok:
                replies.append((n, f"This answer has no encrypted count in it. Please hand in again from {SITE}", "not_planned"))
            else:
                answers.append({"team": names[key(team)], "token": tok.group(0), "user": user, "created": it["created_at"], "issue": n})
                replies.append((n, f"Answer stored for team **{names[key(team)]}**. It is encrypted: only the organiser can read it. "
                                   "You can hand in again; your last answer counts. Editing this issue changes nothing.", "completed"))
        seen.add(n)
    return teams, answers, replies


def api(method, path, data=None):
    req = urllib.request.Request(f"https://api.github.com{path}", method=method,
                                 data=None if data is None else json.dumps(data).encode(),
                                 headers={"Authorization": f"Bearer {TOKEN}", "Accept": "application/vnd.github+json",
                                          "X-GitHub-Api-Version": "2022-11-28", "User-Agent": "kiwi-intake"})
    with urllib.request.urlopen(req) as r:
        txt = r.read()
        return json.loads(txt) if txt else None


def load(path, fallback):
    try:
        with open(path, encoding="utf-8") as f: return json.load(f)
    except FileNotFoundError:
        return fallback


def git(*args): subprocess.run(["git", *args], check=True)


def main():
    issues, page = [], 1
    while True:
        batch = api("GET", f"/repos/{REPO}/issues?state=open&per_page=100&page={page}&sort=created&direction=asc")
        issues += batch
        if len(batch) < 100: break
        page += 1
    for attempt in range(5):
        teams = load("data/teams.json", {"teams": []})["teams"]
        answers = load("data/answers.json", {"answers": []})["answers"]
        state = load("data/state.json", {"open": True})
        n_t, n_a = len(teams), len(answers)
        teams, answers, replies = process(issues, teams, answers, state)
        if len(teams) != n_t or len(answers) != n_a:
            with open("data/teams.json", "w", encoding="utf-8") as f: json.dump({"teams": teams}, f, indent=1, ensure_ascii=False)
            with open("data/answers.json", "w", encoding="utf-8") as f: json.dump({"answers": answers}, f, indent=1, ensure_ascii=False)
            git("add", "data/teams.json", "data/answers.json")
            git("commit", "-q", "-m", f"intake: {len(teams) - n_t} team(s), {len(answers) - n_a} answer(s)")
            if subprocess.run(["git", "push", "-q"]).returncode != 0:
                git("reset", "-q", "--hard", "HEAD~1"); git("pull", "-q", "--rebase"); time.sleep(2 + attempt)
                continue
        break
    else:
        sys.exit("could not push the data files")
    for n, text, reason in replies:
        api("POST", f"/repos/{REPO}/issues/{n}/comments", {"body": text})
        api("PATCH", f"/repos/{REPO}/issues/{n}", {"state": "closed", "state_reason": reason})
        try: api("PUT", f"/repos/{REPO}/issues/{n}/lock", {"lock_reason": "resolved"})
        except Exception as e: print("lock failed", n, e)
    print(f"{len(replies)} issue(s) handled; {len(teams)} teams, {len(answers)} answers")


if __name__ == "__main__":
    main()
