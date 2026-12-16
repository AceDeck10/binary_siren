# Architecture

**Document ID:** BS-ARCH-0001
**Status:** Provisional

## System boundaries

- app: application lifecycle and coordination.
- audio: audio engine and device interaction.
- midi: MIDI events and composition.
- mixer: channel routing and mixing.
- plugins: third-party plugin hosting.
- effects: built-in DSP.
- project: project state and persistence.
- ui: windows, views and controls.

## Initial architecture

The UI SHALL NOT perform real-time audio processing.

The audio engine SHALL operate independently of UI responsiveness.

Audio processing SHALL use a native real-time component where
Python cannot provide the required timing guarantees.

The UI and audio engine SHALL communicate through explicit
commands and state updates.

Plugin failures SHOULD be isolated from the main application.

## Decisions pending verification

- WASAPI backend and library.
- Native audio engine implementation.
- VST3 hosting library.
- VST2 compatibility and licensing.
- Audio thread and process boundaries.
- Project file format.

No unverified library is an architectural dependency.

## Naming

The product is Binary Siren. Machine identifiers use `binary_siren`.
The executable remains `binary_siren.exe`.
