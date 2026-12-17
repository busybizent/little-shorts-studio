# V3 TTS licensing and audition gate

Audit date: 2026-12-17

This document records a conservative pre-production review. It does not approve any voice for release. Model, inference-code, voice-asset, dataset and dependency terms must be checked separately.

## Current decision

- Keep the existing Kokoro production path unchanged.
- Do not promote Parler-TTS from an audition to production based on WAV generation or automated metrics.
- Compare short, identical dialogue samples before any full episode render.
- No voice cloning, celebrity imitation, or prompts naming real people. Use original fictional character descriptions only.

## Candidate review

| Candidate | Code / model terms found | Voice / data caveat | V3 decision |
|---|---|---|---|
| Kokoro 82M | Upstream model card states Apache-2.0 weights; inference stack has separately licensed dependencies (including eSpeak NG when used). | The upstream model card identifies CC-BY audio among v1.0 training data. Do not assume the model licence alone clears every voice asset or dependency. Preserve notices and verify the exact voice release and provenance. | Retain as baseline; compare alternatives on identical lines. |
| Parler-TTS Mini v1 (0.9B) | The actual repository audition script loads `parler-tts/parler-tts-mini-v1`; its model card states Apache-2.0. The inference code is installed from a pinned Parler-TTS Git commit. | The model card lists MLS English, filtered LibriTTS-R and speaker-description data. Avoid named-speaker prompts; use generic synthetic character descriptions. Record the exact checkpoint, inference library and dataset/model-card URLs. | Existing CPU audition is v1, **not v1.1**. The v1.1 checkpoint has not been auditioned in this repository. Do not describe the current WAVs as v1.1. |
| Piper | Current OHF-Voice engine is GPL-3.0-or-later. | Piper explicitly says voice rights come from each model's training data and trainer; inspect every MODEL_CARD and the full fine-tuning chain. Some voices are not suitable for commercial use. | Deprioritise until a specific voice has a clean commercial-use chain. |
| Community Kokoro CC0 voices | The n33kos/kokoro-voices repository declares CC0 for its collection; Kokoro itself remains separately licensed. | Check the selected voice file, author/provenance and sample. CC0 on a repository does not prove that an uploaded voice was created without imitating or recording an identifiable person. | Worth a controlled audition if provenance is clear. |

## Exact implementation checked

- `parler_audition.py` currently sets `MODEL_ID = "parler-tts/parler-tts-mini-v1"`.
- `.github/workflows/parler-audition.yml` installs the Parler inference repository at commit `d108732cd57788ec86bc857d99a6cabd66663d68`.
- The script creates one WAV for Milo and one for Pip, using distinct text-only style descriptions.
- Its manifest correctly says that valid WAV output does not establish naturalness or intelligibility.
- The current workflow does not create a side-by-side matched Kokoro-versus-Parler render, and the audition script does not record the resolved model revision or package lock/SBOM. Therefore it is not yet a reproducible comparative voice-selection test.

## Source records

- Kokoro model card: https://huggingface.co/hexgrad/Kokoro-82M
- Kokoro community voice collection and CC0 notice: https://github.com/n33kos/kokoro-voices
- Parler-TTS Mini v1 model card: https://huggingface.co/parler-tts/parler-tts-mini-v1
- Parler-TTS Mini v1.1 model card (not yet auditioned here): https://huggingface.co/parler-tts/parler-tts-mini-v1.1
- Piper voice licensing guidance: https://github.com/OHF-Voice/piper1-gpl/blob/main/docs/LICENSING.md
- Piper commercial-use voice list: https://github.com/OHF-Voice/piper1-gpl/blob/main/docs/COMMERCIAL_USE.md

## Audition protocol

1. Generate the same short, identical two-character exchange with Kokoro and each Parler checkpoint under test. The existing Parler WAVs are not yet a matched comparison with the current Kokoro pilot dialogue.
2. Keep each character's description fixed across all lines.
3. Milo description: youthful-sounding, curious, playful, bright, naturally conversational; no reference to a real person.
4. Pip description: friendly, energetic, mischievous, warm, naturally conversational; clearly distinct from Milo; no reference to a real person.
5. Use punctuation and sentence structure for natural pauses; avoid excessive exclamation marks and over-enunciation.
6. Save raw per-speaker WAVs, a mixed dialogue preview, exact model/checkpoint revision, voice description, package versions, sample rate and SHA-256 hashes.
7. Validate duration, clipping, silence, decode and intelligibility proxies automatically. These checks cannot score warmth, acting or naturalness.
8. Require human listening on headphones and an iPhone before selecting a production voice. Record the reviewer decision separately; do not infer human approval from automated checks.
9. Keep voice selection independent of the animation render. Do not rerender the episode merely to test voices.

## Release gate

A candidate can advance only when (a) its code, checkpoint, voice assets and relevant dependencies have a documented commercial-use path, (b) both voices remain recognisably distinct and consistent over multiple lines, and (c) a human reviewer approves naturalness and intelligibility. No full 30–60 second episode or daily volume increase before that gate and the visual/lip-sync gate pass.
