# IndicF5 checkpoint restored — decoder gate checkpoint

২ ডিসেম্বর ২০২৬। Resume base: `d1a35bec2a246fcf92ecb7ed16bffb050f41ecdd`। Branch শুধুই `feature/video-music-editing-studio`।

## প্রকৃত ফল

**RESTORE / AUTHENTICATED ACCESS / FULL SHA-256: PASS। Decoder: BLOCKED before reservation; forward ০/১।**

Owner private hidden-input authentication-এর পরে আগের download-only process সম্পন্ন হয়েছে। নতুন download submit বা duplicate request করা হয়নি। `download-attempt.json`-এ `COMPLETED_VERIFIED`; actual result ও pinned authenticated provider metadata উদ্ধার করা হয়েছে। Token chat, argv, Git বা token cache-এ রাখা হয়নি; cached token অনুপস্থিত যাচাই হয়েছে।

| বিষয় | যাচাইকৃত ফল |
|---|---|
| Official model | `ai4bharat/IndicF5` |
| Immutable revision | `fb652a96e508091045890dae5bb99fe511facbcf` |
| Artifact | `model.safetensors` |
| Actual bytes | **1,402,789,408** |
| Actual full-file SHA-256 | **`ba7f3671180fb7784e24bd1dafc96e729a38ce02e7f6d3877cdef32525a1865c`** |
| Persistent private path | `~/redpad-phase2-private-20261122/model-store/indicf5-fb652a96e508091045890dae5bb99fe511facbcf/model.safetensors` |
| File / directory mode | `0400` / `0700`; current user owned; regular file; no symlink; one hardlink |
| Home free space after restore | 268,713,984 bytes |
| Current boot | `2e9fdb21-112b-4893-a858-832bd56568ee`; verified existing kernel receipt-এর সঙ্গে মেলে |
| Current Studio source | `bd8b69946df792141f6641e72fd4900f238b393a08c06cf99501095a6d02916e`; recovery-তে actual digest মিলে |
| Exact runtime binding | Restore launch-এর full manifest validation PASS; পরে dependency/source mutation হয়নি |
| Forward | **০ used, ০ reserved, ১ remaining**; canonical reservation/completion অনুপস্থিত |

পূর্ণ SHA-256 restore process actual file থেকে হিসাব করেছে; এবার সেই সদ্য-সম্পন্ন receipt, exact runner hash ও current file metadata মিলিয়ে recovery করা হয়েছে। Historical 447-tensor verification-এর পুরোনো digest দিয়ে নতুন file authenticate করা হয়নি; একই full-hash pass-ও অকারণে আবার চালানো হয়নি। Checkpoint home-persistent storage-এ retained; Cloud Shell provider-এর retention/deletion policies প্রযোজ্য। Weights Git-এ নেই।

## Decoder কেন চালানো হয়নি

বিদ্যমান `blocked_gates` policy-তে recovered actual observations প্রয়োগ করে এখন মাত্র একটি blocking gate পাওয়া গেছে: **`COMPONENT_RIGHTS_NOT_CLEARED_FOR_THIS_EXECUTION`**। Checkpoint missing/integrity ও বর্তমান security continuity blocker সরেছে। `reserve_once` ডাকা হয়নি; কোনো decoder/controller/model loader বা trained forward চালানো হয়নি।

Exact checkpoint-এর embedded 83 trained Vocos tensors-এর provenance/license scope ও publisher-supported codec stack সম্পর্কে বিদ্যমান পৃথক rights gate এখনও cleared নয়। Mel-only reviewed Vocos code MIT ও Encodec-free হওয়া সেই weights-এর পৃথক provenance সিদ্ধান্ত নয়। এটি project evidence policy অনুযায়ী gate অপরিবর্তিত রাখা; সব ধরনের research আইনত নিষিদ্ধ—এমন সিদ্ধান্ত নয়।

- Official discussion [#34](https://huggingface.co/ai4bharat/IndicF5/discussions/34)-এ AI4Bharat প্রতিনিধি MIT/commercial intent বলেছেন। সেই বক্তব্য স্বীকার করা হয়েছে; উপেক্ষা করা হয়নি।
- [#43](https://huggingface.co/ai4bharat/IndicF5/discussions/43)-এর exact pretraining provenance প্রশ্নে নতুন publisher reply দেখা যায়নি।
- Authenticated official [#48](https://huggingface.co/ai4bharat/IndicF5/discussions/48) reload করে দেখা হয়েছে: original codec/preprocessing request আছে, publisher reply নেই। কোনো duplicate question/comment পাঠানো হয়নি।

Conditional owner forward authorization বহাল; download বা forward-এর একই অনুমতি আবার চাইতে হবে না। Rights evidence না বদলালে শুধু আরও owner approval দিয়ে mandatory gate PASS ধরা হবে না। Commercial production clearance পৃথকভাবে বন্ধ।

## বাস্তব checks ও বাকি কাজ

- Completed authenticated pinned metadata, actual size/full SHA ও download receipt recovery: PASS।
- Private ownership/modes, current file presence, unchanged boot/source, Bubblewrap presence: PASS।
- Existing policy evaluated with actual restored-file observations: rights blocker সঠিকভাবে retained; কোনো reservation নয়।
- Historical 447/447 test, 17 accepted startup profiles, kernel suite বা accepted regression tests পুনরাবৃত্তি: **০**। নতুন unit-suite run: **০**। এগুলো decoder quality evidence হিসেবে গণনা করা হয়নি।
- Tensor/model load, synthetic waveform, speech, GPU, paid API, deployment বা Phase 3: **কোনোটিই হয়নি**।

পরবর্তী ধাপ: exact embedded decoder component-rights evidence clear হলে canonical one-shot ledger, current boot/runtime ও retained payload integrity মিলিয়ে একই approved synthetic `[1,100,97]`, CPU FP32 diagnostic-এর bounded offline execution প্রস্তুত/চালাতে হবে। Secure decoder controller/strict 83-state loading ও actual waveform acceptance এখনও unperformed; model-free policy helper-কে runtime integration বলা হচ্ছে না। পূর্বের authorization 180s wall / 120s CPU / 4 GiB / সর্বোচ্চ ২ সেকেন্ড 24 kHz mono / zero retries অপরিবর্তিত।

১৭/১৮ model-free startup/binding অক্ষত। Native Wan-এর compliant secure CUDA host acceptance, IndicF5 actual trained decoder runtime ও component-rights, এবং প্রকল্পের পৃথক real-output/GPU/independent quality acceptance এখনও বাকি। Phase 2 সম্পূর্ণ নয়; Phase 3 শুরু হয়নি।

Evidence: `verification/phase2_f5_restore_20261202/actual_restore_result/`। Historical ledger `verification/phase2_decoder_20261202/call-ledger.json` unchanged।
