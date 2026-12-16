import ctypes
from pathlib import Path


class AudioDeviceInfo(ctypes.Structure):
    _fields_ = [
        ("struct_size", ctypes.c_uint32),
        ("direction", ctypes.c_uint32),
        ("index", ctypes.c_uint32),
        ("max_channels", ctypes.c_uint32),
        ("is_default", ctypes.c_uint32),
        ("name", ctypes.c_char * 256),
    ]


library_path = Path("build/binary_siren_audio.dll").resolve()
audio = ctypes.WinDLL(str(library_path))

audio.binary_siren_audio_initialize.restype = ctypes.c_int32

audio.binary_siren_audio_device_count.argtypes = [ctypes.c_uint32]
audio.binary_siren_audio_device_count.restype = ctypes.c_int32

audio.binary_siren_audio_device_get.argtypes = [
    ctypes.c_uint32,
    ctypes.c_uint32,
    ctypes.POINTER(AudioDeviceInfo),
]
audio.binary_siren_audio_device_get.restype = ctypes.c_int32

audio.binary_siren_audio_shutdown.restype = ctypes.c_int32

try:
    status = audio.binary_siren_audio_initialize()
    assert status == 0, f"Initialization failed: {status}"

    for direction, label in [(1, "Capture"), (2, "Playback")]:
        count = audio.binary_siren_audio_device_count(direction)
        assert count >= 0, f"{label} enumeration failed: {count}"

        print(f"\n{label} devices: {count}")

        for index in range(count):
            device = AudioDeviceInfo()
            device.struct_size = ctypes.sizeof(AudioDeviceInfo)

            status = audio.binary_siren_audio_device_get(
                direction,
                index,
                ctypes.byref(device),
            )
            assert status == 0, f"Device query failed: {status}"

            name = device.name.decode("utf-8", errors="replace")
            default = " [default]" if device.is_default else ""

            print(
                f"  {index}: {name} "
                f"({device.max_channels} channels){default}"
            )

finally:
    audio.binary_siren_audio_shutdown()
