# REDPAD Phase 2 — বাস্তব execution ফল

৩ ডিসেম্বর ২০২৬। Source checkpoint `c6956e31e2bbec2a729375263bd7d7e0591ea375`। কেবল `feature/video-music-editing-studio`। এই রিপোর্টের containing feature commit নতুন checkpoint; remote verification শেষে কথোপকথনে exact SHA দেওয়া হবে।

**পূর্ণ Phase 2 BLOCKED। ১৭/১৮ model-free startup/binding PASS সংরক্ষিত; এগুলো পুনরায় চালানো হয়নি। নতুন speech/video inference হয়নি। Phase 3 শুরু হয়নি।**

## এবার প্রকৃত কাজ

- বিদ্যমান Chrome ও Cloud Shell পুনঃসংযোগ করে actual file identity এবং পূর্বের completion উদ্ধার হয়েছে। Boot `7a54553b-745e-4630-aad1-bdff34609878` অপরিবর্তিত; তাই আগের ১৬টি security check পুনরায় চালানো হয়নি। Checkpoint ১,৪০২,৭৮৯,৪০৮ bytes, inode/mtime পূর্বের verified receipt-এর সঙ্গে মিলে। আবার download/hash/447-tensor test করা হয়নি।
- নতুন, **private, ZeroGPU Free** HF Space তৈরি করে একবার model-free namespace preflight সত্যিই চলেছে। ফল: exit 1, `unshare: unshare failed: Operation not permitted`। Bubblewrap-ও absent। CUDA request, model import, weights/private source upload বা generated media হয়নি। এই host অযোগ্য বলে **pause** করা হয়েছে; ব্যর্থ Colab/Kaggle probe পুনরাবৃত্তি হয়নি।
- ZeroGPU platform অতিরিক্তভাবে `No @spaces.GPU function detected during startup` দেখিয়েছে: এই CPU-only preflight ইচ্ছাকৃতভাবে কোনো GPU function চালায়নি। এর আগে পাওয়া namespace denial-ই REDPAD host gate বন্ধ রাখে। GPU allocation বা device পরীক্ষা সম্পন্ন দাবি করা হচ্ছে না।
- IndicF5-এর বিদ্যমান [#48 আলোচনায় একটি নির্দিষ্ট follow-up পাঠানো ও দেখা হয়েছে](https://huggingface.co/ai4bharat/IndicF5/discussions/48#6b1121f1b884cd8b0292318f)। ৪৪৭/৮৩/এক synthetic decode-এর নতুন তথ্য দিয়ে exact Vocos lineage ও MIT scope চাওয়া হয়েছে; পুরোনো BigVGAN/layout প্রশ্ন পুনরায় করা হয়নি। কোনো gated source, ব্যক্তিগত অডিও বা credentials প্রকাশ করা হয়নি।
- নতুন এক-job TTS authorization পুরোনো proposal-এর exact SHA-তে বাঁধা হয়েছে। Private canonical directory-তে authorization retained; কোনো reservation আগে ছিল না, নতুনও নেওয়া হয়নি। পুরোনো decoder ledger অক্ষত।
- নতুন model-free reservation helper scope drift, missing gate, interrupted retry এবং concurrent double reservation আটকায়। **৭টি নতুন distinct CPU unittest PASS**, failure/skip ০। এটি inference runner বা production integration নয়; existing worker/sandbox/consent/QC architecture বদলায়নি।
- Central recovery progress-এ current continuation pointer যোগ করা হয়েছে, যাতে পুরোনো Dec1 authorization/host status পড়ে আবার download বা test না হয়। পুরোনো evidence রাখা হয়েছে। Current ১৮-profile gate matrix-এ obsolete LTX checksum blocker ও পুরোনো TTS authorization status সংশোধন করা হয়েছে।

Evidence: [host result](verification/phase2_completion_20261203/hf-private-host-result.json), [private recovery](verification/phase2_completion_20261203/private-recovery-receipt.json), [authorization retention](verification/phase2_completion_20261203/private-tts-authorization-receipt.json), [CPU checks](verification/phase2_completion_20261203/new-cpu-tests.json), [TTS ledger](verification/phase2_completion_20261203/tts-call-ledger.json)।

## ১৮টি profile

এখানে PASS কেবল আগের actual model-free startup/binding receipt; trained model, GPU kernel, output quality বা commercial production PASS নয়। নতুন complete-bundle/GPU acceptance কোনো row-তে বানানো হয়নি।

| Profile | Model-free startup/binding | বাকি applicable acceptance |
|---|---|---|
| qwen35_27 | PASS preserved | Exact complete weights, CUDA/precision/memory, bounded output/QC/review |
| qwen35_moe | PASS preserved | Exact FP8 recipe/kernel, SM≥8.9, no-dequantization, grouped dispatch, assets/output |
| qwen36_27 | PASS preserved | Exact complete weights, CUDA/precision/memory, output/QC/review |
| qwen35_9 | PASS preserved | Exact NF4 route/bundle ও GPU/output; historical Story GGUF সমতুল্য নয় |
| gemma3_27 | PASS preserved | Applicable Gemma terms, exact bundle/runtime/GPU/output/review |
| gemma3_12 | PASS preserved | Applicable Gemma terms, exact bundle/runtime/GPU/output/review |
| flux2_klein4 | PASS preserved | Exact 4B bundle/GPU, actual image technical/viewing QC |
| z_image_turbo | PASS preserved | Exact bundle/GPU, actual image technical/viewing QC |
| wan_animate2 | **BLOCKED** | Eligible private CUDA host, exact CUDA lock/ABI, pinned native import ও full secure lifecycle |
| wan_animate2_distilled | PASS preserved | Processor/components contract, complete assets/GPU/video acceptance |
| wan22_5 | PASS preserved | Complete assets, CUDA, genuine video and viewing QC |
| ltx25 | PASS preserved | Complete approved bundle, payload hashes, component license, CUDA/media/review |
| svd_xt | PASS preserved | Applicable model rights, full assets/GPU/video QC |
| indic_speak | PASS preserved | Exact CUDA lock, trained model/SNAC/Vocos rights/assets, consent, speech/listening |
| indicf5 | PASS preserved | Full EMA/TTS-scope rights, compatible CUDA route, consented reference, actual speech/listening |
| indic_parler | PASS preserved | Complete assets, authorized voice/runtime, actual speech/listening |
| ace15 | PASS preserved | Exact CUDA12.8 bundle, actual music/SFX and listening QC |
| stable_audio_small | PASS preserved | Exact component/model rights/assets, CUDA/audio and listening QC |

[Current detailed matrix](verification/phase2_completion_20261203/18-profile-current-gates.json) পৃথক source/model/hardware/quality gates সংরক্ষণ করে। Inherited VRAM/RAM সংখ্যা unmeasured generation planning values; import-only minimum বা GPU purchase recommendation নয়।

## IndicF5 rights, budget এবং বাস্তব TTS

Official #34-এ publisher MIT/commercial intent বলেছেন। #43-এ exact EMA initialization/provenance এবং #48-এ exact embedded Vocos lineage/scope এখনও নিরসিত নয়। গবেষণার অনুমতি, এই নতুন full EMA TTS scope, এবং commercial production clearance পৃথক। আগের synthetic-only rights decision বিস্তৃত করা হয়নি। Encodec সক্রিয় হয়নি। LGPL/transitive audio-library notices ও distribution obligations-ও commercial delivery-এর আগে পর্যালোচ্য।

| Gate | ফল |
|---|---|
| Exact payload SHA ও 447 tensor verification | পূর্বের PASS preserved |
| 83 Vocos strict-load ও synthetic waveform | পূর্বের PASS preserved; speech নয় |
| পুরোনো decoder forward | **১/১ consumed, ০ remaining** |
| নতুন এক-job Bengali TTS owner authorization | **Conditional APPROVED** |
| নতুন TTS budget | **০/১ reserved/submitted, ১ remaining** |
| Exact selected full EMA trained strict-load | NOT TESTED |
| Actual compatible secure CUDA host | BLOCKED |
| Actual task-scoped consented reference | OWNER CONFIRMED NOT SUBMITTED; inspected research directories-এও প্রকৃত reference নেই |
| Genuine Bengali speech / listening acceptance | NOT TESTED / PENDING |
| Commercial production / Phase 3 | CLOSED |

বিদ্যমান target: “আজ বিকেলে আমরা নদীর ধারে যাব। তুমি সময়মতো এসো।” Settings অপরিবর্তিত: selected CUDA FP32 route, seed1234, NFE32, speed1, CFG2, sway−1, wall180s, এক generated chunk, acceptance সর্বোচ্চ8s mono24kHz। একটি job মানে sampler+decoder; পুরোনো one-forward budget নয়।

Reference লাগলে মূল mono PCM16 24kHz WAV, ৪–৬s, verbatim transcript; existing private workflow-তে actor/audio/document/task/revision/transcript-hash-bound human consent দিতে হবে। শুধু “সব অনুমতি দিলাম” actor consent নয়। Publisher demo voice ব্যবহার হয়নি। Full EMA/TTS rights, actual reference, token/chunk/duration এবং current secure CUDA receipts না পাওয়া পর্যন্ত reserve/launch করা যাবে না।

## LTX

Authoritative auxiliary tuple পূর্বেই VERIFIED: revision `49b093a39c19169a8a81721dcc541e07e945232f`, spatial upscaler path, 995,778,752 bytes, SHA `eb5a71fe4068ee87ccdb1c3aa635e547ca76bd2d30ae20ae889f2c325c0677e8`। Pointer বা hash পুনরায় আনা হয়নি। এই metadata complete downloaded payload/bundle, commercial rights, CUDA execution বা genuine video acceptance নয়। Eligible CUDA host অনুপস্থিত থাকায় অপ্রয়োজনীয় বড় bundle নামানো হয়নি।

## যে external dependency সত্যিই বাকি

1. Private Linux x86-64 NVIDIA host: কার্যকর user/mount/PID/network namespaces + Bubblewrap, private-file denial, offline child, exact read-only source/dependency/ABI binding, allowed device nodes, bounded outputs, timeout/cancel/controller-loss/descendant cleanup। Exact driver/CUDA lock দরকার; CPU lock যথেষ্ট নয়। Native Wan import-only-তে full weights দরকার নেই। Measured minimum import VRAM অজানা। পরীক্ষা করা free resources-এ host পাওয়া যায়নি; সব free provider অযোগ্য—এমন দাবি নয়।
2. Exact EMA/Vocos full-TTS/commercial scope-এর authoritative provenance/rights evidence। একমাত্র নতুন follow-up ইতোমধ্যে পাঠানো; উত্তর না আসা পর্যন্ত duplicate পাঠাবেন না।
3. মালিক নিশ্চিত করেছেন reference/consent এখনও জমা নেই। Existing private reference workflow-এ মূল recording এবং প্রকৃত scoped voice consent দরকার। Actual output হলে independent Bangladeshi Bengali listening, image/video viewing ও owner acceptance লাগবে; কেউ review করেছেন বলে লেখা হয়নি।
4. অন্যান্য profile-এর exact assets/license/runtime/hardware/output gates উপরের matrix অনুসারে; একটি startup সংখ্যা দিয়ে পূর্ণ acceptance প্রতিস্থাপন করা যাবে না।

## নিরাপত্তা ও resume

Render-এর তিন service read-only যাচাইয়ে autoDeploy=no, trigger=off, previews=off। কোনো deployment/restart/config/database/media/main পরিবর্তন নেই। Paid resource, billing, SageMaker, GPU purchase, new model download/inference বা production activation নেই। Free private HF diagnostic Space pause করা আছে।

Resume: প্রথমে remote feature HEAD ও `verification/phase2_completion_20261203/progress.json` পড়ুন। নতুন HF failed namespace probe বা পুরোনো accepted tests/decoder/hash আবার চালাবেন না। Publisher reply, consented reference বা সত্যিই পরিবর্তিত eligible CUDA host পেলে সংশ্লিষ্ট missing gate থেকে এগোবেন। Production runtime launch approval ও human gates অক্ষত। **পূর্ণ Phase 2 এখনও BLOCKED; Phase 3 নিষিদ্ধ।**
