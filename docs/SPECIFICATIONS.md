# Specifications

**Document ID:** BS-SPEC-0001
**Status:** Initial

## Purpose

Defines the initial product scope and release requirements.

## Product scope

binary_siren is a Windows DAW supporting MIDI composition,
audio recording, importing, mixing, effects, plugins and export.

## Version 0.1 — Vertical slice

### Application

- BS-APP-001: The application SHALL launch from its packaged EXE.
- BS-APP-002: The application SHALL run without installed Python.
- BS-APP-003: The application SHALL save and reopen projects.

### Audio devices

- BS-AUD-001: The user SHALL select an input device.
- BS-AUD-002: The user SHALL select an output device.
- BS-AUD-003: The application SHALL handle device disconnection.

### Recording and playback

- BS-REC-001: The application SHALL record mono audio.
- BS-REC-002: Recording SHALL support 44.1 kHz.
- BS-REC-003: Recording SHALL support 48 kHz.
- BS-PLY-001: The application SHALL play stereo audio.

### Import and export

- BS-IMP-001: The application SHALL import WAV files.
- BS-IMP-002: The application SHALL import MP3 files.
- BS-IMP-003: The application SHALL import FLAC files.
- BS-EXP-001: The application SHALL export stereo WAV.
- BS-EXP-002: Export SHALL support 44.1 kHz and 48 kHz.

### Arrangement and mixer

- BS-ARR-001: The user SHALL arrange audio clips on a timeline.
- BS-MIX-001: The user SHALL adjust channel volume.
- BS-MIX-002: The user SHALL adjust stereo panning.
- BS-MIX-003: The user SHALL mute and solo channels.
- BS-MIX-004: The mixer SHALL display audio meters.

### Release

- BS-REL-001: The release SHALL include all required runtime files.
- BS-REL-002: The EXE SHALL launch on a clean supported system.
- BS-REL-003: The packaged application SHALL complete a
  recording-to-export workflow.

## Later releases

MIDI composition, piano roll, drum machine, VST hosting,
built-in effects, automation and advanced mixer processing.

These features remain part of the product scope but are not
all prerequisites for the first vertical slice.

## Acceptance

Version 0.1 is complete when its mandatory requirements pass
verification in the packaged Windows application.
