# Phase 2 — owner reference recovery ও নিরাপদ TTS checkpoint

সংরক্ষণ: ১৫ ডিসেম্বর ২০২৬। আগের interrupted কাজের source checkpoint `163296f40ac9bb77056765d61c791a54c64f1fa6`; latest remote feature HEAD একই ছিল। এই report-এর containing feature commit পরবর্তী checkpoint। ৩ ডিসেম্বরের actual observations উদ্ধার করা হয়েছে; সেগুলোকে ১৫ ডিসেম্বরের live GPU/host verification বলা হয়নি।

**১৭/১৮ model-free startup/binding PASS অক্ষত। পূর্ণ Phase 2 BLOCKED; Phase 3 শুরু হয়নি। নতুন Bengali speech তৈরি হয়নি; TTS budget ০/১ এবং পুরোনো decoder budget ১/১ consumed।**

## Reference ও consent-এর প্রকৃত ফল

Attached WAV-এর actual header/payload: ২৮৮১০৪ bytes, PCM16, mono, ২৪ kHz, ১৪৪০০০ samples, ৬.০ seconds। PCM payload সম্পূর্ণ; rail clipping পাওয়া যায়নি। শেষ boundary পর্যন্ত signal আছে, trailing exact zero নেই। এই signal check দিয়ে শেষ শব্দের পূর্ণতা, intelligibility বা noise quality প্রমাণ হয় না। Verbatim reference transcript মালিক দিয়েছেন; independent transcription/listening সম্পন্ন হয়নি। Transcript-এর hash রাখা হয়েছে, ব্যক্তিগত transcript প্রকাশ করা হয়নি।

মালিকের শেষ উত্তর: শেষ কথা কাটা গেছে অথবা তিনি নিশ্চিত নন। তাই **এই reference REJECTED**। অডিও crop/pad/repair বা অন্যভাবে বদলানো হয়নি।

Existing `References`, `VoiceConsents`, `Engine` ও `SharedServices` দিয়ে outside-repository private local research store-এ actual task/reference/owner declaration ও task-scoped consent registration হয়েছিল। এটি self-declared ownership; biometric/legal authenticity certification বা artistic acceptance নয়। এরপর quality blocker অনুযায়ী existing References API-তে original reference v1 থেকে **v2 archived** হয়েছে। Original bytes অক্ষত; owner permission revoked বলা হয়নি। পুরোনো consent binding ও prepared request এখন stale এবং eligibility check FAIL করে। Registration helper repeat করে consent revival বা transcript replacement করে না।

Private Cloud Shell-এ audio upload **সম্পন্ন হয়নি**: official file-picker operation timed out; সফল upload বা persistent remote consent DB registration দাবি করা হয়নি। Private audio, transcript, consent document, database বা credentials Git-এ নেই। মূল M4A বর্তমান execution-এ inspect করা হয়নি; rejected WAV-কে সম্পূর্ণ ধরে inference করা যাবে না।

## সম্পন্ন engineering

1. `experiments/phase2_f5_owner_reference.py`: bounded original WAV/hash এবং exact proposal binding; strict human declaration; private storage; existing task/reference/consent/native-preparation APIs; repeat-safe recovery; revocation ও staleness enforcement। নতুন Casting বা inference engine নয়।
2. `native_voice_worker.py`: forward-এর আগে evaluated model, materialized trained parameters ও exact transient buffers, CUDA0 এবং FP32 parameters বাধ্যতামূলক। Meta/CPU/mixed-device/precision fallback reject করে। Diagnostic meta route-এর buffer বানানো বা silently materialize করা হয়নি।
3. New source-এর normal exact source/runtime/ABI rebind ভবিষ্যৎ launch-এর আগে লাগবে। এই code private GPU runtime-এ চালানো বা production approval DB-তে অনুমোদিত হয়নি। CPU fixture PASS দিয়ে GPU forward-ready দাবি করা হয়নি।

## পরীক্ষা ও উদ্ধার করা evidence

| ফল | প্রকৃতি |
|---|---|
| ৬ intake + ৪ forward guard tests PASS | আগের interrupted session-এর actual tool ফল উদ্ধার; আবার চালানো হয়নি; raw transient tool store হারিয়েছে বলে recovered observation হিসেবে চিহ্নিত |
| ১ নতুন archive/stale prepared-request test PASS | ১৫ ডিসেম্বর actual execution, exit0; কাটা reference দিয়ে consent/prepared request পুনর্ব্যবহার বন্ধ হওয়া যাচাই |
| মোট ১১ distinct নতুন CPU test ID | signal/transport/tensor metadata fixtures; trained model inference নয় |
| ১৬ host isolation/lifecycle checks PASS | ৩ ডিসেম্বর নতুন boot-এ cached official Bubblewrap restore-এর পর actual execution; historical private receipt/log hash উদ্ধার, আজকের current-boot approval নয় |

নতুন boot ছিল `7942c1dd-b62e-4a41-bfc0-99740d1e1854`; native/shared দুই boundary-তে private read/enumeration denial, read-only input, output boundary, network denial, timeout, cancellation, controller-loss cleanup ও synthetic launch boundary PASS। Model startup, weights বা forward হয়নি। Environment বদলেছিল বলেই সেই host check করা হয়েছিল। আগের accepted profiles, historical tensor/decoder checks বা unchanged failed host probes পুনরায় চালানো হয়নি।

[CPU receipt](verification/phase2_owner_voice_20261203/cpu-test-receipt.json) · [Archive test actual log](verification/phase2_owner_voice_20261203/archive-gate-test.log) · [Reference redacted evidence](verification/phase2_owner_voice_20261203/reference-intake-redacted.json) · [Recovered host observation](verification/phase2_owner_voice_20261203/private-host-recovered-observation.json)।

## CUDA, model ও acceptance

উদ্ধার করা browser observations: signed-in pinned IndicF5 source accessible; GitHub self-hosted runner ছিল না; Cloud Shell CPU-only; Kaggle একই original environment pin এবং পুরোনো namespace failure; Colab notebook-এ `Connect T4` ছিল, connected allocation-এর প্রমাণ নয়। কোনো নতুন model request, GPU allocation বা পুরোনো failed namespace probe জমা দেওয়া হয়নি। এই পুরোনো observations দিয়ে বর্তমান resource availability দাবি করা হচ্ছে না।

Native Wan **BLOCKED**: verified private CUDA host নেই। দরকার কার্যকর user/mount/PID/network namespaces, Bubblewrap, offline execution, read-only source/runtime/ABI binding, exact compatible NVIDIA driver/dependency lock এবং process-tree cleanup। Import-only acceptance-এর জন্য full Wan weights নামানো হয়নি।

IndicF5-এর আগের exact checkpoint digest, ৪৪৭ tensor audit, ৮৩ Vocos strict-load, এক synthetic decoder forward এবং ৩৬৪ EMA CPU strict-load PASS অক্ষত। Checkpoint পুনরায় download/hash করা হয়নি। Native full CUDA/forward, Bengali pronunciation, generated audio QC ও human listening এখনও NOT TESTED/PENDING। Research eligibility-এর existing scoped assessment বজায়; commercial EMA/Vocos provenance ও distribution clearance আলাদাভাবে BLOCKED। নতুন publisher reply বা commercial approval দাবি করা হয়নি।

LTX authoritative auxiliary metadata VERIFIED অক্ষত; actual complete bundle, GPU/video inference ও viewing acceptance আলাদা বাকি। [১৮-profile matrix](verification/phase2_owner_voice_20261203/18-profile-readiness.json) পূর্বের exact pins ও acceptance ফল সংরক্ষণ করে।

## Resume point

১. সম্পূর্ণ original recording দিয়ে reference quality ও verbatim transcript যাচাই করুন। নতুন bytes হলে নতুন immutable reference identity/consent লাগবে; archived rejected bytes বা stale prepared request revive করা যাবে না। Original M4A পাওয়া গেলে inspect করে পরবর্তী স্পষ্ট conversion/selection সিদ্ধান্ত নিন; silent conversion নয়।

২. Compliant private CUDA host ও exact current source/runtime/ABI/resource limits যাচাই হওয়ার পরই এক-job TTS reservation করা যাবে। Host না থাকলে inference/Native Wan acceptance BLOCKED থাকবে। নতুন general approval লাগবে না; original one-job scope বহাল।

৩. Actual output হলে technical audio QC এবং independent listening/owner review হবে। এখন কোনো generated speech বা artistic approval নেই।

Push-এর আগে তিন Render service-এর autoDeploy `no`, trigger `off`, preview generation `off` read-only যাচাই হয়েছে। Main, deployment, production data, Dashboard ও ২১-agent responsibilities বদলানো হয়নি। Private source/weights/voice প্রকাশ, paid service বা Phase 3 নেই।
