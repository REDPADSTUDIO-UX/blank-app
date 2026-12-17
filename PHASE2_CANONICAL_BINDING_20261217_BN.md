# REDPAD Phase 2 — canonical reference transfer checkpoint, ১৭ ডিসেম্বর ২০২৬

Verified remote/local HEAD `3ff2b0fc12f02e90d4b25cee84615abebb8093d1` থেকে কাজ হয়েছে। **Consent preparation সম্পন্ন; canonical remote delivery/binding এখনও BLOCKED। Phase2 COMPLETE নয়, Phase3 শুরু হয়নি।**

## যাচাইকৃত নতুন কাজ

| কাজ | প্রকৃত ফল |
|---|---|
| Existing consent receipt | Private DB/registration receipt ও owner-এর saved receipt copy-এর task, consent, prepared IDs এবং audio/transcript hashes মিলে গেছে। নতুন consent/task তৈরি বা পুরোনো rejected reference পুনরুজ্জীবিত হয়নি। |
| Private transfer snapshot | Consistent SQLite backup, exact দুই reference file, existing registration receipt এবং immutable approved public controller-source snapshot নিয়ে sealed private bundle প্রস্তুত। Actual owner recording/consent/DB Git-এ নেই। |
| Identity migration rehearsal | সম্পূর্ণ bundle অন্য local path-এ যাচাই করে actual existing APIs দিয়ে **VoiceConsents.require PASS**, **prepared request retrieval PASS**; একই task/consent/reference/prepared IDs অক্ষত। Task1/consent1/prepared1। কোনো confirm/register আবার করা হয়নি। এটি local migration; remote host বা model runtime acceptance নয়। |
| Failure preservation | v1 code closure-এ `assets/offline/engines.json` অনুপস্থিত ছিল। v2-তে সেই metadata closure ঠিক হয়েছে। Site-disabled Python-এ existing Pillow dependency পাওয়া যায়নি; installed control-plane Pillow13.0.0-সহ একই v2 bundle check PASS। কোনো dependency/model download নেই। Failed logs redacted অবস্থায় retained। |
| Current private CPU boot | Cloud Shell পুনঃসংযোগে boot বদলে `ff469649-eb80-42c9-b8a7-f3ed076144da`; bwrap অনুপস্থিত ছিল। Cached official package ও exact source/probe hashes মিলিয়ে restore; **১৬টি actual isolation/lifecycle check PASS**, exit0। Accepted model startup বা old decoder repeat নয়। |
| Actual canonical ledger | Existing owner authorization আছে; `tts-reservation.json` নেই; reference-v2 destination এখনও আসেনি। NVIDIA device0; home free234991616bytes। Existing old public source checkout preserved; updated exact controller code bundle-এ আছে, host-এ install হয়েছে দাবি নেই। |

Bundlev2:744468bytes,158members, SHA256 `da24d501690bc57a4e9417a3b748a2c2b8fbb6ef66be4b371944b566305b933c`। Private saved files-এ durable copy ও delivery identifiers রাখা হয়েছে। Bundle-এ canonical authorization/reservation বা consumed decoder ledger **নেই**; সেগুলো reset বা clone করে নতুন attempt পাওয়া যাবে না। Model weights, gated source, account credentials নেই। [Safe manifest](verification/phase2_canonical_binding_20261217/private-bundle-safe-manifest.json), [local migration result](verification/phase2_canonical_binding_20261217/local-migration-rehearsal.json), [preserved failures](verification/phase2_canonical_binding_20261217/migration-failures-redacted.txt)।

বর্তমান selected IndicF5 preparation-এর actual getter নতুন path-এ **একই prepared ID** গ্রহণ করেছে; metadata প্রস্তুতি path-independent হওয়ায় এখানে নতুন prepared record বানানোর প্রয়োজন হয়নি। Recipient-এ exact source/runtime/reference getter আবার যাচাই করেই binding দাবি করতে হবে। অন্য profile-এর preparation একই রকম portable ধরে নেওয়া হয়নি।

## Canonical transfer-এর বাস্তব বাধা

Chrome connection identity বদলেছে বলে পুরোনো failed upload অন্ধভাবে repeat না করে নতুন connection-এ **একটি176-byte non-sensitive canary** দিয়ে official Cloud Shell filechooser flow পরীক্ষা হয়েছে। Existing owner-private canonical directory-ই destination ছিল; Cloud Shell-এর home-only upload restriction মেনে চলা হয়েছে।

File selection-এই tool বলেছে ChatGPT browser extension-এর **Allow access to file URLs** চালু করতে হবে। পরে actual DOM-এ **No file chosen**, **Upload disabled** দেখা গেছে। Upload button চাপা হয়নি; audio বা private DB selection/transmission হয়নি। Dialog cancel করে বন্ধ হওয়াও যাচাই হয়েছে। [Exact transport gate](verification/phase2_canonical_binding_20261217/transport-access-gate.json)।

`chrome://extensions/` খোলার চেষ্টা browser URL security policy আটকেছে: agent-controlled navigation-এ শুধু HTTP/HTTPS permitted। কোনো alternate browser/raw command/indirect workaround বা permission toggle হয়নি। মালিককে নিজে Chrome extension Details থেকে setting চালু করতে হবে। Official নির্দেশনা: <https://developers.openai.com/codex/app/chrome-extension#upload-files>। এই human step শেষ না হলে legitimate automated private transfer সম্ভব নয়।

## GPU, acceptance ও budget

- **১৭/১৮ model-free startup/binding PASS**,21-agent architecture ও LTX authoritative auxiliary checksum অক্ষত। Native Wan-এর exact secure CUDA import-only এখনও BLOCKED।
- Current replacement CPU boot-এর private/read-only/output/network/timeout/cancel/controller-loss/native/shared boundary checks PASS; log SHA256 `d60380f99acbd5ec97d1b6440e3fb470f0c42c7482385b47b46e2e88bf552b8a`। পুরোনো completed model suites বা unchanged failed GPU namespace probes চালানো হয়নি। [Boot receipt](verification/phase2_canonical_binding_20261217/new-boot-security.json)।
- TTS **0/1 reserved/submitted**; decoder **1/1 consumed**; Story **9/11**, retry unauthorized। Checkpoint download/full hash/447tensor/83decoder/আগের forward পুনরাবৃত্তি নেই। নতুন model call0।
- Modal এখনও owner-এর GitHub email-read OAuth gate-এ। Owner-এর authorization ধরে নেওয়া হয়নি; actual free allowance/zero-net-spend এবং equivalent sandbox acceptance আলাদা বাকি। অন্য unchanged incompatible free hosts আবার probe করা হয়নি।
- Research eligibility ও commercial clearance পৃথক; source/runtime/rights/resource/consent gates বা precision/device rules শিথিল হয়নি। Current selected-model professional acceptance0/21; actual Bengali TTS/image/video/music/integrated sample নতুন তৈরি হয়নি। Existing12-text review packet অক্ষত।

## পরের exact resume

১. মালিক ChatGPT extension-এর file-URL upload access চালু করবেন; Modal login/OAuth-ও যদি গ্রহণযোগ্য হয় নিজে সম্পন্ন করবেন। Voice recording/transcript/consent পুনরায় চাইতে হবে না।

২. Destination আগে inspect করে একবার sealed **v2** bundle upload; full archive/member hashes যাচাই; private canonical root-এর নিচে same-ID state ও exact controller code bind। পুরোনো source/state/ledger overwrite নয়। Recipient-এর existing exact control-plane dependencies, consent/receipt/getter এবং unchanged canonical authorization/budget যাচাই। v1 failed-closure bundle ব্যবহার করা যাবে না।

৩. Actual compliant secure CUDA/ABI/FP32/component/resource/time/one-chunk gates পাস হলেই original canonical ledger-এ reserve করে এক approved TTS job। Native Wan secure import-onlyও ওই host-এর applicable verified gates ছাড়া চলবে না। Output হলে technical QC ও owner listening review; পূর্ণ mandatory Phase2 acceptance ছাড়া Phase3 নয়।

Verified lightweight source/evidence শুধু feature branch-এ; private ZIP/DB/voice/Library identifiers excluded। Render autoDeploy`no`,trigger`off`,previews`off` read-only যাচাই; main/production/deployment/paid service/publishing অপরিবর্তিত।
