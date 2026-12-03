# REDPAD Phase 2 — research execution ও বাস্তব ফল

৩ ডিসেম্বর ২০২৬। শুরুতে remote feature HEAD `0056f658cd24f08d6a96294a26c4e274308fc486`; নতুন কাজ কেবল `feature/video-music-editing-studio`। এই রিপোর্টের containing feature commit পরবর্তী verified checkpoint।

**১৭/১৮ model-free startup/binding PASS preserved। পূর্ণ Phase 2 এখনও BLOCKED; Phase 3 শুরু হয়নি। এবার একটি নতুন বাস্তব trained EMA strict-load compatibility ধাপ সম্পন্ন হয়েছে; কোনো speech/video বা model forward হয়নি।**

## Research এবং commercial clearance পৃথক

Native installation policy-তে আগে থেকেই `approved_for_research` পৃথক; commercial-production approval গবেষণার স্বয়ংক্রিয় পূর্বশর্ত নয়। মালিকের বর্তমান scope-limited clarification অনুযায়ী নতুন [research rights assessment](verification/phase2_research_completion_20261203/research-rights-review.json) সংরক্ষিত। এটি mandatory security/consent gates সরায়নি।

নির্দিষ্ট official IndicF5 release ও AI4Bharat org representative-এর #34 MIT বক্তব্য, reviewed pinned source এবং exact mel-only runtime-এর ভিত্তিতে private noncommercial EMA load-only diagnostic ও consent-সাপেক্ষ এক-job TTS evaluation-এর scoped eligibility নথিভুক্ত করা হয়েছে। এটি publisher grant-এর ওপর নির্ভরতা; স্বতন্ত্রভাবে training lineage প্রমাণ করার দাবি নয়। কোনো পরিচিত NC Encodec component সক্রিয় হয়নি। কোম্পানির “research” বলাকে NC license-এর blanket exception ধরা হয়নি।

| সিদ্ধান্ত | অবস্থা |
|---|---|
| নির্দিষ্ট private research permission assessment | ELIGIBLE_SCOPED_PUBLISHER_MIT_RESEARCH |
| Actual Bengali TTS launch | BLOCKED — secure CUDA, প্রকৃত reference/consent ও measured resource-bound execution বাকি |
| Commercial production | BLOCKED — EMA/Vocos lineage ও applicable distribution obligations আলাদাভাবে নিষ্পত্তিযোগ্য |
| Independent listening / Owner artistic approval | PENDING; speech output নেই |

Official #43-এ নতুন publisher answer পাওয়া যায়নি; authenticated #48 reload-এ মূল প্রশ্ন ও আগের follow-up-ই আছে। Duplicate message পাঠানো হয়নি। Full TTS/commercial ব্যবহারের প্রশ্ন এবং decoder-only research-এর পুরোনো অনুমোদন গুলিয়ে ফেলা হয়নি।

## নতুন actual CPU compatibility execution

একই exact CFM/DiT constructor এখন native CUDA loader ও CPU compatibility test ভাগ করে। Production route-এর FP32/CUDA behavior, source/model pin, tokenizer ও strict wrapper mapping বদলায়নি।

| ধাপ | Genuine ফল |
|---|---|
| First load-only attempt | FAIL: ৪ GiB RLIMIT_AS-এর মধ্যে ১,৪০২,৭৮৯,৪০৮-byte safetensors mmap করা যায়নি। Supervisor 28.87s; exit1, child reaped। |
| Versioned manual correction | Shared constructor-এ meta storage, actual CPU FP32 trained state-এ strict `assign=True`; double allocation এড়ানো। একই limits, পুরোনো attempt অক্ষত, automatic retry নয়। |
| Corrected strict load | **PASS: ৩৬৪ EMA entries, missing0/unexpected0**, loaded vocoder0, forward0। |
| Resource receipt | Worker26.83s, supervisor28.97s, CPU21.96s, peakRSS724172KiB ≈707MiB, exit0, child reaped। |
| Boundary | Offline Bubblewrap; no NVIDIA devices; CPU build; wall180s, CPU120s, address-space4GiB, file2MiB। |
| Binding | Exact9 source files; runtime29964 files/79 distributions/14 ABI files; updated worker source digest `46b578ae4ed523c825298a908f6d5ac5b162caf07519b2fd5c1bc3eeba31f9ad`। |

**এই ফল forward-ready model acceptance নয়।** Diagnostic meta route-এ `mel_spec.dummy` ও `transformer.text_embed.freqs_cis` nonpersistent buffer দুটি meta-তেই আছে; result-এ `forward_runtime_ready=false`। Actual assigned trained CPU state ও strict key/shape compatibility যাচাই হয়েছে; waveform, pronunciation বা GPU execution নয়। Existing normal native constructor-কে এই meta diagnostic দিয়ে প্রতিস্থাপন করা হয়নি।

Jieba temporary-cache file limit, read-only joblib serial-mode ও absent ffmpeg warning raw logs-এ সংরক্ষিত; সেগুলো লুকিয়ে audio compatibility PASS লেখা হয়নি। এই load-only কাজে actual reference decoding বা speech generation হয়নি।

[Immutable failed attempt](verification/phase2_research_completion_20261203/attempt1/actual-result.json) · [Actual corrected result](verification/phase2_research_completion_20261203/attempt2/actual-result.json)। প্রথম attempt-এর exact public worker/controller source-ও সংরক্ষিত; কোনো gated publisher source বা weights Git-এ নেই।

## One-job TTS controller ও budget

`experiments/phase2_f5_tts_dispatch.py` existing `NativeExecution` queue/run-এর সঙ্গে durable one-job reservation যুক্ত করে; নতুন inference engine নয়। Canonical private research store, exact prompt/seed/model, scoped consent, actual verified preflight gates এবং selected CUDA devices ছাড়া queue হয় না। Failure/interruption-এর পরে reservation release বা automatic retry হয় না। Returned audio-র অতিরিক্ত proposal gate এক chunk, mono24kHz এবং সর্বোচ্চ8s চায়; দীর্ঘ/mocked output-কে crop বা PASS করা হয় না। Existing Director/QC/Producer acceptance অক্ষত।

এটি **CPU metadata/transport-tested adapter**; actual GPU end-to-end integration, current reference-bound one-chunk preflight এবং actual memory/time-limit enforcement evidence এখনও বাকি। `existing_secure_supervisor_limits_verified` অনুমান করে true করা হয়নি। এই adapter এখন TTS launch eligibility বা production activation দেয় না।

| Budget | Actual |
|---|---|
| পুরোনো synthetic decoder | **১/১ consumed; ০ remaining**, অপরিবর্তিত |
| এক-job Bengali TTS | **০/১ reserved/submitted; ১ remaining** |
| নতুন compatibility diagnostics | দুই versioned CPU load-only attempt; **কোনোটিই model forward নয়** |

মূল checkpoint download/hash, historical447-tensor auditor,83-vocoder strict-load/forward, successful17 model-free profiles, unchanged-host isolation suite বা failed Colab/Kaggle/HF namespace probes আবার চালানো হয়নি। Retained checkpoint inode/mtime/size আগের verified file-এর সঙ্গে মিলে। নতুন forward, audio/video output, human review বা professional quality score নেই।

## CPU checks

**১৩টি distinct CPU test ID PASS:** ১০টি নতুন, constructor পরিবর্তনে প্রভাবিত৩টি পুরোনো regression। V2 source/path বদলানোর পরে৪টি affected check আবার চালানো হয়েছে; সেগুলোকে৪টি নতুন test হিসেবে গণনা করা হয়নি। Consent confirmation-এর strict boolean guard পরিবর্তনের পরে একই test ID একবার recheck হয়েছে; সেটিও নতুন test নয়। Tests-এ fake transport/metadata রয়েছে; actual model inference নয়। [Receipts](verification/phase2_research_completion_20261203/focused-cpu-tests.json) · [Dispatch checks](verification/phase2_research_completion_20261203/dispatch-cpu-tests.json)।

## Native Wan, LTX ও ১৮-profile matrix

Native Wan **BLOCKED**। Existing signed-in Kaggle notebook stopped, একই original environment pin ও পুরোনো namespace denial; Colab signed-in home accessible, allocated compliant runtime-এর প্রমাণ নয়। পরিবর্তিত namespace capability পাওয়া যায়নি, তাই known failed probe বা CUDA import চালানো হয়নি। আগের HF private ZeroGPU denial/paused state সংরক্ষিত। Cloud Shell secure CPU host; NVIDIA device নেই। SageMaker বা paid resource ব্যবহার হয়নি।

দরকার private NVIDIA Linux host-এ কার্যকর user/mount/PID/network namespaces ও Bubblewrap, offline/read-only source/runtime/ABI binding, compatible exact CUDA lock/driver, allowed devices এবং supervisor cleanup। Full Wan weights import-only acceptance-এর জন্য দরকার নেই। কোনো inspected free resource-কে শুধু GPU badge দেখে eligible বলা হয়নি।

LTX authoritative auxiliary checksum VERIFIED preserved; নতুন metadata fetch বা weight download হয়নি। Complete approved bundle, actual payload checks, applicable rights, CUDA/ABI, genuine video ও viewing QC আলাদা gates। অন্য১৭টি accepted startup profile পুনরায় চালানো হয়নি। [Updated18-profile matrix](verification/phase2_research_completion_20261203/18-profile-readiness.json) প্রতিটি profile-এর exact pins, startup evidence ও remaining gates রাখে।

## পরবর্তী অপরিহার্য কাজ

1. প্রকৃত original৪–৬s mono PCM16/24kHz recording, verbatim transcript এবং existing task-scoped VoiceConsents দরকার। মালিক নিশ্চিত করেছেন এখনও জমা নেই। [Private reference জমার ফর্ম](verification/phase2_research_completion_20261203/REFERENCE_HANDOFF_BN.md) অনুযায়ী existing Producer workflow ব্যবহার করুন; public Git/HF বা Render production-এ recording পাঠাবেন না।
2. Compliant private CUDA host, exact current source/CUDA/resource binding পাওয়ার পরই one-job TTS preflight/reservation করা যাবে। গবেষণাকে commercial sign-off-এর জন্য অকারণে থামানো হবে না; actual license/consent/security/resource conditions অবশ্যই লাগবে।
3. Native Wan secure CUDA import-only ও অন্যান্য original mandatory GPU/output acceptance বাকি। Actual output হলে independent listening/viewing এবং owner approval হবে; এখন PENDING।

Browser source transfer timeout-এর পরে actual task/file state উদ্ধার করা হয়েছিল: প্রথম বড় setup command জমা পড়েনি। ছোট acknowledged chunks দিয়ে transfer সম্পন্ন হয়েছে; কোনো duplicate model call বা restore হয়নি। Current-boot security unchanged; এই task-এর নতুন source/runtime binding যাচাই হয়েছে, production approval DB বদলায়নি। আগের source-bound approval-কে নতুন source-এর approval বলা হয়নি; ভবিষ্যৎ launch-এর আগে স্বাভাবিক exact current-source rebinding লাগবে।

Main/production data/Dashboard/২১-agent responsibilities বদলায়নি। Render deployment/restart/config change, paid service, GPU purchase, public output, নতুন model download বা Phase3 নেই। **পূর্ণ Phase2 acceptance এখনও BLOCKED; startup count দিয়ে completion ঘোষণা করা হয়নি।**
