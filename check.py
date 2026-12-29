"""Offline checks for a checkout of the OpenTree contribution hub."""
import re
import subprocess
import sys
import threading
import unittest
from datetime import date
from html.parser import HTMLParser
from pathlib import Path
from urllib.error import HTTPError
from urllib.parse import parse_qs, urlsplit
from urllib.request import Request, ProxyHandler, build_opener

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from preview import Hub, SITE, TYPES, ThreadingHTTPServer

REPO = "/Jerry1-cell/opentree-community"
LABELS = {"accessibility", "archives", "code", "design", "documentation", "help wanted",
          "good first issue", "localization", "testing"}


class Markup(HTMLParser):
    def __init__(self, source):
        super().__init__()
        self.tags = []
        self.feed(source)
        self.close()

    def handle_starttag(self, tag, attrs):
        self.tags.append((tag, dict(attrs)))

    def values(self, attr):
        return [attrs[attr] for tag, attrs in self.tags if attr in attrs]


class Community(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.source = (SITE / "contribute.html").read_text(encoding="utf-8")
        cls.page = Markup(cls.source)

    def test_page_sections(self):
        ids = self.page.values("id")
        self.assertEqual(len(ids), len(set(ids)))
        self.assertEqual(sum(tag == "h1" for tag, _ in self.page.tags), 1)
        for link in self.page.values("href"):
            if link.startswith("#"):
                self.assertIn(link[1:], ids)
        for key in self.page.values("aria-labelledby"):
            for item in key.split():
                self.assertIn(item, ids)
        self.assertIn("https://opentree.earth/contribute.html", self.page.values("href"))
        self.assertIn("/privacy", self.page.values("href"))
        self.assertIn("/terms", self.page.values("href"))

    def test_filters_and_static_fallback(self):
        filters = self.page.values("data-filter")
        areas = self.page.values("data-area")
        self.assertEqual(filters[0], "all")
        self.assertEqual(len(filters), len(set(filters)))
        self.assertEqual(set(filters[1:]), set(areas))
        self.assertGreaterEqual(len(areas), 5)
        for tag, attrs in self.page.tags:
            if "data-area" in attrs:
                self.assertNotIn("hidden", attrs)
            if "data-filter" in attrs:
                self.assertEqual(tag, "button")
                self.assertIn("aria-pressed", attrs)

    def test_local_assets(self):
        self.assertEqual({p.name for p in SITE.iterdir()}, set(TYPES))
        for tag, attrs in self.page.tags:
            self.assertFalse(any(k.startswith("on") for k in attrs), tag)
            if tag == "script":
                self.assertEqual(attrs.get("src"), "./contributor-hub.js")
            if tag == "link" and attrs.get("rel") == "stylesheet":
                self.assertEqual(attrs["href"], "./contributor-hub.css")
        links = self.page.values("href") + self.page.values("src")
        for name in TYPES:
            if name != "contribute.html":
                self.assertIn("./" + name, links)
        for link in links:
            self.assertTrue(link.startswith(("#", "./", "/")) or
                            urlsplit(link).scheme == "https", link)
            self.assertFalse(link.startswith("//"))
            if link.startswith("./"):
                self.assertIn(link[2:], TYPES)

    def test_github_queues(self):
        labels = set()
        forms = set()
        for link in self.page.values("href"):
            u = urlsplit(link)
            if u.netloc != "github.com":
                continue
            self.assertTrue(u.path == REPO or u.path.startswith(REPO + "/"))
            params = parse_qs(u.query)
            if u.path == REPO + "/issues" and "q" in params:
                query, = params["q"]
                for part in ("is:open", "is:issue", "no:assignee", '-label:"in progress"',
                             'label:"help wanted"', '-label:"needs review"'):
                    self.assertIn(part, query)
                labels.update(re.findall(r'(?<!-)label:"([^"]+)"', query))
            elif u.path == REPO + "/issues/new":
                template, = params["template"]
                self.assertRegex(template, r"^[a-z-]+\.yml$")
                self.assertTrue((ROOT / ".github/ISSUE_TEMPLATE" / template).is_file())
                forms.add(template)
            elif u.path.startswith(REPO + "/blob/main/"):
                self.assertTrue((ROOT / u.path.split("/blob/main/")[1]).is_file())
        self.assertEqual(forms, {"archive.yml", "bug.yml", "idea.yml", "task.yml"})
        self.assertEqual(labels, LABELS)

    def test_task_proposals(self):
        issues = "https://github.com" + REPO + "/issues"
        form = issues + "/new?template=task.yml"
        # New proposals must be discoverable before first-issue triage.
        self.assertIn(issues, self.page.values("href"))
        self.assertIn(form, self.page.values("href"))
        for name in ("README.md", "CONTRIBUTING.md"):
            self.assertIn(f"]({form})", (ROOT / name).read_text(encoding="utf-8"))
        template = (ROOT / ".github/ISSUE_TEMPLATE/task.yml").read_text(encoding="utf-8")
        self.assertIn('labels: ["needs review"]', template.splitlines())
        self.assertIn("https://github.com" + REPO + "/blob/main/SECURITY.md", template)
        for field in ("scope", "outcome", "privacy"):
            section = template.split(f"    id: {field}\n", 1)
            self.assertEqual(len(section), 2, field)
            self.assertIn("required: true", section[1].split("\n  - type:", 1)[0], field)

    def test_supervised_brief(self):
        brief = (SITE / "develop.txt").read_text(encoding="utf-8")
        self.assertIn("https://opentree.earth/develop.txt", self.source)
        for phrase in ("https://github.com" + REPO, "python check.py", "permission",
                       "approval", "private", "Never merge"):
            self.assertIn(phrase, brief)

    def test_guides(self):
        for guide in (ROOT / "guides").glob("*.md"):
            if guide.name == "README.md":
                continue
            with self.subTest(file=guide.name):
                text = guide.read_text(encoding="utf-8")
                self.assertRegex(guide.name, r"^[a-z0-9-]+\.md$")
                self.assertTrue(text.startswith("# "))
                self.assertIn("https://", text)
                dates = re.findall(r"\b\d{4}-\d{2}-\d{2}\b", text)
                self.assertTrue(dates, "Include a date checked in YYYY-MM-DD format")
                for stamp in dates:
                    date.fromisoformat(stamp)

    def test_public_files(self):
        files = subprocess.check_output(
            ["git", "ls-files", "-z", "--cached", "--others", "--exclude-standard"],
            cwd=ROOT).decode().split("\0")
        for name in filter(None, files):
            path = ROOT / name
            with self.subTest(file=name):
                self.assertFalse(path.is_symlink())
                self.assertTrue(path.is_file())
                self.assertTrue(name in {".gitattributes", ".gitignore", "LICENSE",
                                        ".github/CODEOWNERS", "site/develop.txt"}
                                or path.suffix.lower() in {
                                    ".py", ".md", ".css", ".html", ".js", ".yml"})
                self.assertLessEqual(path.stat().st_size, 256 * 1024)
                content = path.read_text(encoding="utf-8")
                self.assertNotIn("\x00", content)
                self.assertNotRegex(content, r"-----BEGIN (?:[A-Z]+ )?PRIVATE KEY-----")
                self.assertNotRegex(content, r"\b(?:gh[pousr]_|github_pat_)[A-Za-z0-9_]{30,}")
                self.assertNotRegex(content, r"(?im)^0 @[^ ]+@ (?:INDI|FAM)\b")
                self.assertNotRegex(content, r"(?i)https?://[^\s/]+:[^\s/]+@")

    def test_javascript(self):
        subprocess.run(["node", "--check", str(SITE / "contributor-hub.js")], check=True)

    def test_chronology(self):
        subprocess.run(["node", "--test", "tree/chronology.test.js"], cwd=ROOT, check=True)

    def test_claims(self):
        subprocess.run([sys.executable, "-I", "-B", ".github/test_claims.py"],
                       cwd=ROOT, check=True)

    def test_self_service(self):
        for path in ("README.md", "CONTRIBUTING.md", "docs/review.md",
                     "site/contribute.html", "site/develop.txt"):
            source = (ROOT / path).read_text(encoding="utf-8")
            for text in ("/claim", "/release", "help wanted", "needs review", "in progress"):
                self.assertIn(text, source.lower(), path)
            self.assertNotIn("wait for a maintainer", source.lower(), path)
        for page in ("tree/README.md", "docs/join.md"):
            self.assertIn("https://github.com" + REPO + "/blob/main/" + page,
                          self.page.values("href"))
            self.assertIn(f"]({page})", (ROOT / "README.md").read_text(encoding="utf-8"))

    def test_preview(self):
        opener = build_opener(ProxyHandler({}))
        with ThreadingHTTPServer(("127.0.0.1", 0), Hub) as server:
            origin = "http://127.0.0.1:" + str(server.server_port)
            worker = threading.Thread(target=server.serve_forever, daemon=True)
            worker.start()
            try:
                for name, mime in TYPES.items():
                    with opener.open(origin + "/" + name, timeout=3) as res:
                        body = res.read()
                        self.assertEqual(res.headers.get_content_type(), mime)
                        self.assertIsNone(res.headers.get("Set-Cookie"))
                        if name == "contribute.html":
                            self.assertIn(b'href="https://opentree.earth/#shared"', body)
                            self.assertNotIn(b' href="/', body)
                        else:
                            self.assertEqual(body, (SITE / name).read_bytes())
                    with opener.open(Request(origin + "/" + name, method="HEAD"), timeout=3) as res:
                        self.assertEqual(int(res.headers["Content-Length"]), len(body))
                        self.assertEqual(res.read(), b"")
                for path in ("/.git/config", "/README.md", "/site/../preview.py", "/unknown"):
                    with self.assertRaises(HTTPError) as error:
                        opener.open(origin + path, timeout=3)
                    self.assertEqual(error.exception.code, 404)
                    error.exception.close()
            finally:
                server.shutdown()
                worker.join()


if __name__ == "__main__":
    unittest.main(verbosity=2)
