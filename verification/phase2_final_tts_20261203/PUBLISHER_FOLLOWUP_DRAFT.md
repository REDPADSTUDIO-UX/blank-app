# Draft only — existing IndicF5 discussion #48

Status: PREPARED, NOT POSTED. Do not create a duplicate discussion or infer a reply.

Destination: https://huggingface.co/ai4bharat/IndicF5/discussions/48

Thank you; a short update and narrower remaining question. For the exact
`fb652a96e508091045890dae5bb99fe511facbcf/model.safetensors` artifact
(SHA-256 `ba7f3671180fb7784e24bd1dafc96e729a38ce02e7f6d3877cdef32525a1865c`),
we verified 447 tensor entries and strictly loaded its 83 embedded Vocos entries
with a reviewed MIT mel-only Vocos implementation excluding Encodec. One isolated
noncommercial synthetic-mel CPU decode passed; no speech/reference voice was used
and commercial production remains disabled.

Could you identify the upstream initialization/training checkpoint and license
scope of those embedded Vocos weights, and confirm whether your MIT model grant
in #34 covers that exact embedded state for commercial self-hosted use? The
separate EMA/F5 pretraining question in #43 also remains relevant for full TTS.
We are preserving the original mel route, not requesting another BigVGAN
substitution or asking again about the already verified state layout. Thank you.
