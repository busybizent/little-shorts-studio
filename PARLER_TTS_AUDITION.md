# Parler-TTS character voice audition

This is a separate, CPU-only research audition. It does not alter the current pilot voice routing or select a production voice.

- Model: [parler-tts/parler-tts-mini-v1](https://huggingface.co/parler-tts/parler-tts-mini-v1)
- Upstream model card declares Apache-2.0 for the checkpoint.
- The published card describes a 0.9B-parameter model; the weight file is approximately 3.51 GB.
- Inference code is pinned to upstream repository commit `d108732cd57788ec86bc857d99a6cabd66663d68`.
- Two original style prompts are used to audition a youthful/curious Milo and friendly/energetic Pip. No real-person voice is cloned.
- Same dialogue scripts are used in the existing Kokoro/Piper pack for comparison.

## Important limitations

An Apache-2.0 checkpoint licence is not a blanket legal conclusion about every training-data right, generated-audio use, or downstream distribution. Retain the upstream model card and notices and assess rights before commercial release.

The Parler voice descriptions are conditioning prompts, not a guarantee of exact identity or emotionally convincing delivery. WAV validity, duration and signal checks are technical checks only. A human must listen to both files for warmth, intelligibility, pronunciation, natural pauses, emotional range and distinction before any voice can be selected.

The 3.51 GB model may be close to the memory/disk limits of a standard free public runner. The workflow is intentionally isolated from the existing Kokoro/Piper audition and the animation render. A resource failure is a useful constraint finding, not a reason to silently switch to paid compute.

## Workflow

`.github/workflows/parler-audition.yml` generates the two WAVs and a manifest on a standard CPU GitHub Actions runner. The artifact is for audition only; the existing pilot and daily 2D workflow are unchanged.
