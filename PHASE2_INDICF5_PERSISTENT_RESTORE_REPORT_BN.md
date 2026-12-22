# IndicF5 persistent checkpoint restore — ২ ডিসেম্বর ২০২৬

Base checkpoint: `fdf271e8423d3ffa9481a15081acbdeccd4a90d1`। কাজ শুধু `feature/video-music-editing-studio` branch-এ।

## প্রকৃত ফল

- Persistent storage প্রস্তুত; **checkpoint এখনও restore/verified নয়**।
- Home-এ প্রথমে প্রায় ০.৯৬ GB খালি ছিল। দুই reviewed runtime manifest-এর অভিন্ন public dependency files-এর পূর্ণ actual SHA-256, size, owner/group ও permissions মিলিয়ে ৩৯টি duplicate file atomic hardlink-এ একত্র করা হয়েছে। কোনো path, version, content বা manifest বাদ/পরিবর্তন হয়নি; gated source ও credentials স্পর্শ করা হয়নি। Private event log-এর digest receipt-এ আছে।
- পরে **১,৬৭১,৫৪৪,৮৩২ bytes** খালি পাওয়া গেছে। ১,৪০২,৭৮৯,৪০৮-byte checkpoint রাখার capacity আছে। Model directory owner-private `0700`। Verified payload হলে file mode হবে `0400`।
- Destination: `~/redpad-phase2-private-20261122/model-store/indicf5-fb652a96e508091045890dae5bb99fe511facbcf/model.safetensors`। এটি home-persistent storage; provider retention/deletion policies থেকে স্থায়ী backup-এর নিশ্চয়তা দেওয়া হচ্ছে না। সেখানে payload এখনও অনুপস্থিত।
- বর্তমান boot `2e9fdb21-112b-4893-a858-832bd56568ee` পূর্বের verified kernel receipt-এর সঙ্গে মিলে। Storage পরিবর্তনের পরে exact F5 runtime manifest পুনরায় যাচাই **PASS**: ২৯,৯৬৪ files, ৭৯ distributions, exact Studio source/host ABI। পুরোনো kernel test, startup profile বা ৪৪৭-tensor benchmark পুনরাবৃত্তি হয়নি।
- Authenticated HF browser-এ exact pinned file ও authoritative digest দেখা গেছে। একবার browser download request timeout হয়েছে; result recover করা যায়নি। Duplicate browser request দেওয়া হয়নি। Download-history page browser URL policy প্রত্যাখ্যান করেছে; কোনো workaround করা হয়নি।
- Cloud Shell-এ reusable HF token cache নেই। Hidden terminal authentication দিয়ে exact download-only runner প্রস্তুত। এটি tensor loader/decoder নয়; কোনো forward reserve করে না।

## অনুমোদন ও সীমা

নতুন owner authorization exact checkpoint restore ও private retention-এর জন্য সংরক্ষিত। Revision `fb652a96e508091045890dae5bb99fe511facbcf`; size `1402789408`; SHA-256 `ba7f3671180fb7784e24bd1dafc96e729a38ce02e7f6d3877cdef32525a1865c`। এগুলো **expected** identity, নতুন payload measurement নয়।

`experiments/phase2_f5_restore_only.py` actual host preflight-এ PASS করেছে। Download-এর আগে authenticated provider metadata মিলবে; পরে পূর্ণ payload SHA মিললেই restored receipt হবে। Token RAM-এ থাকবে; source, argv, log, Git বা token cache-এ সংরক্ষণ করা হবে না। Interrupted download-attempt marker থাকলে recovery ছাড়া আবার launch হবে না।

Decoder budget অপরিবর্তিত: **০/১ used, ০ reserved, ১ remaining**। Component/provenance প্রশ্ন unresolved; MIT tag থেকে পূর্ণ research execution বা commercial clearance ধরা হয়নি। কোনো trained weights load, waveform, speech, GPU বা Phase 3 হয়নি।

## পরবর্তী নির্দিষ্ট কাজ

১. Official Cloud Shell private hidden-input prompt-এ owner HF read authentication সম্পন্ন করবেন; chat-এ token দেবেন না। Browser download ইতিমধ্যে শেষ হয়ে থাকলে আগে সেটি recover করে official upload flow-এ একই private destination ব্যবহার করা যাবে—duplicate download নয়।
২. Existing `download-attempt.json`, `restore-progress.json` ও `restore-result.json` recover করে exact payload size/full SHA যাচাই করতে হবে। ৪৪৭-tensor benchmark পুনরায় নয়।
৩. Applicable decoder component-rights gate পরিষ্কার না হলে file securely retain করে forward BLOCKED রাখতে হবে। Forward হলে canonical existing one-shot ledger-এর reserve আগে বাধ্যতামূলক।

১৭/১৮ model-free startup/binding baseline অক্ষত। Native Wan secure CUDA host, IndicF5 trained decoder compatibility/rights এবং পূর্ণ GPU/output/independent quality acceptance এখনও পৃথক অসম্পূর্ণ শর্ত। Phase 2 সম্পূর্ণ নয়। Render auto-deploy তিন service-এই off যাচাই করা হয়েছে; কোনো deployment বা service change করা হয়নি।
