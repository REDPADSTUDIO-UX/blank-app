# Phase 2 — উদ্ধার করা final-two checkpoint

Review: ১ ডিসেম্বর ২০২৬। Starting feature HEAD: `86d48b3e19a12f18c0807a5476440dd995fc73a6`।

**১৭/১৮ model-free CPU startup/secure binding-এর evidence আছে। পূর্ণ Phase 2 BLOCKED।** নতুন IndicF5 ফলগুলো পূর্ববর্তী paused execution থেকে উদ্ধার করা; আজ সফল generation, installation বা tests পুনরায় চালানো হয়নি। ৩০ নভেম্বরের deadline-এ পূর্ণ mandatory acceptance সম্পন্ন হয়েছে—এমন দাবি করা যাচ্ছে না।

| Gate | প্রকৃত অবস্থা |
|---|---|
| আগের 16 profiles | সংরক্ষিত; acceptance suite পুনরায় চালানো হয়নি |
| IndicF5 model-free candidate | PASS — exact source, পৃথক CPU runtime ও kernel-isolated binding |
| IndicF5 trained/full runtime | BLOCKED — exact learned-state load, trained waveform ও পূর্ণ rights acceptance বাকি |
| Native Wan | BLOCKED — eligible secure CUDA host এখনও প্রমাণিত নয় |
| LTX auxiliary | BLOCKED — authoritative SHA-256 ছাড়া installation CLOSED |
| Full Phase 2 | BLOCKED; GPU purchase ও Phase 3 অনুমোদিত নয় |

## উদ্ধার করা প্রকৃত engineering

- Exact IndicF5 revision `fb652a96e508091045890dae5bb99fe511facbcf`-এর CFM, DiT ও inference utils private sandbox-এ import হয়েছে। Unsafe `model.py` execute করা হয়নি।
- আগের 45-distribution runtime অক্ষত রেখে পৃথক 79-distribution CPU candidate তৈরি হয়েছে। 32টি নতুন official wheel-এর SHA-256 মেলানো হয়েছে; Jieba-এর reviewed source archive থেকে wheel network-isolated worker-এ build হয়েছে। আগের 44টি wheel পুনরায় নামানো হয়নি।
- MIT source-only Vocos package-এর explicit version `0.1.0+redpad.mel1`; এটি upstream pip Vocos 0.1.0 বলে চালানো হয়নি। Original attribution রাখা হয়েছে; Encodec ও automatic checkpoint loaders নেই। Production route পরিবর্তন বা activation হয়নি।
- `RuntimeBindings.validate`, actual isolated startup ও runtime identity যাচাই হয়েছে: 29,964 files, 79 distributions। Timeout, cancel, controller-loss এবং descendant cleanup PASS।
- Publisher-এর exact checkpoint pointer: `model.safetensors`, 1,402,789,408 bytes, SHA-256 `ba7f3671180fb7784e24bd1dafc96e729a38ce02e7f6d3877cdef32525a1865c`। এটি pointer/metadata evidence; payload download/hash verification নয়।
- Published 447 FP32 key/shape-এর সবগুলো meta-device wrapper-এর সঙ্গে মিলে: 364 EMA + 83 vocoder entries। Tensor values বা trained output তুলনা হয়নি।
- Exact F5 mel frontend log floor `1e-5`; Vocos feature extractor-এর `1e-7`। নতুন zero/near-zero/odd-length cases-এ F5 reference error 0.0, কিন্তু দুই frontend-এর difference সর্বোচ্চ 4.6051702499। এগুলো interchangeable নয়। Frame contract `floor(samples/256)+1`, centered reflection-এর জন্য samples >512।
- Authored 24 kHz mono PCM16 WAV-এ Torchaudio default load, Pydub WAV path এবং existing reference/output guards PASS। এটি speech বা trained decoder generation নয়। Original WAV receipt-এর trailing-envelope formatting আলাদা করে সংরক্ষণ করা হয়েছে; test rerun বা signal alteration হয়নি।
- ছয়টি নতুন focused metadata/fork fail-closed test PASS। পুরোনো suites আবার চালানো হয়নি। সব actual receipts `verification/phase2_final_two_20261122/`-এ।

## সীমাবদ্ধতা ও acceptance

Source startup ও key/shape equality trained weight compatibility, audible quality বা commercial checkpoint rights প্রমাণ করে না। IndicF5-এর exact full checkpoint অনুমোদিতভাবে পাওয়া গেলে actual payload SHA, strict tensor loading, 24 kHz trained decoder waveform ও license/component scope যাচাই করতে হবে। Reference consent ও independent listening review আলাদা gate।

Existing native loader missing-weight path-এ fail closed করেছে। Source-only metadata বা mock result দিয়ে production approval তৈরি করা যায়নি। Joblib read-only sandbox-এ serial-mode warning, Pydub-এর optional FFmpeg warning ও x-transformers deprecation warnings সংরক্ষিত; এই diagnostic optional format/GPU support গ্রহণযোগ্য ঘোষণা করেনি। PCM WAV path সরাসরি পাস করেছে।

Native Wan-এর জন্য user/mount/PID/network namespaces, private source protection, read-only dependency/ABI binding, offline execution, cancellation ও cleanup সমর্থিত NVIDIA CUDA host লাগবে। পুরোনো Colab/Kaggle/Work failures অকারণে চালানো যাবে না। Import-only acceptance-এর জন্য full model weights বা কোনো নির্দিষ্ট বড় VRAM purchase প্রয়োজন বলে measurement নেই।

LTX exact auxiliary: `Lightricks/LTX-2.5@49b093a39c19169a8a81721dcc541e07e945232f`, `latent_upscale_models/ltx-2.5-latent-spatial-upscaler-x2-bf16-1.0.safetensors`, 995,778,752 bytes। আগের authenticated artifact view 403 দিয়েছিল; fresh publisher/access recovery-এর ফল আলাদা continuation receipt-এ যোগ হবে। SHA না পাওয়া পর্যন্ত gate CLOSED।

## নিরাপদ continuation

Private task directory: `~/redpad-phase2-private-20261122`। `f5-candidate/acceptance/completed.json` এবং `f5-candidate/runtime-manifest.json` আগে উদ্ধার করুন; successful source call/build/tests submit করবেন না। Full manifest ও gated source private host-এ retained; GitHub-এ safe hashes, public recipes ও lightweight logs আছে।

১৭/১৮ কেবল model-free layer। সমস্ত applicable profile-এর artifact rights, GPU kernel/ABI, authorized model load/inference, technical QC ও independent artistic review সম্পন্ন না হলে full Phase 2 acceptance নয়। Dashboard, 21-agent registry, main, Render services এবং production data পরিবর্তন হয়নি; Phase 3 শুরু হয়নি।
