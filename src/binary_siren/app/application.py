import sys

from PySide6.QtWidgets import QApplication, QMainWindow

from binary_siren.audio.device_panel import AudioDevicePanel
from binary_siren.audio.native_engine import NativeAudioEngine


class MainWindow(QMainWindow):
    def __init__(self, engine: NativeAudioEngine) -> None:
        super().__init__()

        self.engine = engine

        self.setWindowTitle("Binary Siren")
        self.resize(1280, 800)
        self.setCentralWidget(AudioDevicePanel(engine))
        self.statusBar().showMessage("Ready")

    def closeEvent(self, event) -> None:
        self.engine.shutdown()
        super().closeEvent(event)


def main() -> int:
    application = QApplication(sys.argv)
    application.setApplicationName("Binary Siren")

    engine = NativeAudioEngine()
    window = MainWindow(engine)
    window.show()

    return application.exec()
