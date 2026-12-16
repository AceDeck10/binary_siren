import tempfile
import time
import unittest
import wave
from pathlib import Path

from binary_siren.audio.recorder import AudioRecorder


class FakeAudioEngine:
    def __init__(self):
        self.running = False
        self.reads = 0

    def start_capture(self, device_index, sample_rate):
        self.running = True

    def read_capture(self, capacity=8192):
        self.reads += 1

        if self.reads == 1:
            return (0.0, 0.5, -0.5, 1.0, -1.0)

        return ()

    def stop_capture(self):
        self.running = False


class AudioRecorderTests(unittest.TestCase):
    def test_writes_16_bit_wav(self):
        self._test_wav(44100, 16, 2)

    def test_writes_24_bit_wav(self):
        self._test_wav(48000, 24, 3)

    def _test_wav(self, sample_rate, bit_depth, sample_width):
        engine = FakeAudioEngine()
        recorder = AudioRecorder(engine)

        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "recording.wav"

            recorder.start(
                path,
                device_index=0,
                sample_rate=sample_rate,
                bit_depth=bit_depth,
            )

            deadline = time.monotonic() + 2

            while engine.reads == 0 and time.monotonic() < deadline:
                time.sleep(0.01)

            recorder.stop()

            self.assertTrue(path.is_file())

            with wave.open(str(path), "rb") as audio:
                self.assertEqual(audio.getnchannels(), 1)
                self.assertEqual(audio.getframerate(), sample_rate)
                self.assertEqual(audio.getsampwidth(), sample_width)
                self.assertEqual(audio.getnframes(), 5)

            self.assertFalse(engine.running)


if __name__ == "__main__":
    unittest.main()
