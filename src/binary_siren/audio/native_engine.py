import ctypes
import sys
from dataclasses import dataclass
from pathlib import Path


BS_CAPTURE = 1
BS_PLAYBACK = 2
BS_OK = 0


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
    # PyInstaller one-folder/one-file runtime location.
    bundle_dir = getattr(sys, "_MEIPASS", None)

    if bundle_dir is not None:
        bundled = Path(bundle_dir) / "binary_siren_audio.dll"
        if bundled.is_file():
            return bundled

    # Development build location.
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

        library.binary_siren_audio_shutdown.argtypes = []
        library.binary_siren_audio_shutdown.restype = ctypes.c_int32

    def refresh_devices(self) -> tuple[NativeAudioDevice, ...]:
        self._ensure_initialized()

        status = self._library.binary_siren_audio_refresh_devices()

        if status != BS_OK:
            raise RuntimeError(
                f"Native device refresh failed: {status}"
            )

        devices = []

        for direction in (BS_CAPTURE, BS_PLAYBACK):
            count = self._library.binary_siren_audio_device_count(
                direction
            )

            if count < 0:
                raise RuntimeError(
                    f"Native device enumeration failed: {count}"
                )

            for index in range(count):
                info = _AudioDeviceInfo()
                info.struct_size = ctypes.sizeof(_AudioDeviceInfo)

                status = self._library.binary_siren_audio_device_get(
                    direction,
                    index,
                    ctypes.byref(info),
                )

                if status != BS_OK:
                    raise RuntimeError(
                        f"Native device query failed: {status}"
                    )

                devices.append(
                    NativeAudioDevice(
                        index=info.index,
                        direction=info.direction,
                        name=info.name.decode(
                            "utf-8", errors="replace"
                        ),
                        max_channels=(
                            info.max_channels or None
                        ),
                        is_default=bool(info.is_default),
                    )
                )

        return tuple(devices)

    def shutdown(self) -> None:
        if not self._initialized:
            return

        status = self._library.binary_siren_audio_shutdown()
        self._initialized = False

        if status != BS_OK:
            raise RuntimeError(
                f"Native audio shutdown failed: {status}"
            )

    def _ensure_initialized(self) -> None:
        if not self._initialized:
            raise RuntimeError("Native audio engine is shut down.")

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_value, traceback):
        self.shutdown()
