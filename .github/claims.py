"""Serialize by issue in Actions. Never execute or quote a contributor's text."""
import json
import os
import re
from pathlib import Path
from urllib.request import HTTPRedirectHandler, Request, build_opener

REPO = "Jerry1-cell/opentree-community"
PROGRESS = "in progress"
BOT = "github-actions[bot]"


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args):
        return None


def github(path, method="GET", data=None):
    request = Request(
        f"https://api.github.com/repos/{REPO}/issues/{path}",
        method=method, data=json.dumps(data).encode() if data else None,
        headers={"Authorization": "Bearer " + os.environ["GITHUB_TOKEN"],
                 "Content-Type": "application/json", "Accept": "application/vnd.github+json"},
    )
    with build_opener(NoRedirect).open(request, timeout=20) as response:
        return json.load(response)


def timeline(api, number):
    page = 1
    while True:
        batch = api(f"{number}/timeline?per_page=100&page={page}")
        yield from batch
        if len(batch) < 100:
            return
        page += 1


def command(comment):
    if (comment.get("user") or {}).get("type") != "User":
        return
    if comment.get("updated_at") != comment["created_at"]:
        return
    body = comment.get("body") or ""
    if body.rstrip() == "/release":
        return "release"
    first, _, plan = body.partition("\n")
    if first.rstrip() == "/claim" and 0 < len(plan.strip()) <= 1000:
        return "claim"


def confirmation(number, comment_id, owner):
    return (f"Claim confirmed for [this plan](https://github.com/{REPO}/issues/"
            f"{number}#issuecomment-{comment_id}). The claimant can comment "
            f"`/release` to reopen the task.\n\n<!-- claim {comment_id} {owner} -->")


def decision(number, history, trigger, active):
    # Jobs can start out of order. Find the first claim in the current
    # eligibility window and invalidate commands predating a manual change.
    first = owner = request = None
    for item in history:
        kind = item["event"]
        if kind in ("labeled", "unlabeled"):
            name = item["label"]["name"].lower()
            if name in (PROGRESS, "help wanted", "needs review"):
                first = request = None
            if name == PROGRESS:
                owner = None
                # A manual replacement of the label ends bot ownership.
                if kind == "labeled" and (item.get("actor") or {}).get("login") == BOT:
                    owner = "pending"
        elif kind in ("closed", "reopened", "assigned", "unassigned", "transferred"):
            first = request = None
        elif kind == "commented":
            user = item.get("user") or {}
            if owner == "pending" and user.get("login") == BOT and user.get("type") == "Bot":
                match = re.search(r"<!-- claim (\d+) (\d+) -->$", item.get("body") or "")
                if match and item["body"] == confirmation(number, *match.groups()):
                    owner = int(match[2])
            action = command(item)
            if action == "claim" and first is None:
                first = item["id"]
            if (item["id"] == trigger["id"] and item.get("body") == trigger["body"]
                    and user.get("id") == trigger["user"]["id"]):
                if action == "release" and active and owner == user["id"]:
                    request = "release"
                if action == "claim" and not active and first == item["id"]:
                    request = "claim"
    return request


def handle(event, api=github):
    issue, comment = event["issue"], event["comment"]
    if (event["action"] != "created" or event["repository"]["full_name"] != REPO
            or "pull_request" in issue or not command(comment)
            or event["sender"]["id"] != comment["user"]["id"]):
        return
    number = int(issue["number"])
    history = list(timeline(api, number))
    live = api(str(number))
    if "pull_request" in live or live["state"] != "open" or live["assignees"]:
        return
    labels = {label["name"].lower() for label in live["labels"]}
    action = decision(number, history, comment, PROGRESS in labels)
    if action == "claim" and "help wanted" in labels and "needs review" not in labels:
        api(f"{number}/labels", "POST", {"labels": [PROGRESS]})
        body = confirmation(number, comment["id"], comment["user"]["id"])
        api(f"{number}/comments", "POST", {"body": body})
    elif action == "release":
        api(f"{number}/labels/in%20progress", "DELETE")


if __name__ == "__main__" and os.environ["GITHUB_EVENT_NAME"] == "issue_comment":
    handle(json.loads(Path(os.environ["GITHUB_EVENT_PATH"]).read_bytes()))
