# REDPAD AI Studio Phase 2 অবশিষ্ট বাধার যাচাই

১ ডিসেম্বর ২০২৬। শুরুতে remote feature HEAD ছিল `b831d78deba9caa6f36d1907d41e72763ef85b07`। Branch কেবল `feature/video-music-editing-studio`।

**LTX auxiliary-এর authoritative metadata integrity বাধা সমাধান হয়েছে। Model-free startup ও secure binding acceptance এখনও ১৭/১৮; পূর্ণ Phase 2 BLOCKED।** কোনো নতুন model load, inference, weight download বা GPU execution হয়নি।

## LTX access এবং SHA256

এই session-এ প্রথমে authenticated Hugging Face account `rb440`-তে LTX পেজ “Agree and Access” দেখিয়েছিল। মালিক নিজে access দেওয়ার পর repository ও exact pinned artifact page খুলেছে। Agent agreement গ্রহণ করেনি।

| ক্ষেত্র | যাচাইকৃত তথ্য |
|---|---|
| Repository | `Lightricks/LTX-2.5` |
| Revision | `49b093a39c19169a8a81721dcc541e07e945232f` |
| Path | `latent_upscale_models/ltx-2.5-latent-spatial-upscaler-x2-bf16-1.0.safetensors` |
| Payload size | `995778752` bytes |
| Authoritative SHA256 | `eb5a71fe4068ee87ccdb1c3aa635e547ca76bd2d30ae20ae889f2c325c0677e8` |
| Evidence | Authenticated pinned file view এবং একই revision-এর ১৩৪-byte Git-LFS pointer |

Xet storage hash-কে payload SHA256 হিসেবে নেওয়া হয়নি। [নির্দিষ্ট metadata](https://huggingface.co/Lightricks/LTX-2.5/blob/49b093a39c19169a8a81721dcc541e07e945232f/latent_upscale_models/ltx-2.5-latent-spatial-upscaler-x2-bf16-1.0.safetensors) এবং [pointer](https://huggingface.co/Lightricks/LTX-2.5/raw/49b093a39c19169a8a81721dcc541e07e945232f/latent_upscale_models/ltx-2.5-latent-spatial-upscaler-x2-bf16-1.0.safetensors)-এর tuple মিলে।

Existing `LTX_AUXILIARY` pin-এ verified digest যুক্ত হয়েছে; offline preparation-এর অচল checksum blocker সংশোধিত হয়েছে। Existing `verify_ltx_auxiliary` guard এখন এই exact size/digest চায়। Unknown digest, ভুল hash/size, অনুপস্থিত component এবং Xet hash substitution প্রত্যাখ্যানের পরীক্ষা পাস।

**Publisher metadata VERIFIED মানে actual downloaded payload VERIFIED নয়।** Payload নামানো বা hash করা হয়নি। Download ও Studio component/license approval flags এখনও false; complete approved installation receipt, exact source/runtime validation ও explicit launch authorization ছাড়া execution চলবে না। Repository access গ্রহণকে production component approval হিসেবে লেখা হয়নি।

## Native Wan

**BLOCKED।** Existing GitHub runner settings-এ “There are no runners configured”। Private Cloud Shell-এর একই boot-এ NVIDIA device নেই। Kaggle-এর authenticated private notebook stopped এবং Colab-এর signed-in recent notebook list accessible; এগুলো compliant secure CUDA host-এর প্রমাণ নয়। অপরিবর্তিত Colab/Kaggle isolation failures আবার চালানো হয়নি। কোনো নতুন provider account, VM বা paid resource তৈরি হয়নি। পরিদর্শিত অনুমোদিত resources-এ eligible host পাওয়া যায়নি; পৃথিবীতে এমন free host নেই—এমন দাবি করা হয়নি।

ন্যূনতম দরকার private Linux x86-64 host, approved standalone Python/source pins, কার্যকর user/mount/PID/network namespaces ও Bubblewrap, private-file denial, read-only source/dependency/ABI manifests, sanitized offline child, সীমিত writable output, allowed NVIDIA device nodes, উপযুক্ত driver এবং exact CUDA dependency lock। Supervisor timeout/cancel/controller-loss/descendant cleanup যাচাই করতে হবে। Existing CPU-only lock CUDA acceptance নয়। Import-only পরীক্ষায় full model weights দরকার নেই; measured minimum VRAM বা full inference hardware size এই কাজ থেকে নির্ধারিত হয়নি।

## IndicF5 trained runtime

**Model-free candidate PASS সংরক্ষিত; trained runtime BLOCKED।** Private workspace-এর completion ও binding receipts উদ্ধার হয়েছে। Boot ID `dffed6d4-599a-433b-97dd-77f3bc9fefe7` আগের receipt-এর সঙ্গে মিলে; security suite, source startup, dependency install বা ছয়টি historical test আবার চালানো হয়নি। Workspace-এ `model.safetensors` payload পাওয়া যায়নি।

Exact model revision `fb652a96e508091045890dae5bb99fe511facbcf`; metadata অনুযায়ী checkpoint `1402789408` bytes, SHA256 `ba7f3671180fb7784e24bd1dafc96e729a38ce02e7f6d3877cdef32525a1865c`। আগের ৪৪৭ key/shape match-এর মধ্যে ৩৬৪ EMA ও ৮৩ vocoder entry আছে। এগুলো tensor value loading বা trained waveform-এর প্রমাণ নয়।

Pinned README-তে MIT metadata ও reference-voice permission requirement আছে। MIT source-only `vocos==0.1.0+redpad.mel1` candidate-এর পুরোনো PASS বহাল; Encodec সক্রিয় করা হয়নি। Publisher discussion [#43](https://huggingface.co/ai4bharat/IndicF5/discussions/43)-এ pretrained-weight commercial provenance ও [#48](https://huggingface.co/ai4bharat/IndicF5/discussions/48)-এ exact codec/checkpoint route-এর publisher reply দেখা যায়নি। এটি model card-কে noncommercial ঘোষণা নয়; সম্পূর্ণ component/provenance clearance এখনও প্রতিষ্ঠিত হয়নি। নতুন message পাঠানো হয়নি।

Remaining gates: exact trained payload download/test authorization, payload SHA verification, strict learned-state loading, trained mel-to-waveform ও 24 kHz validation, reference consent এবং independent listening review। Source-only access-কে weight/inference authorization করা হয়নি।

## বর্তমান ১৮ profile

এই টেবিল model-free startup এবং secure binding-এর historical evidence বোঝায়। GPU kernel, inference বা professional artistic acceptance বোঝায় না। আগের accepted profile rows পরিবর্তন করা হয়নি।

| Profile | Model-free acceptance |
|---|---|
| qwen35_27 | PASS preserved |
| qwen35_moe | PASS preserved |
| qwen36_27 | PASS preserved |
| qwen35_9 | PASS preserved |
| gemma3_27 | PASS preserved |
| gemma3_12 | PASS preserved |
| flux2_klein4 | PASS preserved |
| z_image_turbo | PASS preserved |
| wan_animate2 | BLOCKED native CUDA import |
| wan_animate2_distilled | PASS preserved |
| wan22_5 | PASS preserved |
| ltx25 | PASS preserved |
| svd_xt | PASS preserved |
| indic_speak | PASS preserved |
| indicf5 | PASS model-free candidate preserved |
| indic_parler | PASS preserved |
| ace15 | PASS preserved |
| stable_audio_small | PASS preserved |

[Updated matrix](verification/phase2_blocker_resolution_20261201/18-profile-readiness.json)-এ আগের ১৮টি profile row অপরিবর্তিত; LTX metadata gate আলাদা continuation হিসেবে updated।

## নতুন পরীক্ষা এবং পূর্ণ acceptance

**৯টি distinct focused CPU unittest PASS; zero failures।** দুটি নতুন metadata/pointer test এবং affected LTX preparation, mocked worker API, wrong/missing metadata, no-weight-read ও owner-approval regression checks। Mocked API receipt-কে inference evidence ধরা হয়নি। [Actual log](verification/phase2_blocker_resolution_20261201/cpu-tests.log)। এছাড়া ১১টি evidence-consistency check পাস: ১৮ profile, অপরিবর্তিত ১৭ acceptance, pointer/pin, disabled approval, unique test count, same-boot receipt, no inference এবং deployment safety। [Validation receipt](verification/phase2_blocker_resolution_20261201/validation.json)।

| Mandatory layer | বর্তমান verdict |
|---|---|
| Model-free startup ও secure binding | ১৭/১৮; Native Wan বাকি |
| Source ও checkpoint integrity | Reviewed source receipts preserved; LTX auxiliary publisher metadata resolved; actual uninstalled payloads আলাদা gate |
| Licensing ও consent | Profile-specific gates preserved; IndicF5 trained stack/provenance ও reference consent অসম্পূর্ণ |
| GPU এবং CUDA kernel acceptance | Native Wan import ও অন্যান্য applicable exact-profile hardware tests বাকি |
| Real model inference | নতুন inference ০; historical research output production secure runtime acceptance নয় |
| Technical output QC | নতুন generated medium নেই; trained speech/video/music output acceptance তৈরি হয়নি |
| Independent creative evaluation ও Owner acceptance | এই session-এ সম্পাদিত নয়; আগের review status অপরিবর্তিত |

Original sign-off ও owner-handoff checklist অনুসরণ করা হয়েছে; ১৮/১৮ startup পেলেই পূর্ণ Phase 2 সম্পন্ন বলার নিয়ম করা হয়নি। পুরোনো source-bound runtime receipts preserved; নতুন Studio source hash হলে ভবিষ্যৎ launch-এর আগে existing source-digest validation ও প্রয়োজনীয় exact binding approval লাগবে। পুরোনো approval নতুন source-এ নকল করা হয়নি।

## মালিকের অবশিষ্ট প্রয়োজনীয় পদক্ষেপ

1. Native Wan-এর জন্য free বা ইতোমধ্যে অনুমোদিত private CUDA Linux host-এর access দিতে হবে, যেখানে উপরোক্ত namespaces ও security contract কার্যকর। এই রিপোর্ট GPU purchase বা paid cloud চায় না।
2. IndicF5-এর exact trained checkpoint ও mel-only stack-এর commercial provenance/component scope নিরসন করতে হবে; publisher confirmation বা সমমানের authoritative evidence প্রয়োজন। তারপর নির্দিষ্ট ১,৪০২,৭৮৯,৪০৮-byte payload ও bounded runtime validation-এর পৃথক অনুমোদন লাগবে।
3. LTX access আর বাধা নয়। ভবিষ্যতে weights লাগলে exact complete bundle, component/license review ও explicit download/runtime approval লাগবে; এখন কোনো checkpoint নামানো দরকার নেই।
4. বাস্তব output পাওয়ার পরে technical QC এবং independent Bengali creative/listening/viewing review করতে হবে।

Render-এর তিনটি existing service live read-only inspection-এ `autoDeploy=no`, trigger `off`। Main, Dashboard, ২১-agent registry, production data ও Render configuration পরিবর্তন হয়নি। GPU purchase অনুমোদিত হয়নি; **পূর্ণ Phase 2 BLOCKED এবং Phase 3 শুরু হয়নি।**

Resume: প্রথমে `verification/phase2_recovery_20261201/progress.json`-এর latest continuation পড়ুন। LTX access/pointer সংগ্রহ, সফল ১৭ profile, বর্তমান boot security, IndicF5 install/startup বা ছয়টি historical test আবার চালাবেন না। শুধু নতুন host/asset/rights-এর সত্যিকারের পরিবর্তিত gate থেকে এগোবেন।
