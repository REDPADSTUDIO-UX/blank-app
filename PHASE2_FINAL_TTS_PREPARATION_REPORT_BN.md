# Phase 2 — final Bengali TTS preparation ও external blocker checkpoint

৩ ডিসেম্বর ২০২৬। Resume base `d03d25925fb39afb33cba5f69a3a15227e95a83d`। Verified preparation commit `d375d9c5a28d3a9ec8dc3a0b8721ae4a5995d911`; branch শুধু `feature/video-music-editing-studio`।

**বাস্তব অগ্রগতি: ১৪টি নতুন CPU test PASS, exact-source weight-free Bengali text preflight PASS, নতুন boot-এর ১৬টি isolation check PASS। নতুন trained inference শূন্য। Phase 2 এখনও BLOCKED।**

## সম্পন্ন evidence অক্ষত

১৭/১৮ accepted model-free startup/binding, actual checkpoint full SHA, 447/447 trained tensor verification, 83/83 Vocos strict-load এবং একবারের synthetic CPU decoder PASS পুনরাবৃত্তি হয়নি। Decoder ledger **১/১ consumed, ০ remaining**; কোনো reservation reset বা অন্য call হয়নি। LTX authoritative checksum আগেই VERIFIED—আবার পরীক্ষা করা হয়নি। Persistent checkpoint-এর size/inode/mtime অপরিবর্তিত; weights আবার read/download/hash করা হয়নি।

## নতুন engineering

1. **Unknown-token loss আটকানো:** pinned F5 tokenizer unknown token-কে index 0/space করতে পারে। এখন actual publisher-processed token sequence-এর প্রতিটি token exact vocabulary-তে না থাকলে checkpoint load-এর আগে fail-closed। Duplicate vocab token-ও reject হয়, যাতে embedding indices বদলে না যায়।
2. **Bengali/consent trace:** original target, NFC target, original consent transcript, adapted punctuation, publisher ASCII separator এবং processed token IDs/hashes আলাদা রাখা হয়েছে। Bengali phonemizer তৈরি/দাবি করা হয়নি; exact `convert_char_to_pinyin` Bangla character path যাচাই করা হয়েছে।
3. **Actual transformations প্রকাশ:** original reference file অপরিবর্তিত থাকে; publisher code ভেতরে reference RMS 0.1-এ scale করতে ও output restore করতে পারে, এবং chunks crossfade করে। আগের “no loudness rewriting” বর্ণনা F5-এর ক্ষেত্রে অতিরিক্ত সাধারণ ছিল। এখন pinned RMS, crossfade, NFE, speed ও mel configuration receipt-এ স্পষ্ট।
4. **Technical QC ও handoff:** bounded PCM metrics—duration, peak, RMS/dBFS, DC, silence fraction, clipping rails ও SHA—যোগ হয়েছে। File size 2 MiB অতিক্রম করলে audio/hash read-এর আগেই reject হয়। Text/QC sidecar hash worker result-এ থাকে এবং supervisor original request/transcript/audio identity দিয়ে আবার যাচাই করে। Missing/tampered receipts বা মিথ্যা human/artistic approval fail হয়। Director, independent QC, Producer ও consent/revocation gates বহাল।

সংশ্লিষ্ট পরিবর্তন F5 branch-এ সীমিত। Indic-Speak-এর নিজস্ব inference workflow, agent registry, Dashboard ও অন্য model startup পুনর্নির্মাণ করা হয়নি। নতুন worker-source fingerprint পুরোনো runtime approval-কে পাশ কাটায় না; ভবিষ্যৎ launch-এ exact updated bundle approval/binding লাগবে। Production runtime approval database পরিবর্তন করা হয়নি।

## Genuine model-independent verification

Private exact-source sandbox-এ শুধু hash-reviewed `chunk_text` ও `convert_char_to_pinyin` functions extract হয়েছে; publisher model/package initializer, Torch/CFM/Vocos model বা trained checkpoint mount/import/load হয়নি।

| Check | প্রকৃত ফল |
|---|---|
| Exact pinned vocabulary | **2,545 entries** |
| Proposed Bengali utterance + proposed reference transcript | **1 batch, 111 known tokens, OOV 0** |
| Reference audio / consent event | **কিছুই ব্যবহার/রেকর্ড হয়নি**; duration কেবল planning scalar |
| Neural weights / inference / generated speech | **শূন্য** |
| New source/runtime closure | **135 public worker files; 29,964 runtime files; 79 distributions validated** |
| Final worker source SHA | `8fd7c7557b099c409d35ed82322f1da1734d90136657f480194bcd70d0c838d8` |

১৪টি distinct নতুন unit test = প্রথম ১০টি preparation/QC + ৩টি handoff + ১টি pre-read file bound। Subtests বা repeated validation-কে নতুন independent test হিসেবে যোগ করা হয়নি। Manual signal/metadata fixtures-কে generated speech বলা হয়নি।

Cloud Shell reconnect-এ actual boot বদলেছে: পুরোনো `2e9fdb21…` থেকে `7a54553b-745e-4630-aad1-bdff34609878`; `/usr/bin/bwrap` ছিল না। Existing verified official `.deb` cache থেকে offline restore হয়েছে—নতুন package download নয়। শুধু এই পরিবর্তিত boot-এর native/shared private-file, read-only input, namespace/network এবং lifecycle **১৬টি check PASS** হয়েছে। পুরোনো ১৭ startup বা regression suite আবার চালানো হয়নি। নতুন source delta-গুলোর exact runtime binding যাচাই হয়েছে; text preflight ও completed decoder rerun হয়নি।

## Commercial rights — এখনও BLOCKED

Official [#34](https://huggingface.co/ai4bharat/IndicF5/discussions/34)-এ AI4Bharat প্রতিনিধি MIT/commercial intent নিশ্চিত করেছেন। [#43](https://huggingface.co/ai4bharat/IndicF5/discussions/43) এবং authenticated [#48](https://huggingface.co/ai4bharat/IndicF5/discussions/48)-এ নতুন publisher reply দেখা যায়নি। Narrow decoder research assessment এবং commercial production clearance পৃথকই আছে।

অপরিহার্য স্পষ্টীকরণ: EMA model-এর scratch বনাম upstream NC initialization ও MIT grant-এর ভিত্তি; exact embedded 83 Vocos trained tensor-এর initialization/checkpoint lineage এবং commercial license scope। Operator-এর transitive binary/notice obligations ও actor/reference consent-ও আলাদা। Encodec absent; SNAC এই F5 route-এ import হয় না। Commercial follow-up-এর এক concise draft প্রস্তুত—**পাঠানো বা duplicate discussion তৈরি হয়নি**।

## এক-job genuine Bengali TTS proposal — এখনও অনুমোদিত/চালিত নয়

প্রস্তাবিত utterance: **“আজ বিকেলে আমরা নদীর ধারে যাব। তুমি সময়মতো এসো।”**

Exact current model, existing native CUDA FP32 route, seed 1234, NFE setting 32, speed 1, সর্বোচ্চ একটি TTS job/একটি generated chunk, 180s wall timeout, <=8s mono 24 kHz output acceptance, zero retries। এটি iterative full TTS job; exhausted one-forward decoder authorization পুনর্ব্যবহার নয়। Hardware fit পরিকল্পনা, actual measured GPU fit নয়।

Owner/actor-এর নিজস্ব ৪–৬ সেকেন্ড mono PCM16 24 kHz original recording, verbatim transcript ও existing `VoiceConsents` workflow-এ task/version/hash-bound human permission দরকার। কোনো recording এখন সরবরাহ করা নেই; publisher example speaker স্বয়ংক্রিয়ভাবে নেওয়া হবে না। নতুন job approval, সেই scope-এর EMA/TTS rights review, compatible secure CUDA host এবং runtime binding পূরণ না হলে inference চলবে না।

Listening-review template প্রস্তুত, কিন্তু genuine Bengali TTS audio/review packet নয়। Pronunciation, Bangladeshi accent, intelligibility, naturalness, emotion বা human/Producer approval **NOT TESTED / PENDING**। Token/header PASS দিয়ে artistic acceptance হয় না।

## Native Wan — external host blocker

বর্তমান secure Cloud Shell-এ NVIDIA device নেই। Authenticated GitHub runner page-এ **“There are no runners configured”**। Kaggle session stopped; original `2026-11-03` environment ও historical namespace denial অক্ষত। Colab home accessible হওয়াকে GPU/secure runtime ধরা হয়নি। পুরোনো Kaggle/Colab isolation probes আবার চালানো হয়নি। SageMaker ব্যবহার হয়নি।

বর্তমান HF docs free personal ZeroGPU hosting option দেখায়; এটি নিজে REDPAD-compliant private CUDA host-এর প্রমাণ নয়। Existing usable owned GPU resource পাওয়া যায়নি; নতুন Space তৈরি/paid upgrade বা namespace/CUDA binding test করা হয়নি। নতুন resource creation approval ও actual capability/locked-runtime verification ছাড়া সেটিকে PASS বলা হচ্ছে না। এটি সব free host চিরতরে অযোগ্য—এমন দাবি নয়।

Native Wan import-এর জন্য actual NVIDIA CUDA host, user/mount/PID/network namespaces, approved Bubblewrap/private-file boundary, exact publisher/CUDA ABI locks, read-only bindings ও bounded supervisor cleanup লাগবে। Import-only VRAM minimum এখনও measured নয়; video generation hardware requirement-এর সঙ্গে সেটি মেশানো হয়নি। কোনো CUDA import বা full Wan weight download করা হয়নি।

**Final Phase 2 verdict: BLOCKED; 17/18 baseline preserved।** এই session-এর CPU-safe fixes/preparation verified; Native Wan host acceptance, নতুন actual full TTS ও technical/listening/owner acceptance, এবং applicable commercial provenance এখনও বাকি। Phase 3 শুরু হয়নি। Main/Render/production data/YouTube পরিবর্তন, paid operation বা GPU purchase হয়নি।

Evidence/proposal: `verification/phase2_final_tts_20261203/`।
