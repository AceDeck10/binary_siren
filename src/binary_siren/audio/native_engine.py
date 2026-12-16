import ctypes
import sys
from dataclasses import dataclass
from pathlib import Path

BS_CAPTURE = 1
BS_PLAYBACK = 2
BS_OK = 0
BS_ABI_VERSION = 2


class _AudioDeviceInfo(ctypes.Structure):
    _fields_ = [
        ("struct_size", ctypes.c_uint32),
        ("direction", ctypes.c_uint32),
        ("index", ctypes.c_uint32),
        ("max_channels", ctypes.c_uint32),
        ("is_default", ctypes.c_uint32),
        ("name", ctypes.c_char * 256),
    ]


@dataclass(frozen=True, slots=True)
class NativeAudioDevice:
    index: int
    direction: int
    name: str
    max_channels: int | None
    is_default: bool


def _library_path() -> Path:
    bundle_dir = getattr(sys, "_MEIPASS", None)

    if bundle_dir is not None:
        bundled = Path(bundle_dir) / "binary_siren_audio.dll"
        if bundled.is_file():
            return bundled

    project_root = Path(__file__).resolve().parents[3]
    development = project_root / "build" / "binary_siren_audio.dll"

    if development.is_file():
        return development

    raise FileNotFoundError(
        "Native audio DLL not found. Build "
        "build\\binary_siren_audio.dll first."
    )


class NativeAudioEngine:
    def __init__(self) -> None:
        self._library = ctypes.WinDLL(str(_library_path()))
        self._configure_functions()
        self._initialized = False

        version = self._library.binary_siren_audio_abi_version()

        if version != BS_ABI_VERSION:
            raise RuntimeError(
                f"Native audio ABI mismatch: expected "
                f"{BS_ABI_VERSION}, got {version}"
            )

        status = self._library.binary_siren_audio_initialize()

        if status != BS_OK:
            raise RuntimeError(
                f"Native audio initialization failed: {status}"
            )

        self._initialized = True

    def _configure_functions(self) -> None:
        library = self._library

        library.binary_siren_audio_abi_version.argtypes = []
        library.binary_siren_audio_abi_version.restype = ctypes.c_uint32

        library.binary_siren_audio_initialize.argtypes = []
        library.binary_siren_audio_initialize.restype = ctypes.c_int32

        library.binary_siren_audio_refresh_devices.argtypes = []
        library.binary_siren_audio_refresh_devices.restype = ctypes.c_int32

        library.binary_siren_audio_device_count.argtypes = [
            ctypes.c_uint32
        ]
        library.binary_siren_audio_device_count.restype = ctypes.c_int32

        library.binary_siren_audio_device_get.argtypes = [
            ctypes.c_uint32,
            ctypes.c_uint32,
            ctypes.POINTER(_AudioDeviceInfo),
        ]
        library.binary_siren_audio_device_get.restype = ctypes.c_int32

        library.binary_siren_audio_capture_start.argtypes = [
            ctypes.c_uint32,
            ctypes.c_uint32,
        ]
        library.binary_siren_audio_capture_start.restype = ctypes.c_int32

        library.binary_siren_audio_capture_available.argtypes = []
        library.binary_siren_audio_capture_available.restype = ctypes.c_int32

        library.binary_siren_audio_capture_read.argtypes = [
            ctypes.POINTER(ctypes.c_float),
            ctypes.c_uint32,
        ]
        library.binary_siren_audio_capture_read.restype = ctypes.c_int32

        library.binary_siren_audio_capture_dropped.argtypes = []
        library.binary_siren_audio_capture_dropped.restype = ctypes.c_int64

        library.binary_siren_audio_capture_stop.argtypes = []
        library.binary_siren_audio_capture_stop.restype = ctypes.c_int32

        library.binary_siren_audio_shutdown.argtypes = []
        library.binary_siren_audio_shutdown.restype = ctypes.c_int32

    def refresh_devices(self) -> tuple[NativeAudioDevice, ...]:
        self._ensure_initialized()

        status = self._library.binary_siren_audio_refresh_devices()

        if status != BS_OK:
            raise RuntimeError(f"Device refresh failed: {status}")

        devices = []

        for direction in (BS_CAPTURE, BS_PLAYBACK):
            count = self._library.binary_siren_audio_device_count(direction)

            if count < 0:
                raise RuntimeError(f"Device enumeration failed: {count}")

            for index in range(count):
                info = _AudioDeviceInfo()
                info.struct_size = ctypes.sizeof(_AudioDeviceInfo)

                status = self._library.binary_siren_audio_device_get(
                    direction, index, ctypes.byref(info)
                )

                if status != BS_OK:
                    raise RuntimeError(f"Device query failed: {status}")

                devices.append(
                    NativeAudioDevice(
                        index=info.index,
                        direction=info.direction,
                        name=info.name.decode("utf-8", errors="replace"),
                        max_channels=info.max_channels or None,
                        is_default=bool(info.is_default),
                    )
                )

        return tuple(devices)

    def start_capture(
        self,
        device_index: int,
        sample_rate: int = 48000,
    ) -> None:
        self._ensure_initialized()

        status = self._library.binary_siren_audio_capture_start(
            device_index, sample_rate
        )

        if status != BS_OK:
            raise RuntimeError(f"Capture start failed: {status}")

    def read_capture(self, capacity: int = 8192) -> tuple[float, ...]:
        self._ensure_initialized()

        if capacity <= 0:
            raise ValueError("Capacity must be positive.")

        available = self._library.binary_siren_audio_capture_available()

        if available < 0:
            raise RuntimeError("Capture is not running.")

        count = min(available, capacity)

        if count == 0:
            return ()

        buffer = (ctypes.c_float * count)()

        received = self._library.binary_siren_audio_capture_read(
            buffer, count
        )

        if received < 0:
            raise RuntimeError(f"Capture read failed: {received}")

        return tuple(buffer[:received])

    @property
    def dropped_capture_samples(self) -> int:
        self._ensure_initialized()
        return self._library.binary_siren_audio_capture_dropped()

    def stop_capture(self) -> None:
        self._ensure_initialized()

        status = self._library.binary_siren_audio_capture_stop()

        if status != BS_OK:
            raise RuntimeError(f"Capture stop failed: {status}")

    def shutdown(self) -> None:
        if not self._initialized:
            return

        status = self._library.binary_siren_audio_shutdown()
        self._initialized = False

        if status != BS_OK:
            raise RuntimeError(f"Native audio shutdown failed: {status}")

    def _ensure_initialized(self) -> None:
        if not self._initialized:
            raise RuntimeError("Native audio engine is shut down.")

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_value, traceback):
        self.shutdown()
