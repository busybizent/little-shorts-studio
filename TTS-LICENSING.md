# TTS licensing and provenance gate

Last checked: 2026-12-16. This is a project checklist, not legal advice.

## Current Kokoro audition

- Upstream model: [hexgrad/Kokoro-82M](https://huggingface.co/hexgrad/Kokoro-82M)
- Model card declares Apache-2.0 for the model weights and welcomes commercial deployment.
- Upstream inference repository/code has its own notices; preserve them and audit dependencies separately.
- [Upstream VOICES.md](https://huggingface.co/hexgrad/Kokoro-82M/blob/main/VOICES.md) identifies voice names, training-data quality estimates and hashes. Those quality grades are not naturalness guarantees.
- The model card identifies CC-BY training-data contributions for some datasets. The current English voice table does not provide an explicit per-voice license field. Do not infer that a voice's individual training-data rights or every redistributed voice file are separately cleared merely from the model-weight license. Preserve the exact upstream model revision, voice hash and notices; confirm the relevant voice asset's terms before commercial release.

Current production IDs: Milo `af_heart`; Pip `am_michael`. Audition candidates are not approved automatically. Do not clone or imitate an identifiable real person.

## Piper as a comparison candidate

- Upstream project: [OHF-Voice/piper1-gpl](https://github.com/OHF-Voice/piper1-gpl)
- Engine code: GPL-3.0-or-later.
- Piper states it makes no independent license grant over voice models. Each voice's `MODEL_CARD` identifies the license associated with that voice's dataset; review the exact voice card and upstream training-data provenance before use.
- Do not treat a permissive engine license as clearance for every voice model. Avoid non-commercial voice models for this commercial-use target.

## Release checklist

For every candidate, record:
1. Engine repository, pinned release/commit and code license.
2. Exact model repository, revision/hash and weight license.
3. Exact voice ID, file hash, voice/model card and dataset license.
4. Required attribution, notices, share-alike or redistribution obligations.
5. A short same-script WAV audition and human approval for naturalness, clarity and character distinction.

No candidate becomes the production voice until both its sound and its complete licensing trail are reviewed. Automated synthesis success is not human voice approval.
