# IndicF5 actual tensor verification — নিরাপদ host পুনরুদ্ধার

১ ডিসেম্বর ২০২৬; base remote commit `b9a719cc600511fd5279a82f026bb5a060e133fb`। কাজ শুধু `feature/video-music-editing-studio`-এ।

**নতুন ফল: Cloud Shell security ও private storage gate PASS। প্রকৃত checkpoint download/৪৪৭-tensor পরীক্ষা HF private authentication-এর অপেক্ষায়।** পুরোনো ১৭/১৮ model-free PASS ও ১১টি successful software test অপরিবর্তিত; সেগুলো আবার চালানো হয়নি।

| যাচাই | প্রকৃত ফল |
|---|---|
| Current Cloud Shell boot | `3013a3ee-634a-4a40-b38b-6aed00dd85a2` |
| Official Bubblewrap restore | PASS — `0.9.0-1ubuntu0.3`, 50,436 bytes; পূর্ণ package SHA যাচাইয়ের পর install |
| Package SHA-256 | `2461f1beee9cb04c8942739fe1a2b37e7b7c2a3d518f0779dc75f9245baa3094` |
| Source | Launchpad-এর Official Archive Mirrors তালিকায় থাকা AARNet HTTPS mirror |
| Kernel/worker boundary | PASS — দুই worker মিলিয়ে ১৬টি actual assertion line |
| Runtime binding | PASS — 29,964 file, 79 distribution, 14 host ABI file এবং 9 source file যাচাই |
| Private storage | PASS — `/tmp/redpad-indicf5-verify-w6q9oxm5`, owner-only `0700`, 10,634,448,896 bytes free |
| Checkpoint SHA / actual CPU tensor loading | NOT TESTED; checkpoint download এখনো শুরু হয়নি |
| Speech / GPU / production activation | কোনোটিই চালানো হয়নি |

আগের default archive/TLS failure অক্ষত রাখা হয়েছে। এই session-এর পৃথক official security-source request ব্যর্থ হয়েছে; IPv4 HEAD-ও ২০ সেকেন্ডে connection timeout দিয়েছে। এরপর official Launchpad mirror list browser-এ পড়ে AARNet-এর exact HTTPS base বেছে নেওয়া হয়েছে। একই package/version/size ও trusted apt metadata-র SHA বজায় ছিল। System apt sources, certificate validation বা sandbox security বদলানো হয়নি; অন্য dependency বা model নামানো হয়নি।

বর্তমান boot-এ `native_local_worker` এবং `shared_model_worker`-এর synthetic private-file/enumeration denial, read-only inputs, writable-output boundary, isolated network/host-loopback denial, timeout, cancel এবং controller-loss cleanup PASS। এটি inference বা artistic acceptance নয়। আগের boot-এর receipt নতুন boot-এ ব্যবহার করা হয়নি। পূর্ণ kernel log private workspace-এ retained; original SHA `4a8132b661316d47b7c5021cf4910940c885c576835db2caf3c5dd3d33f7e45f`। Public checkpoint-এ actual PASS lines ও hash receipt আছে।

Runtime source digest `b164ef5072c53e6053443332930f574d833470dd436d42c16a2c4d27e77448d2` বহাল। Reviewed runner/verifier ও pinned tensor metadata hashes মিলে গেছে। Gated source আবার import করা হয়নি। No model inference, checkpoint read বা tensor worker submission হয়েছে।

Private `/tmp` storage তৈরি ও ownership/permissions/free space যাচাই করে `session.json` সংরক্ষিত। Home-এর সীমিত জায়গা ব্যবহারের দরকার নেই; Cloud Shell Upload restriction পাশ কাটানো, cache মোছা বা অন্য workflow সরানো হয়নি।

## অবশিষ্ট authentication gate

Approved repository browser-এ accessible; Cloud Shell-এ cached HF read credential নেই। পূর্বের normal cached-auth অনুরোধের HTTP 401/GatedRepoError অক্ষত; একই request আবার পাঠানো হয়নি। Exact checkpoint download-এর অনুমোদন আগেই আছে। বাকি নির্দিষ্ট owner action: prepared Cloud Shell hidden input-এ নিজের authorized HF read credential সরাসরি দেওয়া। Token chat/argv/log/GitHub-এ দেওয়া বা credential file-এ save করা যাবে না। নতুন terms/license agreement স্বয়ংক্রিয়ভাবে গ্রহণ করা হয়নি।

Reviewed runner exact artifact metadata মিলিয়ে শুধু `ai4bharat/IndicF5@fb652a96e508091045890dae5bb99fe511facbcf/model.safetensors` নামাবে। Expected size `1402789408`, SHA `ba7f3671180fb7784e24bd1dafc96e729a38ce02e7f6d3877cdef32525a1865c`। পরের CPU child সম্পূর্ণ SHA মিলিয়ে তারপর safetensors parse ও 364 EMA + 83 vocoder tensor-এর keys/shapes/F32/finite values যাচাই করবে। Model construction, speech বা decoder forward scope-এর বাইরে।

## বিকল্প CPU host

বর্তমান Work host Debian 13.7 ও writable procfs হওয়ায় historical Debian 13.6/read-only host থেকে বাস্তব পরিবর্তন পাওয়া গেছে। তাই একটি নতুন host-specific existing kernel probe চালানো হয়েছে; **BLOCKED**: `bwrap: loopback: Failed to create NETLINK_ROUTE socket: Operation not permitted`। সেখানে weights/credentials/gated source পাঠানো হয়নি; একই failed probe আবার চালানো হবে না। এর জন্য নতুন runtime install বা paid resource তৈরি হয়নি।

## সংরক্ষিত checkpoint

`verification/phase2_indicf5_tensor_20261201/progress.json` বর্তমান status বহন করে; আগের progress snapshot এবং নতুন receipts `host_restore_resume/`-এ। Current private receipts: `host-recovery-20261201-3013a3ee/{host-check.json,current-binding.json}`; task: `f5-payload-verification-20261201/`। পরের session প্রথমে `progress.json`, `session.json`, `cpu-attempt.json`, `completed.json` ও actual output দেখে duplicate launch এড়াবে। সফল security probe/১১টি পুরোনো test পুনরাবৃত্তি করবে না; নতুন job-এর mandatory runtime-integrity gate কার্যকর থাকবে।

Render-এর তিন service-এর read-only check-এ auto-deploy ও previews বন্ধ। কোনো Render/main/production/YouTube পরিবর্তন, GPU purchase, paid operation বা Phase 3 হয়নি। **Phase 2 full acceptance এখনো BLOCKED**; এই host restoration professional/commercial/full trained-runtime acceptance নয়।
