import sys
import types
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
sys.modules.setdefault("pyaudio", types.SimpleNamespace(paInt16=8))
import tuner


class PitchBufferTests(unittest.TestCase):
    def test_pause_discards_old_pitch_before_new_string(self):
        detector = tuner.PitchDetector.__new__(tuner.PitchDetector)
        from collections import deque
        detector.pitch_buffer = deque([110] * 5, maxlen=5)
        detector.SMOOTHING_WINDOW = 5
        detector.missed_pitches = 0
        detector.MAX_MISSED_PITCHES = 3
        detector.NOISE_GATE_THRESHOLD = 250
        detector.RATE = 44100
        detector.CHUNK = 4096
        detector.stream = MagicMock()
        detector.stream.read.return_value = b"\x00\x00" * 4096
        with patch.object(tuner, "detect_pitch_autocorrelation", side_effect=[None, None, 110, None, None, None, 220, 220, 220, 220, 220]):
            for _ in range(2):
                self.assertIsNone(detector.get_pitch())
            self.assertEqual(len(detector.pitch_buffer), 5)
            self.assertEqual(detector.get_pitch(), 110)
            for _ in range(3):
                self.assertIsNone(detector.get_pitch())
            self.assertEqual(len(detector.pitch_buffer), 0)
            for _ in range(4):
                self.assertIsNone(detector.get_pitch())
            self.assertEqual(detector.get_pitch(), 220)
