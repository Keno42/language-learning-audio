"""A line whose last letter is «ð» keeps the breath its last sound trails off into (the owner, 2026-12-03, on «Hvað er að?»: its final «ð»
was still at about -50 dBFS when the 60 ms tail after the last louder sample stopped it, heard as cut off): ``renderer.tail_for`` gives it
``PROVIDER_TAIL_MS`` after its speech, the last ``TRAILING_FADE_MS`` faded to silence. Any other line keeps the 60 ms it always had. A
provider's own trim keeps the longest tail, so the renderer's trim can keep it."""
import array
import unittest

from audiolesson.render.audio import PROVIDER_TAIL_MS, AudioClip
from audiolesson.render.renderer import TRAILING_FADE_MS, _cached, tail_for

RATE = 24000


def clip(*parts: tuple[float, int]) -> AudioClip:
    """Seconds of a square-ish signal at each amplitude, in order."""
    samples = array.array("h")
    for seconds, amp in parts:
        samples.extend((amp if k % 2 else -amp) for k in range(int(seconds * RATE)))
    return AudioClip(samples.tobytes(), RATE)


SPOKEN = ((0.3, 0), (1.0, 8000), (0.15, 120), (0.5, 0))  # silence, speech, a quiet breath, silence


class TrimTailTests(unittest.TestCase):
    def test_a_line_ending_in_eth_keeps_its_breath_faded_out(self):
        self.assertEqual(tail_for("Hvað er að?"), {"tail_ms": PROVIDER_TAIL_MS, "fade_ms": TRAILING_FADE_MS})
        self.assertEqual(tail_for("Það"), tail_for("Hvað er að?"))
        trimmed = clip(*SPOKEN).trimmed(**tail_for("Hvað er að?"))
        self.assertAlmostEqual(trimmed.seconds, 0.06 + 1.0 + PROVIDER_TAIL_MS / 1000, places=2)
        tail = array.array("h")
        tail.frombytes(trimmed.pcm)
        self.assertEqual(tail[-1], 0, "faded to silence: no click")
        self.assertTrue(any(abs(x) == 120 for x in tail[-int(0.15 * RATE):-int(0.03 * RATE)]), "the breath is there before the fade")

    def test_any_other_line_is_trimmed_as_it_always_was(self):
        for text in ("Takk.", "Góðan daginn.", "Hvað kostar þetta?"):
            self.assertEqual(tail_for(text), {}, text)
        self.assertAlmostEqual(clip(*SPOKEN).trimmed(**tail_for("Takk.")).seconds, 0.06 + 1.0 + 0.06, places=2)
        self.assertAlmostEqual(clip((0.5, 10)).trimmed().seconds, 0.06, places=2, msg="silence: what the cut-off check reads as silence")

    def test_the_renderer_keeps_the_tail_a_provider_left(self):
        """A provider trims with ``PROVIDER_TAIL_MS``; the renderer's own trim then gives each line its tail, from the same last loud sample."""
        import tempfile
        from pathlib import Path

        class Provider:
            name, parallel = "fake", False

            def cache_tag(self):
                return ""

            def synthesize(self, text, lang, voice, rate=1.0):
                return clip(*SPOKEN).trimmed(tail_ms=PROVIDER_TAIL_MS)

        with tempfile.TemporaryDirectory() as td:
            eth = _cached(Provider(), Path(td), "Hvað er að?", "is", "v", 1.0, True)
            plain = _cached(Provider(), Path(td), "Takk.", "is", "v", 1.0, True)
        self.assertAlmostEqual(eth.seconds - plain.seconds, (PROVIDER_TAIL_MS - 60) / 1000, places=2)
        # review of #676: the provider's clip already ends where the line's tail ends, so nothing is cut; the fade still is applied
        tail = array.array("h")
        tail.frombytes(eth.pcm)
        fade = int(RATE * TRAILING_FADE_MS / 1000)
        self.assertEqual(tail[-1], 0, "faded to silence after both trims")
        self.assertLess(abs(tail[-fade // 2]), 120, "halfway through the fade, under the breath's level")
        self.assertTrue(any(abs(x) == 120 for x in tail[-int(0.15 * RATE):-fade]), "the breath is there before the fade")


if __name__ == "__main__":
    unittest.main()
