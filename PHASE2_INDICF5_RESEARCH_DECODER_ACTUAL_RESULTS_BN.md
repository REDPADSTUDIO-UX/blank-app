# IndicF5 — scoped research rights ও actual decoder ফল

২ ডিসেম্বর ২০২৬। Resume base `3473ed927f5a33bfbf05507bcf8e4811991388b2`; reviewed preparation checkpoint `1f35e7012d6a9b472c9a09d17e704fac9b0d9ae7`। Branch শুধু `feature/video-music-editing-studio`।

**একবারের অনুমোদিত synthetic decoder CPU test: PASS। Budget ১/১ ব্যবহৃত, ০ বাকি। Commercial production clearance: BLOCKED।**

## Rights review-তে কী সিদ্ধান্ত বদলেছে

আগের conservative research BLOCKED assessment এবার পৃথক scope-এ পুনর্মূল্যায়িত হয়েছে; পুরোনো evidence/report মুছে ফেলা হয়নি। Mandatory `blocked_gates` বা one-shot policy পরিবর্তন/বাইপাস করা হয়নি। শুধু MIT metadata ধরে সবকিছু cleared বলাও হয়নি।

এই একবারের noncommercial diagnostic-এর প্রমাণ যথেষ্ট বলে বিচার করার ভিত্তি:

1. Exact pinned IndicF5 model card-এ MIT publication এবং voice-consent restriction আছে। Official discussion [#34](https://huggingface.co/ai4bharat/IndicF5/discussions/34)-এ AI4Bharat প্রতিনিধি model release-এর MIT ও commercial intent সরাসরি নিশ্চিত করেছেন—metadata ছাড়াও publisher-এর বক্তব্য আছে। এখানে reliance সীমিত decoder evaluation-এর জন্য।
2. ব্যবহৃত ৮৩ vocoder tensor আলাদা অজ্ঞাত download নয়: এগুলো authenticated official `ai4bharat/IndicF5@fb652a96e508091045890dae5bb99fe511facbcf/model.safetensors` artifact-এর অংশ, যার actual full SHA পূর্বেই verified। Exact publication provenance প্রতিষ্ঠিত। আলাদা Charactr checkpoint-এর সঙ্গে byte equality বা সম্পূর্ণ upstream training lineage প্রতিষ্ঠিত—এমন দাবি করা হচ্ছে না।
3. Read-only pinned source inspection-এ `utils_infer.py` mel-vocoder হিসেবে `charactr/vocos-mel-24khz` উল্লেখ করে। Official [Vocos mel model card](https://huggingface.co/charactr/vocos-mel-24khz) synthetic mel decode দেখায় এবং MIT metadata প্রকাশ করে; prose-এর code-only license statement-কে একাই সব embedded weight-এর অধিকারের প্রমাণ ধরা হয়নি।
4. বাস্তবে ব্যবহৃত reviewed `vocos==0.1.0+redpad.mel1` fork-এ মূল Charactr MIT notice retained; Encodec code, dependency, loader বা weights নেই। Torch/torchaudio BSD, NumPy permissive notices এবং safetensors Apache package evidence reuse করা হয়েছে। No NC component activated; “research” বলেই কোনো NC component স্বয়ংক্রিয়ভাবে বৈধ ধরা হয়নি।
5. [#43](https://huggingface.co/ai4bharat/IndicF5/discussions/43)-এর প্রশ্ন মূল F5 model-এর commercial pretraining provenance নিয়ে; এই test-এ ৩৬৪ EMA tensor একটিও load হয়নি। [#48](https://huggingface.co/ai4bharat/IndicF5/discussions/48)-এর commercial codec/frontend প্রশ্নও unanswered আছে। এই unanswered commercial প্রশ্নগুলোকে সব পৃথক research operation-এর নিষেধাজ্ঞা হিসেবে গণনা করা হয়নি।

এটি scoped evidence assessment; complete training-data rights বা unrestricted commercial/legal guarantee নয়। Voice cloning, actual TTS, model/weights redistribution, production model promotion বা পরবর্তী কোনো forward-এর অনুমতি নয়। কোনো নতুন terms/license গ্রহণ বা duplicate publisher message পাঠানো হয়নি। Research evidence sufficient হওয়ায় follow-up পাঠিয়ে test আটকে রাখা হয়নি; বিদ্যমান commercial প্রশ্নগুলো বহাল।

## প্রকৃত execution

Existing private Cloud Shell-এর verified boot `2e9fdb21-112b-4893-a858-832bd56568ee` ও exact source/runtime binding ব্যবহার হয়েছে। Launch-এর আগে full per-model runtime manifest validation, authenticated restore receipt, unchanged checkpoint inode/mtime/size/private mode এবং original metadata digest যাচাই হয়েছে। Checkpoint আবার download বা hash করা হয়নি।

Existing Bubblewrap contract: unshared user/mount/PID/network namespaces, read-only runtime/inputs, output-only writable directory, dropped capabilities, no GPU devices, sanitized offline environment ও die-with-parent lifecycle। Kernel suite পুনরাবৃত্তি করা হয়নি। Worker actual network-namespace difference ও CPU-only Torch যাচাই করেছে। Pinned publisher `model.py` execute, remote-code loader বা external checkpoint loader ব্যবহার হয়নি।

Canonical private `f5-decoder-bounded-20261202/reservation.json` exclusive/fsynced reservation-এর পরে **একবারই** worker launch হয়েছে। Reservation immutable retained; completion ও forward-start receipts রয়েছে। কোনো retry নয়।

| যাচাই | Actual result |
|---|---|
| Trained state load | **৮৩/৮৩ embedded Vocos tensors, strict=True, CPU FP32** |
| EMA tensors loaded | **০** |
| Synthetic input | `[1,100,97]`, constant `-5.0` log-mel; কোনো voice/recording নয় |
| Forward count | **১/১**; বাকি **০** |
| Waveform | **24 kHz, mono, FP32, 24,576 samples = 1.024 seconds** |
| Finite / clipping | সব finite; unit range-এর বাইরে **০ sample** |
| Peak / RMS | `0.0003273712645750493` / `0.00008729584806133062` |
| Forward wall time | **1.0548 s** |
| Worker wall / CPU | **11.1981 s / 7.8757 s** |
| Supervisor wall | **12.2033 s**; approved limit 180 s |
| Worker / tree peak RSS | **377,556 / 381,108 KiB**; approved memory limit 4 GiB |
| Exit / cleanup | **exit 0, child reaped** |
| Wave file | **98,360 bytes**, original IEEE FLOAT32 samples; কোনো normalization/repair নয় |

Waveform SHA-256: `e6cd24335cd43d545a742bc4514c825accee72e7f375746af1499dfede37106f`। Actual header/fact/data lengths ও hash পৃথকভাবে parse করে যাচাই হয়েছে; দ্বিতীয় decoder forward হয়নি।

Private waveform retained at `~/redpad-phase2-private-20261122/f5-decoder-bounded-20261202/actual-decoder-output/synthetic-decoder.wav`, file mode `0400`; weights ও waveform Git-এ upload করা হয়নি। Checkpoint আগের persistent private location-এই অপরিবর্তিত।

## Software checks ও সীমা

**৪টি নতুন focused CPU unit test PASS**: research-vs-production scope, forbidden EMA/voice/extra-call/scope drift, stale checkpoint identity/permissions, symlink rejection। Subtests-কে আলাদা test হিসেবে গণনা করা হয়নি। এগুলো authored file fixtures; model output নয়। Historical 447-tensor benchmark, accepted startup/kernel/regression suites পুনরাবৃত্তি হয়নি। ছয়টি original actual receipt/log-এর SHA losslessly recovered file-এর সঙ্গে মিলে।

এই PASS প্রমাণ করে exact embedded decoder state নির্বাচিত MIT mel-only CPU runtime-এ strict-load ও bounded synthetic forward করতে পেরেছে। এটি পূর্ণ mel frontend equivalence, text-to-speech, pronunciation, emotion, actual voice quality, human listening বা commercial provenance-এর প্রমাণ নয়। Synthetic waveform খুব কম amplitude-এর; তাকে professional speech sample বলা হচ্ছে না। Independent human/creative review performed নয়।

**১৭/১৮ model-free startup/binding baseline অপরিবর্তিত।** Native Wan-এর compliant secure CUDA host acceptance বাকি। IndicF5 full trained EMA/TTS/reference-consent integration, applicable GPU/output tests, commercial provenance/component sign-off ও independent listening/artistic acceptance পৃথকভাবে বাকি। Production route activate হয়নি; Phase 2 সম্পূর্ণ নয়; Phase 3 শুরু হয়নি।

পরবর্তী কাজ: actual diagnostic evidence reuse করুন; এই authorization-এ আর forward নয়। ভবিষ্যৎ অন্য inference-এর জন্য তার নিজস্ব scope/rights/owner authorization প্রয়োজন। Main, Render, production systems, paid resources ও YouTube পরিবর্তন হয়নি।

Evidence: `verification/phase2_indicf5_research_rights_20261202/actual_decoder/`; current call ledger: `verification/phase2_decoder_20261202/call-ledger.json`; historical pre-forward ledger snapshot-ও retained।
