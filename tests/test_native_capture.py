import time
import unittest

from binary_siren.audio.native_engine import (
    BS_CAPTURE,
    NativeAudioEngine,
)


class NativeCaptureTests(unittest.TestCase):
    def test_captures_microphone_samples(self):
        with NativeAudioEngine() as engine:
            devices = [
                device
                for device in engine.refresh_devices()
                if device.direction == BS_CAPTURE
            ]

            self.assertTrue(devices, "No capture devices found.")

            device = next(
                (item for item in devices if item.is_default),
                devices[0],
            )

            engine.start_capture(device.index, 48000)

            try:
                samples = ()

                deadline = time.monotonic() + 5

                while time.monotonic() < deadline:
                    samples = engine.read_capture()

                    if samples:
                        break

                    time.sleep(0.05)

                self.assertTrue(
                    samples,
                    "No microphone samples received within five seconds.",
                )

                print(f"\nDevice: {device.name}")
                print(f"Samples received: {len(samples)}")
                print(f"Peak amplitude: {max(abs(x) for x in samples):.6f}")
                print(
                    f"Dropped samples: "
                    f"{engine.dropped_capture_samples}"
                )

            finally:
                engine.stop_capture()


if __name__ == "__main__":
    unittest.main()
