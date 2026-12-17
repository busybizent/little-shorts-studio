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
| Parler-TTS Mini v1.1 (0.9B) | Hugging Face model card states Apache-2.0. The model supports prompt-controlled pitch, rate, speaking style and named-speaker consistency. | The card lists MLS English, filtered LibriTTS-R and speaker-description data. Avoid named-speaker prompts; use generic synthetic character descriptions. Record the exact checkpoint, inference library and dataset/model-card URLs. | Best next expressive comparison candidate, but only short CPU-runner samples; do not assume quality or runtime suitability. |
| Piper | Current OHF-Voice engine is GPL-3.0-or-later. | Piper explicitly says voice rights come from each model's training data and trainer; inspect every MODEL_CARD and the full fine-tuning chain. Some voices are not suitable for commercial use. | Deprioritise until a specific voice has a clean commercial-use chain. |
| Community Kokoro CC0 voices | The n33kos/kokoro-voices repository declares CC0 for its collection; Kokoro itself remains separately licensed. | Check the selected voice file, author/provenance and sample. CC0 on a repository does not prove that an uploaded voice was created without imitating or recording an identifiable person. | Worth a controlled audition if provenance is clear. |

## Source records

- Kokoro model card: https://huggingface.co/hexgrad/Kokoro-82M
- Kokoro community voice collection and CC0 notice: https://github.com/n33kos/kokoro-voices
- Parler-TTS Mini v1.1 model card: https://huggingface.co/parler-tts/parler-tts-mini-v1.1
- Piper voice licensing guidance: https://github.com/OHF-Voice/piper1-gpl/blob/main/docs/LICENSING.md
- Piper commercial-use voice list: https://github.com/OHF-Voice/piper1-gpl/blob/main/docs/COMMERCIAL_USE.md

## Audition protocol

1. Generate the same short two-character exchange with Kokoro and Parler Mini v1.1. Keep each character's description fixed across all lines.
2. Milo description: youthful-sounding, curious, playful, bright, naturally conversational; no reference to a real person.
3. Pip description: friendly, energetic, mischievous, warm, naturally conversational; clearly distinct from Milo; no reference to a real person.
4. Use punctuation and sentence structure for natural pauses; avoid excessive exclamation marks and over-enunciation.
5. Save raw per-speaker WAVs, a mixed dialogue preview, model/checkpoint revision, voice description, package versions, sample rate and SHA-256 hashes.
6. Validate duration, clipping, silence, decode and intelligibility proxies automatically. These checks cannot score warmth, acting or naturalness.
7. Require human listening on headphones and an iPhone before selecting a production voice. Record the reviewer decision separately; automated success is not human approval.
8. Keep voice selection independent of the animation render. Do not rerender the episode merely to test voices.

## Release gate

A candidate can advance only when (a) its code, checkpoint, voice assets and relevant dependencies have a documented commercial-use path, (b) both voices remain recognisably distinct and consistent over multiple lines, and (c) a human reviewer approves naturalness and intelligibility. No full 30–60 second episode or daily volume increase before that gate and the visual/lip-sync gate pass.
