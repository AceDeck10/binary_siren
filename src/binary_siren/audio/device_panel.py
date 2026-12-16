from PySide6.QtWidgets import (
    QComboBox,
    QFormLayout,
    QGroupBox,
    QLabel,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from binary_siren.audio.native_engine import (
    BS_CAPTURE,
    BS_PLAYBACK,
    NativeAudioDevice,
    NativeAudioEngine,
)


class AudioDevicePanel(QWidget):
    def __init__(self, engine: NativeAudioEngine) -> None:
        super().__init__()

        self.engine = engine

        self.input_devices = QComboBox()
        self.output_devices = QComboBox()
        self.device_status = QLabel("Not scanned")

        refresh_button = QPushButton("Refresh devices")
        refresh_button.clicked.connect(self.refresh_devices)

        device_group = QGroupBox("Audio devices")
        device_layout = QFormLayout(device_group)
        device_layout.addRow("Input", self.input_devices)
        device_layout.addRow("Output", self.output_devices)

        layout = QVBoxLayout(self)
        layout.addWidget(QLabel("Binary Siren"))
        layout.addWidget(device_group)
        layout.addWidget(refresh_button)
        layout.addWidget(self.device_status)
        layout.addStretch()

        self.refresh_devices()

    def refresh_devices(self) -> None:
        self.input_devices.clear()
        self.output_devices.clear()

        try:
            devices = self.engine.refresh_devices()
        except Exception as error:
            self.device_status.setText(
                f"Device scan failed: {error}"
            )
            return

        inputs = [
            device for device in devices
            if device.direction == BS_CAPTURE
        ]
        outputs = [
            device for device in devices
            if device.direction == BS_PLAYBACK
        ]

        for device in inputs:
            self._add_device(self.input_devices, device)

        for device in outputs:
            self._add_device(self.output_devices, device)

        self.device_status.setText(
            f"{len(inputs)} input devices, "
            f"{len(outputs)} output devices"
        )

        if not inputs:
            self.input_devices.addItem("No input devices")

        if not outputs:
            self.output_devices.addItem("No output devices")

    @staticmethod
    def _add_device(
        combo: QComboBox,
        device: NativeAudioDevice,
    ) -> None:
        label = device.name

        if device.max_channels is not None:
            label += f" ({device.max_channels} channels)"

        if device.is_default:
            label += " [default]"

        combo.addItem(label, device.index)
