# IndicF5 অনুমোদিত checkpoint যাচাই — ১ ডিসেম্বর ২০২৬

**ফল: download ও প্রকৃত CPU tensor verification শুরুর আগে BLOCKED।** পূর্বের **১৭/১৮ model-free startup/binding PASS** অপরিবর্তিত। Phase 2 পূর্ণ গ্রহণযোগ্যতা অর্জিত হয়নি; Phase 3 শুরু হয়নি।

## পুনরুদ্ধার ও নতুন বাস্তব কাজ

- Feature branch-এর remote HEAD `6f3d6ba0e4ecbd7b14fabb19272114d2071d6795` থেকে অসম্পূর্ণ কাজ উদ্ধার হয়েছে। পুরোনো accepted profile tests, source startup, dependencies, CUDA বা canary আবার চালানো হয়নি।
- লগইন করা Hugging Face browser-এ exact pinned file খোলা যায়; দৃশ্যমান payload SHA পূর্বের official receipt-এর সঙ্গে মেলে। এটি **downloaded payload hash verification নয়**।
- নতুন bounded verifier তৈরি হয়েছে: পূর্ণ SHA আগে, তারপর bounded non-executing header inspection এবং CPU safetensors loading; exact keys/shapes/F32, 364 EMA + 83 vocoder, finite values ও read-only/offline inputs পরীক্ষা করবে। কোনো model instance, `model.py`, pickle, decoder forward, speech বা CUDA চালায় না।
- Runner আগের secure worker isolation, exact retained runtime lock, CPU-only dependencies, sanitized offline child environment ও process-group cleanup ব্যবহার করে। Wall/CPU/memory limits, reviewed-script hashes, boot-bound receipts ও exclusive CPU-attempt reservation আছে। পুরোনো receipt বা interrupted attempt অন্ধভাবে পুনরায় চালায় না।
- **৮টি format-validation test PASS** এবং **৩টি নতুন receipt/resume test PASS**; পৃথক মোট **১১টি**। আটটি আগের সফল test পুনরায় চালানো হয়নি। এগুলো ছোট authored fixtures/receipts-এর software checks; প্রকৃত model tensor গ্রহণযোগ্যতার প্রমাণ নয়। নতুন scripts AST syntax ও whitespace checks PASS।
- Code private Cloud Shell workspace-এ stage হয়েছে; source hashes transfer-এর পরে মিলেছে। Runner বা tensor worker চালু হয়নি।

## সুনির্দিষ্ট artifact ও authorization

| বিষয় | নির্দিষ্ট পরিচয় |
|---|---|
| Repository | `ai4bharat/IndicF5` |
| Revision | `fb652a96e508091045890dae5bb99fe511facbcf` |
| File | `model.safetensors` |
| Bytes | `1402789408` |
| Expected payload SHA-256 | `ba7f3671180fb7784e24bd1dafc96e729a38ce02e7f6d3877cdef32525a1865c` |
| Owner authorization | শুধু exact checkpoint download ও bounded secure CPU tensor-only verification |
| Actual payload SHA / 447 tensor load | **NOT TESTED** |

## বাস্তব বাধা ও failure evidence

1. Cloud Shell-এর normal cached-auth metadata অনুরোধে **HTTP 401 / GatedRepoError** এসেছে। Browser login Cloud Shell credential-এর সমতুল্য নয়। কোনো credential পড়া, প্রকাশ, token সৃষ্টি বা সংরক্ষণ করা হয়নি।
2. সংযোগ বিচ্ছিন্ন হয়ে Cloud Shell নতুন boot `3013a3ee-634a-4a40-b38b-6aed00dd85a2` দিয়েছে; সেখানে `/usr/bin/bwrap` নেই। পুরোনো boot-এর নিরাপত্তা PASS নতুন boot-এ ব্যবহার করা হয়নি।
3. স্বাভাবিক host-package refresh **১২০ সেকেন্ডে timeout** হয়েছে। Signed local apt metadata থেকে exact official Bubblewrap package-এর size/hash উদ্ধার করে HTTPS transfer চেষ্টা করা হলেও **TLS handshake timeout** হয়েছে। Package install, kernel acceptance বা current secure binding সম্পন্ন হয়নি। Browser official archive navigation-ও timeout হয়েছে।
4. Home-এ অবশিষ্ট `972083200` bytes, যা checkpoint-এর চেয়ে কম; `/tmp`-তে `10638061568` bytes আছে। Cloud Shell Upload interface শুধু home-এর মধ্যে destination অনুমোদন করে। Symlink বা অন্য উপায়ে restriction পাশ কাটানো হয়নি; কোনো browser weight download শুরু হয়নি।

বর্তমান RAM: মোট `8134096 kB`, উপলব্ধ `6218604 kB`—এটি নির্দিষ্ট সময়ের measurement, ভবিষ্যৎ quota বা availability guarantee নয়।

## পরের session-এর সুনির্দিষ্ট checkpoint

প্রথমে `verification/phase2_indicf5_tensor_20261201/progress.json` এবং private `f5-payload-verification-20261201/` receipts পড়তে হবে। একই failed request বা accepted profile suite আবার চালাবেন না।

Connectivity বাস্তবে বদলালে official Bubblewrap restore-এর নতুন attempt receipt সংরক্ষণ করে বর্তমান boot-এর kernel isolation ও retained runtime hashes যাচাই করতে হবে। তারপর private hidden input-এ owner-এর existing HF read authentication লাগবে; chat-এ token/password দেওয়া যাবে না। Download-এর অনুমোদন ইতিমধ্যে আছে—একই অনুমোদন আবার চাওয়া লাগবে না।

Staged runner-কে private workspace এবং **সেই boot-এর** host receipt directory দিতে হবে। `completed.json`, `session.json`, `cpu-attempt.json` ও CPU result থাকলে সেগুলো উদ্ধার করে আগে বুঝতে হবে কী ঘটেছে। Missing exact file ছাড়া download নয়; পূর্ণ SHA mismatch হলে parsing/loading নয়। প্রয়োজনীয় নিরাপত্তা gate পাস না করলে runner বন্ধ থাকবে।

**এখনকার গ্রহণযোগ্যতা:** code/১১টি CPU-only test প্রস্তুত ও যাচাইকৃত; প্রকৃত ৪৪৭ tensor verification, strict trained-model state loading, trained waveform, component commercial provenance ও listening acceptance বাকি। এই অনুমোদন speech generation বা full runtime acceptance দেয় না। Native Wan, অন্য ১৭টি accepted profile ও LTX integrity evidence অপরিবর্তিত। Render-এর তিনটি service read-only যাচাইয়ে auto-deploy/previews বন্ধ; কোনো deploy/restart/main change হয়নি।

Safe evidence: `verification/phase2_indicf5_tensor_20261201/`। কোনো weights, gated source বা credential commit করা হয়নি।
