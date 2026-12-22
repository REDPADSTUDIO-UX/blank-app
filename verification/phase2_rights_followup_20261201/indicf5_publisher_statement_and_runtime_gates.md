# IndicF5 official commercial-use statement — Phase 2 evidence note

Checked: 2026-12-01. This is a documentation-only follow-up, **not** a model-load, security, GPU, trained decoder, or license sign-off.

## Newly located official statement

- Publisher discussion: https://huggingface.co/ai4bharat/IndicF5/discussions/34
- Topic: "Commercial Use Inquiry – IndicF5 License Clarification"
- AI4Bharat organization-tagged participant `safikhan` replied March 3: "The model is released in MIT license. So its completely open for commercial usage."
- The discussion was marked closed. This is affirmative publisher-side evidence of the **IndicF5 model's declared commercial-use intent**.
- The Hugging Face model card likewise displays `License: mit`: https://huggingface.co/ai4bharat/IndicF5

## What this does NOT establish

- It does not explicitly address every pretrained checkpoint's training provenance, upstream F5-TTS/Emilia noncommercial terms, or every third-party component's rights.
- In https://huggingface.co/ai4bharat/IndicF5/discussions/43 , a user specifically asked whether IndicF5 was trained from scratch or initialized from noncommercial F5-TTS checkpoints. **No publisher answer was visible at this review.**
- The exact codec/checkpoint route question remains tracked in https://huggingface.co/ai4bharat/IndicF5/discussions/48; no affirmative codec/provenance clearance is claimed here.
- Model-card permission requirements for reference voices remain independently applicable.
- Official commercial-use intent alone is **not** an authorization to download an as-yet-unapproved trained payload or to activate a production route.

## Previously verified technical baseline (unchanged)

- 17/18 model-free startup and secure binding PASS; IndicF5 **model-free candidate PASS**.
- IndicF5 pinned model: `ai4bharat/IndicF5@fb652a96e508091045890dae5bb99fe511facbcf/model.safetensors`
- Publisher pointer metadata: 1,402,789,408 bytes, SHA-256 `ba7f3671180fb7784e24bd1dafc96e729a38ce02e7f6d3877cdef32525a1865c`.
- 447 key/shape metadata comparisons previously matched; this is NOT proof of trained-value loading or waveform inference.
- Trained payload download, payload SHA verification, strict tensor loading, trained 24 kHz waveform, rights/provenance review, voice consent and independent listening review remain BLOCKED/PENDING.
- Native Wan secure CUDA host remains unavailable in previously inspected resources; LTX publisher **metadata** integrity is VERIFIED but no weights were downloaded.

## Deployment-safety verification (read-only)

Render connector `get_service` was used on 2026-12-01 for the three existing REDPAD services:
`srv-dbhfgfijnfac739sjpm0`, `srv-dbhf5vp42hec73ca7bag`, `srv-dbfiesvb9u1s73d2qblg`.
Each independently returned feature branch `feature/video-music-editing-studio`, `autoDeploy=no`, and `autoDeployTrigger=off`. No Render changes were requested.

## Next bounded actions

1. Secure authoritative provenance/component-specific clarification, ideally the publisher's response to #43 and #48, without duplicate posts.
2. Establish explicit owner permission for the exact trained checkpoint and intended bounded validation before obtaining weights.
3. Run exact payload digest, secure strict checkpoint loading, 24 kHz trained waveform tests and independent review only after rights, host, and authorization gates pass.
4. For Native Wan, require a demonstrated namespace-capable private CUDA host before any import attempt; do not repeat unchanged Kaggle/Colab failure cases.

**Acceptance verdict:** IndicF5 trained runtime BLOCKED; 17/18 model-free unchanged; full Phase 2 BLOCKED; Phase 3 unauthorized. No GPU execution, inference, checkpoint downloads, production activation, or paid resources in this follow-up.
