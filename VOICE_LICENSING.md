# Voice model and audio licensing notes

Last checked: 14 December 2026.

## Current audition engine

The audition workflow uses **Kokoro-82M** through the open-source `kokoro` Python package. The official Hugging Face model card declares the model weights under **Apache License 2.0** and links the upstream implementation and voice catalogue:

- Model card: https://huggingface.co/hexgrad/Kokoro-82M
- Voice catalogue and upstream quality notes: https://huggingface.co/hexgrad/Kokoro-82M/blob/main/VOICES.md
- Inference implementation: https://github.com/hexgrad/kokoro

The current candidates are `af_heart`, `af_bella`, `bf_emma`, `af_nicole`, `af_sarah`, `am_michael`, `am_fenrir`, `am_puck`, `bm_george`, and `af_kore`. They are included as audition candidates only; none is approved or selected automatically.

The upstream catalogue gives subjective quality/training-data grades, not a guarantee of commercial suitability or perceived naturalness. It lists (among others) `af_heart` as grade A, `af_bella` as A-, `bf_emma` as B-, and the selected male/alternate candidates mostly C or C+. Actual listening remains necessary.

## Attribution and dependency cautions

The upstream model card identifies CC BY 3.0 Koniwa and CC BY 4.0 SIWIS audio among the v1.0 training sources. Those acknowledgements and the upstream Apache notices should be retained when redistributing model files. The inference path installs eSpeak NG, which is GPL-3.0-or-later; this is a runtime dependency, not a reason to relicense generated video automatically, but its notices must be respected when redistributing the software/runtime.

The model's Apache declaration is useful evidence for the weights and published voice assets, but this repository does not make a legal determination about every underlying training-data right or the legal status of generated audio. Before commercial release, preserve model/version provenance and notices and obtain appropriate legal review if the rights position is material.

## Alternatives considered

- **Piper:** the engine is GPL-3.0-or-later, but the Piper project explicitly says it does not grant rights over voice models; each voice has its own model card and dataset licensing. Do not assume a voice is commercially cleared merely because Piper is open source. See https://github.com/OHF-Voice/piper1-gpl/blob/main/docs/LICENSING.md
- **Mimic 3:** its project is AGPL-3.0. Voice/model provenance and deployment obligations would need separate review. See https://github.com/MycroftAI/mimic3

No paid API, hosted TTS service, voice cloning, or billing change is used by this workflow.

## Audition limitations

Kokoro exposes a speed control in this pipeline but no direct emotion/prosody control. Punctuation and short phrase gaps can improve phrasing, but they do not create genuine character acting. The generated files must be auditioned by a human for warmth, articulation, pronunciation and distinction before selecting voices. A technically valid WAV is not evidence that it sounds natural.


## Additional Piper audition candidates (14 December 2026)

The repository now auditions the Kokoro candidates above against three local Piper samples. Piper is an independent engine; its current code is GPL-3.0-or-later and is installed only in the temporary public-runner environment.

The following voice names appear on the upstream Piper commercial-use list:

- `en_US-joe-medium`: CC0 dataset, fine-tuned from the CC0 `rdh` base.
- `en_US-mike-medium`: CC0 dataset, fine-tuned from the CC0 `rdh` base.
- `en_GB-alba-medium`: CC BY 4.0 dataset, fine-tuned from the CC BY 4.0 `hifi_tts_92` base. Attribution is required for the voice dataset and base dataset.

Official references:
- Piper engine and voice licensing: https://github.com/OHF-Voice/piper1-gpl/blob/main/docs/LICENSING.md
- Piper commercial-use voice list and attribution conditions: https://github.com/OHF-Voice/piper1-gpl/blob/main/docs/COMMERCIAL_USE.md
- Piper CLI: https://github.com/OHF-Voice/piper1-gpl/blob/main/docs/CLI.md

Important: Piper's own documentation warns that model copies downloaded before the late-2026 retraining may retain older, less permissive training chains even when the filename is unchanged. The audition workflow downloads current models and includes each exact `MODEL_CARD` in its artifact. Check those cards before approving any voice; do not ship a model without its card and required attribution.

The audition does not select a voice automatically. Human listening is required. The Piper candidates are being evaluated for voice distinction and intelligibility, not presumed to sound more expressive than Kokoro.
