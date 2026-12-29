"""Offline tests. All users, issues and histories are synthetic."""
from pathlib import Path
import runpy
import unittest

claims = runpy.run_path(str(Path(__file__).with_name("claims.py")))


def comment(cid, uid=42, body="/claim\r\nCheck links"):
    return dict(event="commented", id=cid, body=body, created_at="now", updated_at="now",
                user=dict(id=uid, type="User"))


def label(actor, kind="labeled"):
    return dict(event=kind, actor=dict(login=actor), label=dict(name="in progress"))


class Claims(unittest.TestCase):
    def setUp(self):
        self.issue = dict(number=7, state="open", assignees=[], labels=[dict(name="help wanted")])
        self.first = comment(11)
        self.history = [self.first]

    def process(self, trigger, **changes):
        event = dict(action="created", repository=dict(full_name=claims["REPO"]),
                     issue=self.issue, comment=trigger, sender=trigger["user"])
        event.update(changes)
        writes = []

        def api(path, method="GET", data=None):
            if method != "GET":
                writes.append((method, path, data))
            elif path == "7":
                return self.issue
            else:
                self.assertTrue(path.startswith("7/timeline?per_page=100&page="))
                start = 100 * (int(path.split("=")[-1]) - 1)
                return self.history[start:start + 100]

        claims["handle"](event, api)
        return writes

    def activate(self):
        self.issue["labels"].append(dict(name="in progress"))
        marker = comment(12, 1, claims["confirmation"](7, 11, 42))
        marker["user"].update(type="Bot", login=claims["BOT"])
        self.history.extend([label(claims["BOT"]), marker])

    def test_command(self):
        for body in ["/claim", "/claim plan", "/claim\n ", "/claim\n" + "x"*1001,
                     "text\n/claim\nplan", "/release please", "/Claim\nplan"]:
            self.assertIsNone(claims["command"](comment(1, body=body)))

    def test_untrusted_events(self):
        for changes in [dict(action="edited"), dict(repository=dict(full_name="fork")),
                        dict(sender=dict(id=99)), dict(issue={"pull_request": {}})]:
            self.assertFalse(self.process(self.first, **changes))
        self.first["user"]["type"] = "Bot"
        self.assertFalse(self.process(self.first))

    def test_live_eligibility(self):
        for changes in [dict(state="closed"), dict(assignees=[{}]), dict(labels=[]),
                        dict(labels=[dict(name="help wanted"), dict(name="needs review")]),
                        dict(pull_request={})]:
            with self.subTest(changes=changes):
                self.issue = dict(number=7, state="open", assignees=[], labels=[dict(name="help wanted")])
                self.issue.update(changes)
                self.assertFalse(self.process(self.first))

    def test_out_of_order_and_pagination(self):
        self.first["body"] = "/claim\n$(echo untrusted)"
        other = comment(13, 43)
        self.history.extend([dict(event="mentioned")]*100 + [other])
        self.assertFalse(self.process(other))
        writes = self.process(self.first)
        self.assertEqual(writes[0], ("POST", "7/labels", {"labels": ["in progress"]}))
        self.assertIn("#issuecomment-11", writes[1][2]["body"])
        self.assertNotIn("untrusted", str(writes))
        self.activate()
        self.assertFalse(self.process(self.first))

    def test_stale_or_edited(self):
        for self.history in [[], [dict(self.first, updated_at="later")],
                             [self.first, dict(event="reopened")]]:
            self.assertFalse(self.process(self.first))

    def test_release_and_reclaim(self):
        self.activate()
        wrong, right = comment(13, 43, "/release"), comment(14, 42, "/release")
        self.history.extend([wrong, right])
        self.assertFalse(self.process(wrong))
        self.assertEqual(self.process(right), [("DELETE", "7/labels/in%20progress", None)])
        self.history.append(label(claims["BOT"], "unlabeled"))
        self.issue["labels"].pop()
        self.assertFalse(self.process(right))
        self.assertFalse(self.process(self.first))
        new = comment(15, 43)
        self.history.append(new)
        self.assertTrue(self.process(new))

    def test_manual_label_and_forged_marker(self):
        self.activate()
        release = comment(14, 42, "/release")
        self.history[-1]["user"]["type"] = "User"
        self.history.append(release)
        self.assertFalse(self.process(release))
        self.history[-2]["user"]["type"] = "Bot"
        self.history.extend([label("maintainer", "unlabeled"), label("maintainer")])
        self.assertFalse(self.process(release))
        new = comment(15, 42, "/release")
        self.history.append(new)
        self.assertFalse(self.process(new))


if __name__ == "__main__":
    unittest.main()
