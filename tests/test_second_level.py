"""#327 (the owner, before the trip: «more new scenes; the old ones have been played too often»): a lesson that plays a new level of its theme
plays the next ready level of another theme once, in its first spare-time scene slot, the partner's lines translated; that level then counts
as played, as the lesson's own does (``PlanConfig.second_new_level``, ``meta.second_theme``)."""
import unittest
import tests.test_shared_practice as course


class SecondLevelTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.course = course.SharedPracticeTests._course(4)

    def test_a_lesson_with_a_new_level_plays_another_theme_s_next_level_once(self):
        seconds = [(sc, sc.meta["second_theme"]) for _, _, sc in self.course if sc.meta.get("second_theme")]
        self.assertGreaterEqual(len(seconds), 2, "lessons 2 and 3 of a new course have another level ready (later ones teach each level's lines for it)")
        for sc, key in seconds:
            theme_id, level = key.rsplit(":", 1)
            self.assertNotEqual(theme_id, sc.meta["theme"]["id"], "another theme than the lesson's own")
            plays = [e for e in sc.exercises if e.kind == "dialogue" and e.label.startswith(f"dialogue: theme:{key} ")]
            self.assertEqual(len(plays), 1, "played once")
            self.assertNotIn(key, sc.meta["heard_themes"], "a new level, not one heard again")

    def test_the_second_level_counts_as_played(self):
        _, learner, sc = next((c, l, s) for c, l, s in self.course if s.meta.get("second_theme"))
        theme_id, level = sc.meta["second_theme"].rsplit(":", 1)
        # the course applied each lesson to one learner: the level is done, and it rests as a played level does
        self.assertGreaterEqual(learner.themes_done.get(theme_id, 0), int(level))
        self.assertIn(sc.meta["second_theme"], learner.levels_last)


if __name__ == "__main__":
    unittest.main()
