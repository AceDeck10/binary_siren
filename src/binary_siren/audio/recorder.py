import math
import struct
import threading
import time
import wave
from pathlib import Path

from .native_engine import NativeAudioEngine


class AudioRecorder:
    def __init__(self, engine: NativeAudioEngine) -> None:
        self._engine = engine
        self._thread: threading.Thread | None = None
        self._stop_event = threading.Event()
        self._started_event = threading.Event()
        self._error: Exception | None = None
        self._path: Path | None = None
        self._sample_rate = 0
        self._bit_depth = 0
        self._recording = False

    @property
    def is_recording(self) -> bool:
        return self._recording

    def start(
        self,
        path: str | Path,
        device_index: int,
        sample_rate: int = 48000,
        bit_depth: int = 24,
    ) -> None:
        if self._recording or (
            self._thread is not None and self._thread.is_alive()
        ):
            raise RuntimeError("A recording is already active.")

        if sample_rate not in (44100, 48000):
            raise ValueError("Sample rate must be 44100 or 48000 Hz.")

        if bit_depth not in (16, 24):
            raise ValueError("Bit depth must be 16 or 24.")

        output = Path(path)
        if not output.parent.is_dir():
            raise FileNotFoundError(output.parent)

        self._path = output
        self._sample_rate = sample_rate
        self._bit_depth = bit_depth
        self._error = None
        self._stop_event.clear()
        self._started_event.clear()

        try:
            self._engine.start_capture(device_index, sample_rate)
        except Exception:
            raise

        self._recording = True
        self._thread = threading.Thread(
            target=self._record,
            name="BinarySirenRecorder",
            daemon=True,
        )

        try:
            self._thread.start()
            self._started_event.wait()
        except Exception:
            self._recording = False
            self._engine.stop_capture()
            raise

    def stop(self) -> None:
        if self._thread is None:
            return

        self._stop_event.set()
        self._thread.join()

        self._recording = False
        self._thread = None

        if self._error is not None:
            error = self._error
            self._error = None
            raise RuntimeError("Recording failed.") from error

    def _record(self) -> None:
        try:
            with wave.open(str(self._path), "wb") as output:
                output.setnchannels(1)
                output.setsampwidth(self._bit_depth // 8)
                output.setframerate(self._sample_rate)

                self._started_event.set()

                while not self._stop_event.is_set():
                    samples = self._engine.read_capture(8192)

                    if samples:
                        output.writeframesraw(self._encode(samples))
                    else:
                        time.sleep(0.01)

                # Drain samples already waiting in the ring buffer.
                while True:
                    samples = self._engine.read_capture(8192)
                    if not samples:
                        break
                    output.writeframesraw(self._encode(samples))

        except Exception as error:
            self._error = error

        finally:
            try:
                self._engine.stop_capture()
            except Exception as error:
                if self._error is None:
                    self._error = error

            self._recording = False

    def _encode(self, samples: tuple[float, ...]) -> bytes:
        if self._bit_depth == 16:
            output = bytearray(len(samples) * 2)

            for index, sample in enumerate(samples):
                value = self._pcm_value(sample, 32768, 32767)
                struct.pack_into("<h", output, index * 2, value)

            return bytes(output)

        output = bytearray(len(samples) * 3)

        for index, sample in enumerate(samples):
            value = self._pcm_value(sample, 8388608, 8388607)
            offset = index * 3
            output[offset:offset + 3] = value.to_bytes(
                3, byteorder="little", signed=True
            )

        return bytes(output)

    @staticmethod
    def _pcm_value(sample: float, negative_scale: int, positive_scale: int) -> int:
        if not math.isfinite(sample):
            sample = 0.0

        sample = max(-1.0, min(1.0, sample))

        if sample < 0:
            return round(sample * negative_scale)

        return round(sample * positive_scale)
