import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from notes import freq_to_note

class NoteConversionTests(unittest.TestCase):
    def test_reference_notes(self):
        for frequency, expected in [(82.4069, "E2"), (110, "A2"), (146.832, "D3"), (195.998, "G3"), (246.942, "B3"), (329.628, "E4"), (440, "A4")]:
            with self.subTest(note=expected):
                note, cents = freq_to_note(frequency)
                self.assertEqual(note, expected)
                self.assertAlmostEqual(cents, 0, delta=0.05)

    def test_cents_above_and_below(self):
        for offset in (-25, 25):
            with self.subTest(offset=offset):
                note, cents = freq_to_note(440 * 2 ** (offset / 1200))
                self.assertEqual(note, "A4")
                self.assertAlmostEqual(cents, offset, places=6)

    def test_adjustable_reference(self):
        note, cents = freq_to_note(432, reference_a4=432)
        self.assertEqual(note, "A4")
        self.assertAlmostEqual(cents, 0, places=6)
        self.assertNotAlmostEqual(freq_to_note(432)[1], 0, places=1)
        with self.assertRaises(ValueError):
            freq_to_note(440, reference_a4=0)

    def test_nonpositive_frequency(self):
        for frequency in (0, -1):
            with self.subTest(frequency=frequency):
                self.assertEqual(freq_to_note(frequency), (None, 0.0))

if __name__ == "__main__":
    unittest.main()
