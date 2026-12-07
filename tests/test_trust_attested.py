"""#700: patterns Icelanders used in conversation (``trust/attested.toml``) clear the trust check's flags and do nothing else. A pattern is a
fragment, «…» where its words vary; no sentence, name, digit or date is accepted, so the record keeps the phrase and nothing of the chat."""
import tempfile
import unittest
from pathlib import Path

from audiolesson.content import CurriculumError
from audiolesson.trust import Trust, attested_parts, load_attested

ROOT = Path(__file__).resolve().parent.parent


def record(text: str) -> Path:
    d = Path(tempfile.mkdtemp())
    (d / "trust").mkdir()
    (d / "trust" / "attested.toml").write_text(text, "utf-8")
    return d


class AttestedTests(unittest.TestCase):
    def test_a_pattern_s_pairs_count_as_found(self):
        pairs, words = attested_parts([{"pattern": "komdu með …"}, {"pattern": "fara illa í mig"}, {"pattern": "frábært"}])
        self.assertEqual(pairs, {"komdu með", "fara illa", "illa í", "í mig"}, "no pair crosses «…»")
        self.assertEqual(words, {"frábært"})
        absent = Trust(pairs={"komdu með": 0, "með vettlinga": 3}, words={})
        self.assertEqual(absent.verdict("Komdu með vettlinga.").status, "unusual")
        heard = Trust(pairs={"komdu með": 0, "með vettlinga": 3}, words={}, attested_pairs=pairs, attested_words=words)
        self.assertEqual(heard.verdict("Komdu með vettlinga.").status, "trusted", "the flag is cleared")
        self.assertEqual(Trust(pairs={}, words={}, attested_pairs=pairs).verdict("Komdu með vettlinga.").status, "unknown",
                         "a pair the pattern does not hold is still judged by the texts")

    def test_only_fragments_are_recorded(self):
        ok = '[[attested]]\npattern = "komdu með …"\nby = "native"\nsource = "#700"\n'
        self.assertEqual(len(load_attested(record(ok))), 1)
        for bad in ('pattern = "Komdu með hlý föt."', 'pattern = "frá … til 3"', 'pattern = "ég fer til Anna"', 'pattern = "rétt hjá, ég labba"'):
            with self.assertRaises(CurriculumError, msg=bad):
                load_attested(record(f'[[attested]]\n{bad}\nby = "native"\nsource = "#700"\n'))
        for bad_meta in ('by = "friend"\nsource = "#700"', 'by = "native"\nsource = "yesterday"', 'by = "native"\nsource = "#700"\nwho = "x"'):
            with self.assertRaises(CurriculumError, msg=bad_meta):
                load_attested(record(f'[[attested]]\npattern = "komdu með …"\n{bad_meta}\n'))

    def test_the_course_s_record_loads(self):
        entries = load_attested(ROOT / "curricula" / "is-en")
        self.assertTrue(entries)
        self.assertTrue({e["by"] for e in entries} <= {"native", "learner"})


if __name__ == "__main__":
    unittest.main()
