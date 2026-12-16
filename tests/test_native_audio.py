import unittest

from binary_siren.audio.native_engine import (
    BS_CAPTURE,
    BS_PLAYBACK,
    NativeAudioEngine,
)


class NativeAudioTests(unittest.TestCase):
    def test_enumerates_devices(self):
        with NativeAudioEngine() as engine:
            devices = engine.refresh_devices()

            for device in devices:
                self.assertTrue(device.name)
                self.assertIn(
                    device.direction,
                    (BS_CAPTURE, BS_PLAYBACK),
                )

            capture = [
                device for device in devices
                if device.direction == BS_CAPTURE
            ]
            playback = [
                device for device in devices
                if device.direction == BS_PLAYBACK
            ]

            print(f"\nCapture devices: {len(capture)}")
            for device in capture:
                print(
                    f"  {device.name}; "
                    f"channels={device.max_channels}; "
                    f"default={device.is_default}"
                )

            print(f"\nPlayback devices: {len(playback)}")
            for device in playback:
                print(
                    f"  {device.name}; "
                    f"channels={device.max_channels}; "
                    f"default={device.is_default}"
                )


if __name__ == "__main__":
    unittest.main()
