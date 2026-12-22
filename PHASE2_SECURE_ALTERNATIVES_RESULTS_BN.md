# Phase 2 — alternative isolation-এর প্রকৃত feasibility ফল

১৫ ডিসেম্বর ২০২৬। Source checkpoint `21da63e35699dc735f9068c70cebbe91aade18da`; latest remote feature HEAD একই ছিল। পুরোনো১৭/১৮ model-free PASS,২১-agent registry, model choices, tensor/decoder/CPU receipts ও১২টি প্রকৃত historical text sample অক্ষত। **Phase2 BLOCKED; Phase3 শুরু হয়নি।**

## নতুন actual execution

`experiments/phase2_isolation_feature_query.py` একটি model-free, read-only inspector। শুধুমাত্র Landlock VERSION ও seccomp GET_ACTION_AVAIL query করে; কোনো ruleset/filter/backend install করে না। UAPI header-এর syscall number আগে মেলে, disposable child-এ১৫s timeout, এবং আগে/পরের process security metadata রাখে। Unsupported platform/argument থেকে arbitrary syscall বা policy চালানোর ব্যবস্থা নেই। এটি approved worker-এর নতুন backend নয়।

| Host / পরীক্ষা | Genuine ফল |
|---|---|
| Codex Work CPU host | Linux6.18.64; Landlock query `-1/ENOSYS`; seccomp action query0। KVM/FUSE নেই। Security metadata অপরিবর্তিত। |
| Existing Colab T4 VM | Linux6.6.159+; Landlock query `-1/ENOSYS`; seccomp action query0। FUSE আছে, KVM নেই। Sanitized query PATH-এ runsc/Docker/Podman/NVIDIA toolkit পাওয়া যায়নি; host-wide absence প্রমাণ নয়। Open NVIDIA driver580.82.07। |
| Negative CLI control | `--install-filter` প্রত্যাখ্যাত, exit1; query child-ও শুরু হয়নি। |

**ENOSYS-এর নির্দিষ্ট কারণ kernel configuration না provider filtering—প্রমাণিত নয়।** Positive seccomp action query দিয়ে filter installation permission, filesystem/network isolation বা sandbox equivalence PASS বলা হয়নি। দুই host-এ security metadata অপরিবর্তিত; কোনো security control বসানো/শিথিল করা হয়নি। পুরোনো ব্যর্থ namespace probe,১৬টি ইতিমধ্যে সফল current-boot check বা model test পুনরায় চালানো হয়নি। [Colab receipt](verification/phase2_secure_alternatives_20261215/colab-feature-query.json), [Work observation](verification/phase2_secure_alternatives_20261215/work-host-feature-query-observation.json), [negative control](verification/phase2_secure_alternatives_20261215/negative-argument-control.json)।

## Pinned gVisor-এর compatibility audit

Official release `release-20261207.4` resolve করে immutable source commit `45c1d7d9be43d6c6f93656c5abe3b507d6073f59` পড়া হয়েছে। License/source hashes ও publisher archive metadata সংরক্ষিত; কোনো binary download/install/execute হয়নি। Current documentation আর pinned source এক ধরে নেওয়া হয়নি।

এই pinned source-এ Bubblewrap personality আছে, কিন্তু REDPAD-এর command-এর required `--dev-bind` ও `--remount-ro` পাওয়া যায়নি। `--die-with-parent` parser-এ no-op; normal cleanup controller-SIGKILL cleanup নিশ্চিত করে না। Colab580.82.07-এর exact entry pinned nvproxy table-এ নেই। অন্য ABI জোর করে নির্বাচন, flags বাদ দেওয়া বা symlink দিয়ে `/usr/bin/bwrap` প্রতিস্থাপন করা হয়নি। অন্য/future gVisor release-ও অবশ্যই ব্যর্থ হবে—এমন দাবি নেই।

**সরাসরি replacement BLOCKED।** কোনো alternate backend-এর implementation অনুমোদিত বা পরীক্ষিত নয়। [Exact source/flag/driver audit](verification/phase2_secure_alternatives_20261215/gvisor-pinned-source-audit.json), [reviewed archive metadata, NOT payload verification](verification/phase2_secure_alternatives_20261215/gvisor-reviewed-artifact-metadata.json)।

## Equivalent architecture-এর গ্রহণযোগ্যতা

Landlock-only বর্তমান query দিয়ে ব্যবহারযোগ্য নয়; seccomp-only পূর্ণ sandbox নয়। Rootless Docker/Podman-ও নিজে private-file, offline network ও cleanup contract প্রমাণ করে না। Colab-এ KVM নেই; অতিরিক্ত software VM/GPU proxy-কে approved CUDA isolation ধরা হয়নি।

[Equivalence acceptance contract](verification/phase2_secure_alternatives_20261215/equivalence-acceptance-contract.json)-এ অপরিবর্তিত guarantees রাখা হয়েছে: private-file/proc/FD denial; exact read-only source/runtime/checkpoint/ABI; confined writes; TCP/UDP/IPv6/host-loopback/UNIX-socket isolation; cross-process denial; clean environment/FDs; exact GPU driver/device allowlist; resource limits; detached descendant ও controller-loss cleanup; durable budget/consent/QC/provenance। Positive feature query বা vendor documentation এই gates পূরণ করে না।

আপনার বর্তমান নির্দেশ অনুযায়ী security implementation/architecture পরিবর্তনের **আগে আলাদা approval প্রয়োজন**। কোনো original check সরিয়ে tests PASS করা বা নতুন backend production-এ চালু করা হয়নি।

## Alternative free provider access

| Provider | Actual access / authoritative constraint | সিদ্ধান্ত |
|---|---|---|
| Colab | Existing T4 এখনও connected; নতুন read-only feature query হয়েছে; পুরোনো fresh-proc mount failure পুনরাবৃত্তি হয়নি | Original secure worker BLOCKED |
| Kaggle / HF private preflight | আগের unchanged environment/failure এবং paused state অক্ষত; নতুন কারণ ছাড়া retry নয় | Existing evidence reused |
| Lightning | Official docs-এ conditional free credits/country eligibility; পূর্বের region blocker বদলানোর প্রমাণ নেই | Repeated restricted login/paid activation নয় |
| Saturn Cloud | Official Login link দিয়ে বাস্তব login page খোলা হয়েছে। Existing session authenticated নয়। বর্তমান resource page Pro/hourly/storage charge বলে, পুরোনো comparison free GPU hours বলে | Account-specific zero-cost entitlement অপ্রমাণিত; compute শুরু হয়নি |
| Modal | Official login page খোলা; authenticated session নেই। Docs-এ GPU sandbox কেবল gVisor, full VM runtime CPU-only। Starter free compute credit conditional; actual account/cap জানা নেই | সম্ভাব্য alternate architecture, এখনও NOT VERIFIED/NOT APPROVED |

Modal-এ default outbound access থাকে; `block_network=True`-র মতো provider controls থাকলেও actual lifecycle/file/source/credential equivalence প্রমাণ করতে হবে। Existing account, actual free credit, **zero net spend** enforcement, exact reviewed runtime/SDK, bounded synthetic-only pilot-এর approval ছাড়া resource তৈরি করা যাবে না। Paid Model APIs free-compute allowance নয়। কোনো নতুন account, OAuth/API token, credit card, subscription, cloud resource, public/gated-source upload বা private recording upload করা হয়নি। [Provider assessment](verification/phase2_secure_alternatives_20261215/provider-assessment.json)।

## Voice reference ও consent

আগের original M4A private source-এ আছে;13.8s AAC44.1kHz stereo। পুনরায় download/hash/convert করা হয়নি। Archived6s WAV প্রত্যাখ্যাতই আছে। Original-এর সম্পূর্ণ verbatim transcript, complete4–6s selection, preparation-এর পরে actual reference hash এবং ওই নতুন identity-র one-job consent এখনও human-required। Private unsigned draft প্রস্তুত হয়েছে; মানব-যাচাইয়ের fields null এবং actual VoiceConsents ID null। এটিকে valid consent record বলা হয়নি।

উত্তর ছাড়া speaker/transcript/consent বানানো হয়নি; recording alternative provider-এ পাঠানো হয়নি। **TTS0/1**, old decoder1/1 consumed, Story9/11 ও retry-not-authorized অক্ষত। New model inference0, model weights download0।

## Project checkpoint ও অপরিহার্য next step

Full Phase2 acceptance এবং current selected-model professional acceptance অপরিবর্তিত:১৭/১৮ startup PASS,০/২১ professionally accepted। LTX authoritative checksum preserved; actual media/model/independent review gates বাকি। [আগের genuine review package](verification/phase2_final_completion_20261215/review/REVIEW_BN.md) ও তার exact ZIP অপরিবর্তিত; নতুন গল্প/কণ্ঠ/ভিডিও/quality score নেই।

সর্বনিম্ন owner action: খোলা Modal পেজে **আগের account থাকলে** নিজে login করুন; না থাকলে জানান। নতুন account/terms/card/resource চালু করবেন না। Login-এর পরে প্রথম কাজ শুধু free allowance ও zero-spend controls পড়া; sandbox তৈরি বা security backend পরিবর্তন নয়। Account-এ সম্ভাবনা থাকলে exact bounded model-free equivalence pilot-এর reviewable scope নিয়ে approval নিতে হবে। Original recording-এর transcript/complete অংশও নিশ্চিত করতে হবে।

Main/Render/production data/২১-agent responsibilities বা existing security implementation বদলায়নি। Phase3 শুরু হয়নি। এই report-এর containing feature commit পরবর্তী verified resume point; canonical progress pointer আপডেট আছে।

### Primary references

- [Linux6.6 Landlock ABI query ও সীমা](https://docs.kernel.org/6.6/userspace-api/landlock.html)
- [Linux seccomp: filtering alone is not a sandbox](https://docs.kernel.org/userspace-api/seccomp_filter.html)
- [gVisor GPU driver exact-version constraints](https://gvisor.dev/docs/user_guide/gpu/)
- [gVisor bwrap personality, lifecycle ও network semantics](https://gvisor.dev/docs/user_guide/personalities/bwrap/)
- [Modal runtime/platform, GPU-versus-VM restriction](https://modal.com/docs/guide/runtime-and-platform)
- [Modal sandbox networking](https://modal.com/docs/guide/sandbox-networking), [spend limits](https://modal.com/docs/guide/budgets), [pricing](https://modal.com/pricing)
- [Saturn current resource plans](https://saturncloud.io/plans/hosted/), [older conflicting free-tier comparison](https://saturncloud.io/why-saturn-cloud/sagemaker/)
