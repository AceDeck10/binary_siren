import sys

from PySide6.QtWidgets import (
    QApplication,
    QLabel,
    QMainWindow,
    QWidget,
)


class MainWindow(QMainWindow):
    def __init__(self) -> None:
        super().__init__()

        self.setWindowTitle("binary_siren")
        self.resize(1280, 800)

        workspace = QWidget()
        workspace.setObjectName("workspace")

        self.setCentralWidget(workspace)
        self.statusBar().showMessage("Ready")


def main() -> int:
    application = QApplication(sys.argv)
    application.setApplicationName("binary_siren")

    window = MainWindow()
    window.show()

    return application.exec()
