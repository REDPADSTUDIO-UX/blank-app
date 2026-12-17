# REDPAD AI Studio Phase 2 বর্তমান continuation

১ ডিসেম্বর ২০২৬। Verified starting remote checkpoint `af812f098933be6c33616a4cf0c3ecca8d28f753`; branch কেবল `feature/video-music-editing-studio`।

**১৭/১৮ model-free startup/binding PASS সংরক্ষিত। পূর্ণ Phase 2 BLOCKED।** এই session-এ প্রকৃত কাজ হলো interrupted private host পুনরুদ্ধার, নতুন boot-এর kernel isolation acceptance এবং retained source/runtime integrity পুনঃসংযোগ। LTX গবেষণা, accepted model startup ও পুরোনো suites পুনরায় চালানো হয়নি।

## সম্পন্ন প্রকৃত recovery

Cloud Shell প্রথমে “The connection to your Google Cloud Shell was lost” দেখায়। একবার স্বাভাবিক Reconnect-এর পরে নতুন VM আসে: boot `0aa39261-596a-4fdc-95bd-05af676f7a92`; আগের boot ছিল `dffed6d4-599a-433b-97dd-77f3bc9fefe7`। নতুন VM-এ Bubblewrap ছিল না। Official Ubuntu host package থেকে Bubblewrap 0.9.0 পুনরুদ্ধার করা হয়েছে; model runtime dependencies বা wheels পুনরায় install/download করা হয়নি। Unnecessary Cloud API credential grant প্রত্যাখ্যান করা হয়েছে।

পুনঃসংযোগে পুরোনো private directory, accepted receipts, exact source, Python runtimes ও wheel caches অক্ষত পাওয়া যায়। Existing reviewed restore/validation scripts-এর output directory শুধু নতুন boot-specific directory করা হয়েছে; পুরোনো logs বা receipts overwrite হয়নি।

**নতুন boot-এ দুই existing worker boundary PASS:** user/mount/PID/network namespace separation, private-file denial, read-only input/runtime/source, writable output boundary, host loopback denial, timeout, cancellation, controller-loss এবং descendant cleanup। Kernel log-এ ১৬টি PASS assertion line আছে; এগুলো ১৬টি নতুন model-profile test নয়।

**Cached binding PASS:** ২৯,৯৬৪ runtime file, ৭৯ distribution, ১৪ host ABI file ও ৯ selected source file exact hashes/locks-এর সঙ্গে মিলেছে। Gated source আবার import, model load বা inference করা হয়নি। Receipt-এর source digest retained private snapshot-এর; নতুন production source approval হিসেবে ব্যবহার করা যাবে না।

Home volume-এ 972,455,936 bytes খালি; host RAM 8,134,096 KiB এবং পর্যবেক্ষিত available RAM 6,423,256 KiB। Temporary volume-এ 10,648,584,192 bytes খালি। এগুলো CPU host measurements, GPU VRAM নয়। Home-এ 1,402,789,408-byte IndicF5 payload রাখার যথেষ্ট জায়গা নেই; caches মুছে জায়গা করা হয়নি।

[Raw safe receipts/logs](verification/phase2_continuation_20261201_0aa39261/safe-host-export.json.gz) JSON archive-এ শুধু host logs, নিজস্ব recovery scripts এবং lightweight receipts আছে। Gated model source, weights বা credentials নেই। Archive-এর Git blob SHA1 private host-এ স্বাধীনভাবে গণনা করে GitHub-returned SHA1-এর সঙ্গে মেলানো হয়েছে। [Digest summary](verification/phase2_continuation_20261201_0aa39261/new-host-summary.json)।

## Free secure GPU discovery

| Resource | প্রকৃত অবস্থা |
|---|---|
| Existing private Cloud Shell | পুনরুদ্ধারকৃত CPU host security PASS; NVIDIA device নেই |
| Kaggle | Signed-in private draft accessible, session stopped; original 2026-11-03 environment অপরিবর্তিত; পুরোনো failed probe চালানো হয়নি |
| Google Colab | Signed-in recent REDPAD notebooks accessible; eligible secure connected GPU প্রমাণিত নয়; failed probe চালানো হয়নি |
| GitHub | Connector/feature checkpoint accessible; পূর্বের no-self-hosted-runner evidence বহাল; নতুন runner তৈরি হয়নি |
| AWS Studio Lab | নতুন candidate-এর official site/login সত্যিই খোলা হয়েছে; signed out; নতুন customer registration বন্ধ; owner-এর পুরোনো account আছে কি না ও login-এর উত্তর PENDING |
| Hugging Face | Approved source/access evidence preserved; LTX pointer আবার সংগ্রহ করা হয়নি |
| Render | তিনটি existing service read-only inspection-এ autoDeploy=no, trigger=off; configuration বদলানো হয়নি |

AWS-এর official documentation অনুযায়ী existing Studio Lab users-এর GPU session সর্বোচ্চ চার ঘণ্টা/দিন হতে পারে; availability guaranteed নয়। এই published limit কোনো allocated GPU বা measured runtime নয়। Namespace/Bubblewrap compatibility **NOT TESTED**, কারণ authorized project access এখনও নেই। নতুন account, billable SageMaker Studio migration বা অন্য cloud resource তৈরি করা হয়নি। [Official source](https://docs.aws.amazon.com/sagemaker/latest/dg/studio-lab-overview.html)।

## Native Wan এবং IndicF5

**Native Wan BLOCKED:** eligible authorized private CUDA host পাওয়া যায়নি। CUDA/publisher import, model weights বা mocked source PASS তৈরি হয়নি। ভবিষ্যৎ host-এ আগে free allocation ও owner access, তারপর পূর্ণ namespaces/Bubblewrap/private-filesystem contract যাচাই করতে হবে। তার পরে exact CUDA dependency/ABI lock, pinned official import, supervisor lifecycle ও cleanup acceptance সম্ভব। CPU-only lock-কে CUDA lock বলা হয়নি।

**IndicF5 model-free PASS; trained acceptance BLOCKED:** checkpoint নেই এবং download authorization এখনও নেই। [সংরক্ষিত official commercial-use statement](verification/phase2_rights_followup_20261201/indicf5_publisher_statement_and_runtime_gates.md) অনুসারে model-এর MIT commercial-use intent ইতিবাচক। এটিকে সম্পূর্ণ provenance/codec clearance বলা হয়নি; #43/#48-এর outstanding questions বহাল। Publisher request duplicate করা হয়নি।

Exact `ai4bharat/IndicF5@fb652a96e508091045890dae5bb99fe511facbcf/model.safetensors`, 1,402,789,408 bytes, SHA256 `ba7f3671180fb7784e24bd1dafc96e729a38ce02e7f6d3877cdef32525a1865c`-এর download এবং private isolated CPU strict tensor-only compatibility পরীক্ষার জন্য নতুন, সীমিত owner approval চাওয়া হয়েছে। উত্তর না আসা অনুমোদন নয়। প্রস্তাবে speech generation, GPU/CUDA, reference voice, production activation বা অতিরিক্ত component download নেই। আনুমানিক ৪–৬ GB RAM estimate measured model peak নয়। [পূর্ণ request scope](verification/phase2_continuation_20261201_0aa39261/indicf5-approval-request.json)।

যদি পরে অনুমোদন ও legitimate authenticated download access পাওয়া যায়, dedicated private temporary directory ব্যবহার ও full SHA verification-এর পরে actual tensor compatibility দেখা সম্ভব। Commercial provenance, trained decoder waveform/24 kHz contract, consent, listening review ও production approval তখনও পৃথক gate। Encodec চালু করা হয়নি।

## ১৮ profile এবং পূর্ণ acceptance

| Profile | Model-free startup ও binding |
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
| indicf5 | PASS preserved |
| indic_parler | PASS preserved |
| ace15 | PASS preserved |
| stable_audio_small | PASS preserved |

Existing ২১-agent registry বা responsibilities পরিবর্তন হয়নি। আগের ছয়টি focused test, নয়টি LTX test ও এগারোটি evidence-consistency check **পুনরায় চালানো হয়নি**। নতুন unit test count **০**; এই session-এর নতুন evidence হলো material host change-এর security acceptance এবং cached file/ABI/source validation।

| Mandatory acceptance layer | ফল |
|---|---|
| Model-free startup/binding | ১৭/১৮; Native Wan বাকি |
| Source/checkpoint integrity | Retained source/runtime receipts restored; LTX publisher metadata আগেই VERIFIED; actual uninstalled weights আলাদা gate |
| Licensing/consent | Model commercial statement preserved; full component/provenance/reference gates অসম্পূর্ণ |
| GPU/CUDA | নতুন execution ০; Native Wan CUDA import এখনও BLOCKED |
| Real inference | নতুন call ০; historical outputs অক্ষত |
| Technical generated-output QC | নতুন generated artifact নেই; waveform/video/music acceptance দাবি নেই |
| Independent creative review/Owner acceptance | নতুন review হয়নি; PENDING gates বহাল |

## অবশিষ্ট owner actions এবং resume

1. পুরোনো AWS Studio Lab account থাকলে official login-এ নিজে authentication সম্পন্ন করে জানাবেন। Account না থাকলে এই provider-এ নতুন registration সম্ভব বলে ধরে নেওয়া যাবে না। অন্য অনুমোদিত secure CUDA host থাকলেও সেই exact access প্রয়োজন।
2. নির্দিষ্ট IndicF5 payload ও tensor-only CPU validation অনুমোদন বা স্থগিতের সিদ্ধান্ত দিন। এটি নতুন artifact authorization; source access-এর পূর্বানুমতি পুনরায় চাওয়া নয়।
3. Production/generative acceptance-এর আগে outstanding provenance/component rights এবং consented reference/independent review gate পূরণ করতে হবে।

Local execution workspace পরে unavailable হয়েছে; তার আগে private receipts-এর exact export উদ্ধার হয়েছিল। GitHub connector দিয়ে safe checkpoint সংরক্ষণ করা হয়েছে; failed local execution tool-কে model/host failure বলা হয়নি। নতুন checkpoint থেকে `verification/phase2_recovery_20261201/progress.json` পড়ে নতুন boot-specific receipts reuse করতে হবে। একই boot-এর host suite বা binding আবার submit করবেন না।

**Final verdict: Phase 2 BLOCKED; ১৭/১৮ model-free acceptance preserved; Phase 3 শুরু হয়নি।** Paid services, billing, GPU purchase, model downloads, production data, main, Render deployment/restart/migration বা YouTube publishing পরিবর্তন হয়নি।

## Interruption পরবর্তী উদ্ধার যাচাই

Remote checkpoint `3fb9cf0a0475ae5c67ec3376a17df71deb7e1c41`-এ আগের আটটি evidence/ledger file সংরক্ষণ সফল হয়েছিল। Local execution workspace ফিরে আসার পরে পূর্বে অসম্পূর্ণ archive decode ও transport verification সম্পন্ন হয়েছে। Archive SHA256, Git blob SHA1, uncompressed JSON SHA256, raw kernel log SHA256, raw host/binding boot identity, source digest এবং দুই worker-এর actual PASS record—সাতটি check মিলেছে। এটি saved evidence recovery; kernel/model tests আবার চালানো নয়।

Live Cloud Shell boot এখনও `0aa39261-596a-4fdc-95bd-05af676f7a92`; completed binding receipt একই boot-এর এবং `PASS_RESTORED_CURRENT_BINDING`। Trained IndicF5 payload এখনও অনুপস্থিত। একই boot-এর security suite, model-free startup, installation বা পুরোনো ৬/৯টি test এবং ১১টি consistency check resubmit করা হয়নি। AWS Studio Lab এখনও official sign-in form-এ; existing-account authentication ও specific trained-payload authorization PENDING। পুনরায় generic resume request-কে model download অনুমোদন ধরা হয়নি।

[Exact interruption recovery receipt](verification/phase2_continuation_20261201_0aa39261/interruption-resume-verification.json)। একই accepted baseline ও full Phase 2 BLOCKED verdict বহাল।

Owner follow-up: মালিক নিশ্চিত করেছেন SageMaker Studio Lab account নেই। নতুন registration বন্ধ থাকায় এই route এখন BLOCKED; আবার login চাইতে বা account তৈরি করতে হবে না। IndicF5-এর নির্দিষ্ট trained payload ও CPU tensor-only পরীক্ষার আলাদা অনুমোদন এখনও PENDING।
