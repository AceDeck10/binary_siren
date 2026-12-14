"""Application entry point."""

import sys

from PySide6.QtWidgets import QApplication, QLabel, QMainWindow


def main() -> int:
    """Start the binary_siren application."""
    app = QApplication(sys.argv)

    window = QMainWindow()
    window.setWindowTitle("binary_siren")
    window.resize(1280, 800)
    window.setCentralWidget(QLabel("binary_siren"))
    window.show()

    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
