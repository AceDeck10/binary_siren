# Build and Release

**Document ID:** BS-REL-0001
**Status:** Initial

## Target

Windows 10/11 x64.

## Runtime

Python 3.13.14 during development.
Python SHALL NOT be required on target systems.

## Packaging

PyInstaller SHALL package the application and required runtime
libraries.

The user SHALL launch the application through binary_siren.exe.

A one-folder distribution is the initial packaging target.
One-file packaging may follow if reliable.

## Release verification

Test the packaged application outside the development
environment.

Verify startup, audio device access, recording, playback,
import, project persistence and export.

A successful development run does not establish release
compliance.
