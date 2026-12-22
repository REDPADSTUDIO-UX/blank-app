# Phase 2 — যাচাইকৃত runtime fixes ও অবশিষ্ট blocker

২ ডিসেম্বর ২০২৬। Remote base `0156a6fc3b5f838c3655849efe2312b7acbc6f55`; কাজ শুধু `feature/video-music-editing-studio`-এ। **নতুন safe compatibility engineering VERIFIED; full Phase 2 এখনো BLOCKED।**

IndicF5-এর completed exact download, payload SHA ও **447/447 actual CPU tensor PASS** সংরক্ষিত। এই session-এ সেগুলো, পুরোনো ১১টি test, accepted profile startup বা LTX metadata verification পুনরায় চালানো হয়নি। নতুন VM-এ `/tmp` checkpoint আর নেই; আবার download করা হয়নি।

| নতুন বাস্তব কাজ | ফল |
|---|---|
| FP32 guard | আগের loader-এ strict state load-এর আগে dtype rejection ছিল না। Authored mock regression-এ F16/BF16/I64/unknown precision-এর চারটি subcase reject হয়নি। এখন exact FP32 ছাড়া strict load/device move-এর আগেই বন্ধ হয়। |
| Vocos dependency guard | `0.1.0+redpad.mel1` ছাড়া stock/unknown Vocos ও Encodec উপস্থিতি heavy import-এর আগেই প্রত্যাখ্যান করে। Existing per-file runtime integrity ও owner/consent gates বহাল। |
| Focused CPU regressions | **৭টি পৃথক test PASS**: ৬টি নতুন, ১টি পরিবর্তনে সরাসরি প্রভাবিত পুরোনো regression। Before/after reproduction আলাদা; পুনরায় চালানো failure recovery-কে নতুন independent test হিসেবে গোনা হয়নি। |
| Actual installed guard | Retained runtime-এর offline sandbox-এ নতুন metadata guard **PASS**; Torch/Vocos/Encodec/model source import বা weights পড়া হয়নি। এটি trained runtime নয়। |
| New-boot isolation | Cached official Bubblewrap package-এর verified copy দিয়ে restore; নতুন boot-এ native/shared worker-এর মোট **১৬টি assertion line PASS**। একই boot-এর সফল kernel পরীক্ষা পরে আবার চালানো হয়নি। |
| Exact branch reconciliation | Private workspace-এর দুটি public preparation file checkout-এর সঙ্গে মেলেনি। Backup রেখে feature checkout-এর exact version sync হয়েছে; নতুন source digest ও runtime binding PASS। Repository-তে ওই দুই file-এর code বদলানো হয়নি। |

Private boot `2e9fdb21-112b-4893-a858-832bd56568ee`। Exact checkout source digest `bd8b69946df792141f6641e72fd4900f238b393a08c06cf99501095a6d02916e`; fixed worker SHA `ee4b1c11da997c3f6469076a62a5dce0c748e21b875384ca0d3932c3db55ae7c`। **29,964 runtime file, 79 distributions, 14 host ABI file, 9 selected source file** যাচাই হয়েছে। এটি private research binding validation; কোনো production approval তৈরি হয়নি। Intermediate private-source receipt-ও অক্ষত, চূড়ান্ত exact-branch receipt আলাদা।

IndicF5 decoder হলো embedded Vocos mel/ConvNeXt **512/1536/8**, ISTFT **1024/256**, **100 mel channel / 24 kHz** route। আগের model-free architecture comparison ও actual checkpoint-এর 83 vocoder + 364 EMA tensor records একই structure সমর্থন করে। Exact selected config FP32; unsafe `model.py`-এর AutoModel/automatic download/upload route চালানো হয়নি। Native local loader existing reviewed classes ও strict state load রাখে। F5 frontend floor `1e-5`, Vocos feature extractor floor `1e-7`; আগের exact frontend tests অনুযায়ী সেগুলো interchangeable নয়। BigVGAN substitution, mel cropping/padding বা silent precision conversion করা হয়নি। **Trained module strict load/decoder forward এখনো NOT TESTED**—tensor loading তার প্রমাণ নয়।

Publisher #34-এ AI4Bharat representative IndicF5-এর MIT ও commercial-use intent সমর্থন করেছেন। কিন্তু আজকের #43 provenance review এবং authenticated #48 codec discussion-এ নতুন publisher উত্তর পাওয়া যায়নি। Vocos candidate-এর MIT source notice retained; সেটি pretrained weights-এর provenance clearance নয়। Encodec 0.1.1-এর exact PyPI release CC-BY-NC-4.0 ঘোষণা করে; বর্তমান Meta main code-এর MIT license সেই পুরোনো package/weights স্বয়ংক্রিয়ভাবে clear করে না। Selected F5 runtime-এ Encodec নেই এবং guard সেটি আটকায়।

৭৯টি retained distribution-এর actual installed license metadata inventory সংরক্ষিত। `snac 1.2.1`-এর license field অনুপস্থিত; F5 route এটি ব্যবহার করে না। `soxr` LGPL-2.1-or-later এবং অন্যান্য bundled binary/notice obligations পৃথক review-এর বিষয়। **সব dependency/model-এর blanket commercial clearance দাবি করা হয়নি।** নতুন terms গ্রহণ, license waiver বা publisher post পাঠানো হয়নি।

Authoritative references: [IndicF5 #34](https://huggingface.co/ai4bharat/IndicF5/discussions/34), [#43](https://huggingface.co/ai4bharat/IndicF5/discussions/43), [#48](https://huggingface.co/ai4bharat/IndicF5/discussions/48), [exact Encodec 0.1.1](https://pypi.org/project/encodec/0.1.1/), [Meta current code license](https://github.com/facebookresearch/encodec/blob/main/LICENSE), [SNAC exact release](https://pypi.org/project/snac/1.2.1/), এবং পূর্বের hashed Vocos wheel/license receipts।

Native Wan-এর জন্য **eligible authorized private CUDA host FOUND হয়নি**। GitHub owner runner settings-এ কোনো runner configured নেই। বর্তমান private Cloud Shell secure CPU host, NVIDIA device নেই। Kaggle session stopped; accelerator selection T4 x2 হলেও environment আগের `2026-11-03` pin-এ, পুরোনো namespace EPERM-এর পরিবর্তনের প্রমাণ নেই—test পুনরাবৃত্তি বা session start করিনি। Colab home/access-কে secure GPU allocation হিসেবে ধরা হয়নি; পুরোনো failed namespace experiment চালানো হয়নি। HF authenticated account-এ eligible private CUDA host যাচাই হয়নি। SageMaker ব্যবহার/লগইন চাওয়া হয়নি। এটি সব free provider সম্পর্কে universal দাবি নয়।

Minimum Wan import-only host: private x86-64 Linux; working user/mount/PID/network namespaces ও approved Bubblewrap; real NVIDIA CUDA device/compatible driver; exact CUDA dependency/ABI lock, read-only files, private-file denial, offline child এবং bounded timeout/cancel/controller-loss cleanup। CPU-only lock CUDA acceptance নয়। Full model weights দরকার নেই; import-only VRAM minimum মাপা হয়নি। নতুন cloud resource, paid compute বা GPU purchase করা হয়নি।

| 18 profile | Model-free startup/binding |
|---|---|
| qwen35_27 | PASS — historical retained |
| qwen35_moe | PASS — historical retained |
| qwen36_27 | PASS — historical retained |
| qwen35_9 | PASS — historical retained |
| gemma3_27 | PASS — historical retained |
| gemma3_12 | PASS — historical retained |
| flux2_klein4 | PASS — historical retained |
| z_image_turbo | PASS — historical retained |
| wan_animate2 | **BLOCKED — secure CUDA import/binding** |
| wan_animate2_distilled | PASS — historical retained |
| wan22_5 | PASS — historical retained |
| ltx25 | PASS — historical retained; auxiliary publisher metadata integrity VERIFIED, not repeated |
| svd_xt | PASS — historical retained |
| indic_speak | PASS — historical retained |
| indicf5 | PASS model-free; actual CPU tensor PASS retained; trained waveform pending |
| indic_parler | PASS — historical retained |
| ace15 | PASS — historical retained |
| stable_audio_small | PASS — historical retained |

**১৭/১৮ হলো model-free acceptance, production বা artistic acceptance নয়।** Original Phase 2 checklist-এর source/asset integrity, per-component rights, real CUDA/kernel/precision/memory, secure trained model binding, applicable genuine inference/output QC এবং independent human acceptance সব পূরণ হয়নি। GPU purchase approved নয়; Phase 3 শুরু হয়নি। সব ২১ agent, Dashboard, Director/Script/QC/Producer gates ও selected models অক্ষত। Render/main/production/YouTube পরিবর্তন হয়নি।

পরবর্তী নতুন approval-এর জন্য concrete scope প্রস্তুত: **একবারের research-only trained Vocos decoder CPU forward**, 83 embedded decoder tensor, authored synthetic mel `[1,100,97]`, 24 kHz mono output সর্বোচ্চ ২ সেকেন্ড; wall 180s/CPU 120s/RSS 4 GiB, offline sandbox, zero retries। Human voice/reference/private script, speech generation, cloning, GPU ও new download নেই। এটি এখন চালানো হয়নি; model cache অনুপস্থিত এবং applicable rights/host/owner gates আগে পূরণ করতে হবে। Scope approval একাই runtime eligibility নয়। [Exact scope](verification/phase2_runtime_20261202/bounded-decoder-test-scope.json)। Current no-download restriction অপরিবর্তিত।

Resumable ledger: `verification/phase2_runtime_20261202/progress.json`। Full 18-profile matrix, license inventory, new test log, source review, exact branch binding ও host blockers একই directory-তে। Private final binding: `host-recovery-20261202-2e9fdb21/github-source-binding.json`; manifest: `github-runtime-manifest.json`। পুরোনো tensor completed task পুনরায় খুলবেন না; একই source/boot-এর সফল checks নতুন কারণে প্রয়োজন না হলে পুনরায় চালাবেন না।
