# IndicF5 actual CPU tensor verification — VERIFIED COMPLETE

১ ডিসেম্বর ২০২৬। পূর্বের remote checkpoint `d46aad11bec1b327ee88835fd57e1f120bdc6a06`; branch শুধু `feature/video-music-editing-studio`।

**অনুমোদিত exact checkpoint download ও bounded secure CPU tensor-only পরীক্ষা সফল হয়েছে।** Owner private Cloud Shell hidden input-এ authentication দেওয়ার পরে আগেই জমা দেওয়া controller কাজ শেষ করেছে। নতুন controller/download/tensor job submit করা হয়নি; আগের ১১টি software test বা সফল host probe আবার চালানো হয়নি।

| পরীক্ষা | প্রকৃত ফল |
|---|---|
| Official repository | `ai4bharat/IndicF5` |
| Exact revision | `fb652a96e508091045890dae5bb99fe511facbcf` |
| File ও actual bytes | `model.safetensors` — `1402789408` |
| Actual পূর্ণ payload SHA-256 | `ba7f3671180fb7784e24bd1dafc96e729a38ce02e7f6d3877cdef32525a1865c` — approved official metadata-এর সঙ্গে মেলে |
| একবারের actual CPU job | **PASS_TENSOR_ONLY** |
| Expected ও loaded tensor records | **447/447**, unique key set exact match |
| EMA / vocoder | **364 / 83** |
| Shape, dtype, device | সব expected shape মিলে; সব **F32 / CPU** |
| Values | সব tensor-এর actual finite-value check PASS |
| Loader | `safetensors.safe_open`, `torch 2.7.1+cpu`; pickle/model constructor/remote model code নয় |
| Worker wall time | **13.874897216 সেকেন্ড** |
| Verifier wall time | **12.580280686 সেকেন্ড** |
| Worker peak RSS | **1,680,356 KiB**, প্রায় **1.60 GiB** |
| Supervisor observed peak RSS | **1,684,176 KiB** |
| Cleanup observation | Controller ও verifier process আর চলছিল না |

Controller-এর মোট `692.16466941` সেকেন্ডে runtime-integrity checks ও owner authentication-এর জন্য অপেক্ষাও অন্তর্ভুক্ত। এটিকে download-only বা model inference time হিসেবে ব্যবহার করা যাবে না; পৃথক download duration record করা হয়নি।

## নিরাপত্তা ও বাস্তব execution

বর্তমান boot `3013a3ee-634a-4a40-b38b-6aed00dd85a2`-এর Bubblewrap/kernel isolation ও exact retained dependency/source binding আগে PASS করেছে। Actual CPU child একই existing isolation architecture, sanitized offline environment, private-file allowlist/read-only inputs এবং কোনো GPU device ছাড়া চলেছে। Child-এ 180-second CPU, 240-second supervisor wall, 6 GiB address-space এবং 4 GiB observed RSS limits ছিল।

পূর্ণ payload SHA মেলার **পরে** safetensors header parse ও tensor loading হয়েছে। Header `62064` bytes, tensor payload `1402727336` bytes; prefix-সহ exact file size মেলে। Raw per-tensor evidence-এ সব 447 key, shape, F32 dtype, CPU device, element count ও finite result আছে। কোনো learned coefficient value GitHub-এ সংরক্ষিত হয়নি।

Exact checkpoint private `/tmp/redpad-indicf5-verify-w6q9oxm5/`-এ retained, directory `0700`, file `0400`; post-run free storage `9230667776` bytes। কোনো Cloud Shell Upload restriction পাশ কাটানো বা cache deletion হয়নি। Owner token hidden input-এ দেওয়া হয়েছে; argv/chat/GitHub-এ নেওয়া হয়নি, runner credential save করেনি, default HF token file post-run-এ অনুপস্থিত।

## Evidence preservation ও যাচাই

`verification/phase2_indicf5_tensor_20261201/actual_cpu_result/`-এ:

- `authenticated-access.json`: provider-authenticated exact revision, size ও SHA।
- `completed.json`, `progress.json`, `cpu-attempt.json`, `cpu-worker.log`: original actual job/reservation/result receipts।
- `tensor-verification.json`: genuine **447 per-tensor CPU records**।
- `private-receipt-hashes.json` এবং `receipt-validation.json`: source host-এর ছয়টি receipt-এর original byte hashes মিলে গেছে; official pinned metadata-এর সঙ্গে সব record cross-check PASS। এটি existing evidence validation, model/test পুনরায় চালানো নয়।
- `safe-actual-tensor-export.json.gz.b64`: শুধু safe textual receipt/metadata bundle; decoded gzip SHA `d51141fc2fb07489bfa10f855cc0d03d0a7bfed2d1af7f7f4553105c42d85530`। কোনো weights/gated source/token নেই।
- `post-run-observation.json`: permissions, no live verification process, no cached HF auth file ও cleanup observation।

আগের failure, authorization, ১১টি successful software test ও host-restoration receipts অক্ষত। Central task ledger `verification/phase2_indicf5_tensor_20261201/progress.json` এখন **PASS_ACTUAL_CPU_TENSOR_ONLY**।

## গ্রহণযোগ্যতার সীমা ও বাকি Phase 2

এই অনুমোদিত task **VERIFIED COMPLETE**। এটি strict trained model `load_state_dict`, model construction, mel-to-waveform forward, 24 kHz speech generation, voice cloning, listening/creative acceptance বা পূর্ণ trained-runtime integration পরীক্ষা নয়। Commercial checkpoint/component provenance clearance **false** আছে; এই ফল সেটি অনুমোদন করে না।

আগের **17/18 model-free startup/binding PASS** বহাল। Native Wan-এর compliant secure CUDA host/startup/binding এবং অন্যান্য original mandatory Phase 2 runtime/rights/real-output/independent-acceptance gates বাকি। **পূর্ণ Phase 2 complete নয়; Phase 3 শুরু হয়নি।** GPU, paid service, production activation, main/Render/production data/YouTube পরিবর্তন হয়নি। Push-এর আগে Render-এর তিন service-এ read-only check-এ auto-deploy ও previews বন্ধ পাওয়া গেছে।

পরের session এই successful download, full checksum ও CPU tensor job পুনরায় চালাবে না। এই exact artifact-এর completed receipts উদ্ধার করলেই task বন্ধ হিসেবে গণ্য হবে। আরও trained-runtime/speech কাজের আগে তার পৃথক commercial rights, secure-runtime, consent এবং applicable owner authorization gate পূরণ করতে হবে।
