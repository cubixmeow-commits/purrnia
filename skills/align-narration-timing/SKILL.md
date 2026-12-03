---
name: align-narration-timing
description: Get word-level timings from narration audio with WhisperX forced alignment, for karaoke caption timing and for verifying that performed audio matches the locked script. Use when building narrated reels or checking a narration take.
---

# Align Narration Timing

## Objective

Produce word-level timestamps from a narration file that karaoke captions can be built from directly, and a transcript that can be diffed against the locked script.

## Required context

- The narration audio file and the locked script it was performed from.
- The caption rules in force: full sentences on screen one at a time, caption block ending by about 70% of frame height, one drawtext per line with the highlight box under the active word.

## Workflow

1. Run WhisperX alignment on the audio to get per-word start and end times. Speaker diarization is not needed and stays off.
2. Diff the aligned transcript against the locked script. Any word the performer changed, dropped, or added is flagged before captions are built.
3. Build caption cues from the word timings, grouped into full sentences, split only at clause boundaries.
4. If the performed text and the locked script disagree materially, stop and surface it. Captions are never built on an unverified take.

## Output standard

A word-timing file for the caption build, plus a verified match (or a flagged mismatch list) between the audio and the locked script.

## Guardrails

- Timings estimated from character counts are a draft placeholder only; published pieces use aligned timings.
- A mismatch is reported, not papered over by editing captions to match the audio silently.
- Heavy install (PyTorch stack): run where the environment supports it, and cache timings with the piece's production files.

## References

- Upstream tool: m-bain/whisperX (BSD-2-Clause), https://github.com/m-bain/whisperX.
