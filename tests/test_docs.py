"""The documents' mechanical consistency (LEARNING-DESIGN §10 "Documents: replace, don't append").

What a reader can't check by eye across 1000 lines: "Now" lives in one place (the status brief, #364) and stays within its
limit, as §5 does, the brief keeps no built or closed list (those are in `docs/history/status.md`), a reference such as "§5.14" or §9 "Repetition" names something that exists, the files `CLAUDE.md`'s
reading table names are there, and the feedback ledger (`docs/feedback/ledger.toml`, §8) names only lessons and families it
holds."""

import importlib.util
import re
import sys
import tomllib
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOCS = ROOT / "docs"
LD = DOCS / "LEARNING-DESIGN.md"
STATUS = DOCS / "CURRENT-STATUS.md"
EVIDENCE = DOCS / "history" / "evidence.md"
LEDGER = DOCS / "feedback" / "ledger.toml"


def now_block(text: str) -> str:
    """The status brief's "## Now (updated …)" section, up to the next "## " heading."""
    m = re.search(r"^## Now \(updated .*?(?=^## )", text, re.M | re.S)
    if m is None:
        raise AssertionError('no "## Now (updated …)" section followed by another "## " section')
    return m.group(0)


def sections(text: str) -> dict[str, str]:
    """Top-level sections of LEARNING-DESIGN by number: "9" → the text of "## 9. …" up to the next "## "."""
    parts = re.split(r"^## (\d+)\. ", text, flags=re.M)
    return {parts[i]: parts[i + 1] for i in range(1, len(parts) - 1, 2)}


def referring_files() -> list[Path]:
    return [*DOCS.glob("*.md"), ROOT / "README.md", ROOT / "CLAUDE.md"]


class DocsTests(unittest.TestCase):
    def setUp(self):
        self.ld = LD.read_text(encoding="utf-8")

    def test_now_holds_four_items_at_most(self):
        items = re.findall(r"^\d+\. ", now_block(STATUS.read_text(encoding="utf-8")), re.M)
        self.assertLessEqual(len(items), 4, '§1: "Now" holds three or four items at most')

    def test_the_status_brief_holds_no_dated_record(self):
        """LD §10 (owner, 2026-11-25): the brief holds the current state; what was built or closed moves to docs/history/status.md, and the
        brief points there."""
        text = STATUS.read_text(encoding="utf-8")
        for heading in re.findall(r"(?m)^#+ .*$|^\*\*[^*\n]+\*\*$", text):
            self.assertNotRegex(heading, r"(?i)\bbuilt since\b|\bclosed on\b", "move it to docs/history/status.md")
        self.assertNotRegex(text, r"(?m)^\*\*Closed on ", "move it to docs/history/status.md")
        self.assertIn("docs/history/status.md", text)
        self.assertTrue((DOCS / "history" / "status.md").exists())

    def test_the_roadmap_points_to_the_status_brief_for_now(self):
        """#364: "Now" has one home. §8 names it and holds no list of its own, so there is no copy to drift."""
        self.assertIn("CURRENT-STATUS.md", sections(self.ld)["8"])
        for path in referring_files():
            if path != STATUS:
                self.assertIsNone(re.search(r"(?m)^(\*\*|## )Now \(updated", path.read_text(encoding="utf-8")), f'{path.name} holds a copy of "Now"')

    def test_the_files_the_reading_table_names_exist(self):
        """#364: `CLAUDE.md`'s "Read for the task" names the sources for each kind of task; a renamed file would leave it pointing nowhere."""
        text = (ROOT / "CLAUDE.md").read_text(encoding="utf-8")
        self.assertIn("## Read for the task", text)
        paths = re.findall(r"`((?:docs|audiolesson|tools|tests|curricula)/[^`]+)`", text)
        self.assertTrue(paths)
        for rel in paths:
            self.assertTrue((ROOT / rel).exists(), f"CLAUDE.md names {rel}, which does not exist")

    def test_section_5_keeps_the_last_three_lessons(self):
        lessons = re.findall(r"^### 5\.\d+ Lesson", sections(self.ld)["5"], re.M)
        self.assertLessEqual(len(lessons), 3, "move the oldest subsection to docs/history/evidence.md")

    def test_every_numbered_evidence_reference_resolves(self):
        headings = set(re.findall(r"^### (5\.\d+) ", self.ld + EVIDENCE.read_text(encoding="utf-8"), re.M))
        for path in referring_files():
            for ref in set(re.findall(r"§(5\.\d+)", path.read_text(encoding="utf-8"))):
                self.assertIn(ref, headings, f"{path.name}: §{ref} names no subsection")

    def test_every_named_section_reference_resolves(self):
        """§9 "Repetition" must name a label §9 holds: a bold label (``**Repetition``) or a heading that starts with the name.
        Matching anywhere in the text would let a reference inside its own section match itself."""
        secs = sections(self.ld)
        for path in referring_files():
            for num, name in set(re.findall(r'§(\d+) [«"]([^"»]+)["»]', path.read_text(encoding="utf-8"))):
                if num not in secs:
                    continue
                name = " ".join(name.lower().split())
                bold = re.findall(r"\*\*(.+?)\*\*", secs[num], re.S)
                headings = re.findall(r"^#{2,4} (?:\d+(?:\.\d+)*\.? )?(.+)$", secs[num], re.M)
                labels = [" ".join(lab.lower().split()) for lab in bold + headings]
                self.assertTrue(any(lab.startswith(name) for lab in labels), f'{path.name}: §{num} "{name}" names no label in §{num}')


def ledger_tool():
    if "ledger_tool" not in sys.modules:  # a dataclass needs its module registered
        spec = importlib.util.spec_from_file_location("ledger_tool", ROOT / "tools" / "ledger.py")
        sys.modules["ledger_tool"] = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(sys.modules["ledger_tool"])
    return sys.modules["ledger_tool"]


class CountTests(unittest.TestCase):
    def test_a_count_of_lessons_matches_the_lessons_it_lists(self):
        """Review of #778: «in 11 of lessons 88–117 (88–94, 100, 101, 113)» listed 10. A brief that counts lessons and lists them says the
        same number twice."""
        number = r"\d+(?:–\d+)?"
        pattern = re.compile(rf"in (\d+) of lessons \d+–\d+(?:[,:] | \()({number}(?:, {number})*(?:,? and {number})?)")
        found = 0
        for name in ("CURRENT-STATUS.md", "LEARNING-DESIGN.md"):
            for m in pattern.finditer((DOCS / name).read_text(encoding="utf-8")):
                lessons: list[int] = []
                for part in re.split(r",? and |, ", m.group(2)):
                    a, _, b = part.partition("–")
                    lessons += range(int(a), int(b or a) + 1)
                self.assertEqual(lessons, sorted(set(lessons)), ("each lesson once, in order", name, m.group(0)))
                self.assertEqual(int(m.group(1)), len(lessons), (name, m.group(0)))
                found += 1
        self.assertGreater(found, 0, "the pattern still reads the briefs")


class LedgerTests(unittest.TestCase):
    """`docs/feedback/ledger.toml`, from which `tools/ledger.py` computes §8's "done": a remark or a change that names no
    family, or a lesson missing from the run, would count a change clean that is not."""

    def setUp(self):
        with LEDGER.open("rb") as f:
            self.ledger = tomllib.load(f)

    def test_the_ledger_parses(self):
        self.assertTrue(self.ledger["families"])
        self.assertTrue(self.ledger["lesson"])
        self.assertTrue(self.ledger["change"])

    def test_lesson_numbers_are_contiguous(self):
        ns = [lesson["n"] for lesson in self.ledger["lesson"]]
        self.assertEqual(ns, list(range(ns[0], ns[0] + len(ns))), 'a lesson with no record is listed with form = "unknown"')

    def test_every_family_a_remark_names_exists(self):
        for lesson in self.ledger["lesson"]:
            for remark in lesson.get("remarks", []):
                self.assertIn(remark["family"], self.ledger["families"], f"lesson {lesson['n']}: {remark['text']}")

    def test_every_change_names_a_family_that_exists(self):
        for change in self.ledger["change"]:
            self.assertIn(change["family"], self.ledger["families"], change["title"])

    def test_the_long_run_moves_every_round(self):
        """LD §9 "Governance" (owner, 2026-11-09: «so as long as a user keeps sending feedback, the longer goal is ignored»): lessons 35–51 spent every
        PR on remarks, and #429, #428, #451 and #339 never moved. From lesson 53 every development round (a lesson first built with behaviour PRs)
        names its long-run PR among them, or the owner's waiver with a reason, and no more than a week of lessons passes without one; the round's
        docs do not pass otherwise."""
        tool = ledger_tool()
        ls = tool.lessons(self.ledger)
        self.assertEqual(tool.long_run_gaps(ls), [], "name the lesson's long-run PR (long_run) or the owner's waiver (long_run_waived)")
        for lesson in ls:
            if lesson.get("long_run"):
                self.assertTrue(set(lesson["long_run"]) <= set(lesson.get("built", [])), f"lesson {lesson['n']}: a long-run PR is one it is built with")
            if "long_run_waived" in lesson:
                self.assertTrue(lesson["long_run_waived"].strip(), f"lesson {lesson['n']}: a waiver says why")
        start = tool.LONG_RUN_FROM
        daily = [{"n": start, "form": True, "built": ["#1"]}, {"n": start + 1, "form": True, "long_run_waived": "owner: travel week"},
                 {"n": start + 2, "form": True, "built": ["#2"], "long_run": ["#2"]}]
        self.assertEqual(tool.long_run_gaps(daily), [start], "a round built with PRs and no long-run PR or waiver")
        # review of #505: a weekly round is allowed; the lessons between rounds, built with no PR, need nothing
        weekly = [{"n": start, "form": True, "built": ["#3", "#4"], "long_run": ["#4"]}] + [{"n": start + k, "form": True} for k in range(1, 7)]
        weekly.append({"n": start + 7, "form": True, "built": ["#5"], "long_run": ["#5"]})
        self.assertEqual(tool.long_run_gaps(weekly), [])
        quiet = [{"n": start + k, "form": True} for k in range(tool.LONG_RUN_SPAN + 1)]
        self.assertEqual(tool.long_run_gaps(quiet), [start + tool.LONG_RUN_SPAN], "no more than a week without the long run moving")

    def test_the_status_names_the_long_runs_step(self):
        """«Now» keeps a fixed position for the long run, above the remarks, naming its order and the step this round builds."""
        status = (DOCS / "CURRENT-STATUS.md").read_text(encoding="utf-8")
        m = re.search(r"^## The long run.*?\n(.*?)(?=^## )", status, re.M | re.S)
        self.assertIsNotNone(m, "docs/CURRENT-STATUS.md has a «The long run» section")
        self.assertRegex(m.group(1), r"#\d+", "it names the long-run issues in order")
        self.assertIn("**This round:**", m.group(1), "and the step this round builds")

    def test_the_fields_take_their_values(self):
        ref = re.compile(r"^(site_update_notifier)?#\d+$")
        ns = {lesson["n"] for lesson in self.ledger["lesson"]}
        for lesson in self.ledger["lesson"]:
            self.assertIn(lesson["form"], (True, False, "unknown"))
            self.assertEqual("load" in lesson, lesson["form"] is True, f"lesson {lesson['n']}: a load comes with a form")
            if lesson["form"] is True:
                self.assertIn(lesson["load"], ("light", "right", "heavy"))
            self.assertTrue(all(ref.match(b) for b in lesson.get("built", [])), f"lesson {lesson['n']}: {lesson.get('built')}")
            for remark in lesson.get("remarks", []):
                self.assertIn(remark["who"], ("main", "other"))
                self.assertIn(remark["class"], ("twenty", "precision", "mechanism"))
                self.assertTrue(remark["text"])
                self.assertTrue(all(ref.match(a) for a in remark["answered_by"]), remark["answered_by"])
        for name, family in self.ledger["families"].items():
            self.assertTrue(family["cause"], name)
            if "structural_pr" in family:
                self.assertRegex(family["structural_pr"], ref)
        for change in self.ledger["change"]:
            self.assertTrue(change.get("issue") or change.get("pr"), change["title"])
            self.assertTrue(all(ref.match(r) for r in change.get("issue", []) + change.get("pr", [])), change["title"])
            if "first_heard" in change:
                self.assertIn(change["first_heard"], ns, change["title"])


class LedgerToolTests(unittest.TestCase):
    """`tools/ledger.py`'s rule on a ledger of five lessons: three clean feedbacks make a change done, a remark of its
    family in its first lesson or later makes it recurred, a lesson with no record never counts as clean, a family is
    not new once a change of it has been heard, and the settled run (§9 "Governance") ends only at a lesson with no form,
    a «heavy» load or a twenty-point remark of a recurring family."""

    LEDGER = {
        "families": {"a": {"cause": "x"}, "b": {"cause": "y"}, "c": {"cause": "z"}},
        "lesson": [
            {"n": 1, "form": True, "load": "right"},
            {"n": 2, "form": "unknown"},
            {"n": 3, "form": True, "load": "right", "remarks": [{"family": "a", "class": "precision", "answered_by": []}]},
            {"n": 4, "form": True, "load": "right", "remarks": [{"family": "b", "class": "precision", "answered_by": ["#9"]}]},
            {"n": 5, "form": True, "load": "right"},
        ],
    }

    def status(self, family, first=None):
        change = {"family": family, **({"first_heard": first} if first else {})}
        return ledger_tool().change_status(change, self.LEDGER["lesson"])

    def test_three_clean_feedbacks_make_a_change_done(self):
        st = self.status("b", 3)
        self.assertEqual((st.status, st.clean, st.recurred), ("recurred", [3], [(4, ["#9"])]))
        st = self.status("a", 4)
        self.assertEqual((st.status, st.clean), ("waiting", [4, 5]))
        st = self.status("b", 5)
        self.assertEqual((st.status, st.clean), ("waiting", [5]))
        st = self.status("a", 1)
        self.assertEqual((st.status, st.clean, st.unknown), ("recurred", [1], [2]))
        ledger = {**self.LEDGER, "lesson": [*self.LEDGER["lesson"], {"n": 6, "form": True, "load": "right"}]}
        st = ledger_tool().change_status({"family": "a", "first_heard": 4}, ledger["lesson"])
        self.assertEqual((st.status, st.clean), ("done", [4, 5, 6]))
        self.assertEqual(self.status("a").status, "not heard")

    def test_a_lesson_with_no_record_is_never_clean(self):
        st = ledger_tool().change_status({"family": "b", "first_heard": 2}, self.LEDGER["lesson"])
        self.assertEqual((st.clean, st.unknown), ([3], [2]))

    def settled_run(self, *more, changes=()):
        """The settled run of the five lessons and ``more`` after them."""
        tool = ledger_tool()
        return tool.settled_run(tool.read_lessons([*self.LEDGER["lesson"], *more], changes))

    def test_a_new_family_does_not_break_the_settled_run(self):
        """Lessons 3 and 4 each bring a new precision family; lesson 2, with no record, ends the run."""
        self.assertEqual(self.settled_run(), 3)
        played = [{"family": "b", "first_heard": 4}]
        self.assertEqual(ledger_tool().read_lessons(self.LEDGER["lesson"], played)[3].new, [], "a change of b was heard by lesson 4")
        mechanism = {"n": 6, "form": True, "load": "right", "remarks": [{"family": "c", "class": "mechanism"}]}
        self.assertEqual(self.settled_run(mechanism), 4, "a request of a new family")

    def test_a_twenty_point_remark_breaks_the_run_only_from_a_recurring_family(self):
        recurring = {"n": 6, "form": True, "load": "right", "remarks": [{"family": "a", "class": "twenty"}]}
        self.assertEqual(self.settled_run(recurring), 0, "family a was remarked in lesson 3")
        self.assertEqual(ledger_tool().read_lessons([*self.LEDGER["lesson"], recurring])[-1].why_not_settled(), ["twenty-point of a"])
        new = {"n": 6, "form": True, "load": "right", "remarks": [{"family": "c", "class": "twenty"}]}
        self.assertEqual(self.settled_run(new), 4, "family c is remarked for the first time")
        self.assertEqual(self.settled_run(new, changes=[{"family": "c", "first_heard": 5}]), 0, "a change of c was heard: its fix did not hold")
        precision = {"n": 6, "form": True, "load": "right", "remarks": [{"family": "a", "class": "precision"}]}
        self.assertEqual(self.settled_run(precision), 4, "a recurring family's precision remark")

    def test_light_does_not_break_the_run_and_heavy_does(self):
        self.assertEqual(self.settled_run({"n": 6, "form": True, "load": "light"}), 4)
        self.assertEqual(self.settled_run({"n": 6, "form": True, "load": "heavy"}), 0)

    def test_a_lesson_with_no_form_breaks_the_run(self):
        self.assertEqual(self.settled_run({"n": 6, "form": False}), 0)
        self.assertEqual(self.settled_run({"n": 6, "form": "unknown"}), 0)
        self.assertEqual(self.settled_run({"n": 6, "form": False}, {"n": 7, "form": True, "load": "right"}), 1)

    def test_more_than_two_behaviour_prs_in_a_lesson_is_flagged(self):
        """An advisory: a lesson first built with three behaviour PRs is named, one with two is not, and one the ledger
        holds no `built` for is never named."""
        tool = ledger_tool()
        ls = [{"n": 6, "form": True, "load": "right", "built": ["#1", "#2"]},
              {"n": 7, "form": True, "load": "right", "built": ["#3", "#4", "#5"]},
              {"n": 8, "form": True, "load": "right", "built": []}]
        reads = tool.read_lessons([*self.LEDGER["lesson"], *ls])
        self.assertEqual(tool.too_many_built(reads), [7])
        self.assertEqual(self.settled_run(*ls), 6, "the advisory does not touch the settled run")
        text = tool.report({**self.LEDGER, "lesson": [*self.LEDGER["lesson"], *ls], "change": []})
        self.assertIn("  7     3   #3, #4, #5  [more than 2]", text)
        self.assertIn("  8     0   -", text)

    def test_the_table_has_the_section_8_columns_and_a_row_per_change(self):
        tool = ledger_tool()
        ledger = tool.load()
        rows = tool.table(ledger).splitlines()
        self.assertEqual(rows[0], "| built (issue: PR) | first heard | feedbacks without its remark |")
        self.assertEqual(len(rows), 2 + len(ledger["change"]))


if __name__ == "__main__":
    unittest.main()
