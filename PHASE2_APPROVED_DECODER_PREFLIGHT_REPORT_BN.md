# অনুমোদিত IndicF5 decoder test — preflight checkpoint

২ ডিসেম্বর ২০২৬। যাচাইকৃত remote base `c308aceffa82d0bccb6f5003f28f956221ffb02f`; branch শুধু `feature/video-music-editing-studio`।

**ফল: BLOCKED before reservation/forward — exact local checkpoint নেই। Genuine decoder output তৈরি হয়নি।** Owner-এর একবারের test approval সংরক্ষিত; নতুন approval আবার চাওয়া হয়নি। Download-এর অনুমতি এই approval-এ নেই এবং কোনো download করা হয়নি।

| Gate | প্রকৃত পর্যবেক্ষণ |
|---|---|
| Owner execution approval | PASS — একবার, synthetic mel `[1,100,97]`, CPU FP32, সর্বোচ্চ ২ সেকেন্ড 24 kHz mono |
| Local checkpoint | **FAIL/MISSING** — আগের `/tmp/redpad-indicf5-verify-w6q9oxm5/model.safetensors`, private source model path ও exact pinned HF snapshot cache—কোথাও নেই |
| Current boot/source | পূর্বের verified receipt-এর সঙ্গে মেলে: boot `2e9fdb21-112b-4893-a858-832bd56568ee`, source `bd8b69946df792141f6641e72fd4900f238b393a08c06cf99501095a6d02916e`; Bubblewrap উপস্থিত |
| Retained Torch lock | `2.7.1+cpu`; কোনো CUDA কাজ নয় |
| Current file integrity | **NOT PERFORMED** — ফাইল অনুপস্থিত। পুরোনো SHA/tensor PASS দিয়ে অনুপস্থিত file authenticate করা হয়নি |
| Per-launch full runtime revalidation | Missing-file gate-এ fail-fast; পুরোনো successful runtime/kernel suite আবার চালানো হয়নি |
| Applicable component rights | আগের পৃথক component/provenance gate unresolved; conditional owner approval license বা production clearance নয় |
| Forward budget | **০/১ ব্যবহৃত, ০ reserved, ১টি unreserved authorization বহাল** |
| Generated waveform / listening result | **NOT TESTED / কোনো output নেই** |

নতুন বা interrupted decoder reservation/result পাওয়া যায়নি। তাই কোনো duplicate request recover/submit করার প্রয়োজন হয়নি। Scope wall 180s, CPU 120s, memory 4 GiB, zero automatic retries; real voice, reference recording, scripts, cloning, GPU, network এবং নতুন checkpoint download নিষিদ্ধই আছে।

স্বাধীন safe engineering হিসেবে **model-free exact-scope ও durable single-directory reservation policy** যোগ হয়েছে: `experiments/phase2_f5_decoder_budget.py`। এটি downloader, model loader, decoder worker বা production authority নয়। Scope drift, historical tensor PASS-কে current cache হিসেবে ব্যবহার, missing rights/security/integrity, concurrent reservation এবং interrupted attempt reset আটকায়। Atomic exclusive reservation ও fsync ব্যবহার করে; blocked preflight-এ real reservation তৈরি হয় না। ভবিষ্যতের পৃথক secure execution controller-কে canonical private ledger ব্যবহার এবং সব actual gates যাচাই করতে হবে।

**৫টি নতুন software policy test PASS**; কেবল authored temporary receipts ব্যবহার হয়েছে। কোনো audio বা model tensor তৈরি/লোড হয়নি। এই পাঁচটি test genuine decoder evidence নয়। আগের ৭টি regression, ১১টি tensor-format/resume test, 447-tensor job ও accepted model-free startup পুনরাবৃত্তি হয়নি। Production worker source digest অপরিবর্তিত আছে।

Owner approval: `verification/phase2_decoder_20261202/owner-authorization.json`। Actual preflight: `preflight-observation.json`, decision: `preflight-decision.json`, এবং unchanged unused budget: `call-ledger.json`। আগের scope snapshot অক্ষত; মূল proposal এখন approval reference বহন করে।

Resume করতে প্রথমে এই progress/ledger ও private `f5-decoder-bounded-20261202/` দেখুন। Exact approved checkpoint-এর বাস্তব local copy এবং প্রয়োজনীয় integrity/rights/runtime gates পূরণ না হওয়া পর্যন্ত decoder submit করবেন না। এই authorization-এ download করে missing file পূরণ করা যাবে না। কোনো retained copy আলাদাভাবে পাওয়া গেলে বা owner পরে download restriction স্পষ্টভাবে বদলালে তবেই সেই resource gate পুনর্বিবেচনা করা যাবে; আজ তার অনুমতি চাওয়া বা ব্যবহার করা হয়নি।

**১৭/১৮ model-free PASS, historical 447/447 tensor PASS ও LTX metadata integrity সংরক্ষিত। Full Phase 2 BLOCKED; Phase 3 শুরু হয়নি।** Main/Render/production/YouTube পরিবর্তন, paid operation, GPU execution বা voice generation হয়নি।
