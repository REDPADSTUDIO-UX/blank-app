# REDPAD — actual reference consent registration, ১৭ ডিসেম্বর ২০২৬

Latest remote/local feature checkpoint `79771f6fa8ff56050b7d71a2f12e36de8697056e` থেকে কাজ হয়েছে। **Phase 2 এখনও BLOCKED; Phase 3 শুরু হয়নি।**

## প্রকৃত নতুন registration

মালিক5.20s exact candidate-এর own-voice identity, শুরু/শেষ সম্পূর্ণ থাকা এবং একবারের private noncommercial IndicF5 evaluation-এর অনুমতি দিয়েছেন। প্রথম message-এর unfilled transcript placeholder ব্যবহার করা হয়নি; পরের মালিক-প্রদত্ত প্রকৃত segment transcript privately সংরক্ষণ করে নিবন্ধন হয়েছে। পুরোনো13.8s original transcript ও rejected WAV-এর history বদলায়নি।

Existing `References`, `VoiceConsents`, `SharedServices` এবং reference-intake APIs ব্যবহার করে নতুন owner-private local reference-v2 staging-এ:

- Actual task/revision0, exact audio/document reference versions, actor ও transcript hash-এ বাঁধা **একটি VoiceConsents record** তৈরি।
- `VoiceConsents.require` এবং বর্তমান prepared offline request retrieval **PASS**; actual private DB-তে task1/consent-review1। Fake consent/mock permission নয়।
- Target utterance, seed1234 এবং existing proposal identity অপরিবর্তিত। TTS submit/native worker/model loader চালানো হয়নি।
- Old rejected reference এখনও **archived version2**; stale consent পুনরুজ্জীবিত হয়নি।

Selected candidate SHA256: `4a8a030bcc2407b2b41bab0dc78d7594e21d57b65ca2aebf5c665e061b937075`। Owner-confirmed segment transcript SHA256: `ba40b12495296a21a6ae29d66e212da0eb47b0b9e3360f8449c35a2b4e2469e5`। Actual transcript, consent/task IDs, declaration, DB এবং recording private রাখা হয়েছে। Owner-এর actual consent receipt private saved files-এও সংরক্ষিত। [Safe actual registration evidence](verification/phase2_voice_consent_20261217/actual-registration-safe.json)।

**সীমা:** এটি local research staging-এর প্রকৃত consent/preparation; canonical private Cloud Shell/GPU worker-এ transfer, exact source/runtime binding বা launch acceptance নয়। Canonical one-job ledger সরানো/নকল/রিসেট করা হয়নি। নতুন prepared task পুরোনো failed reference-এর immutable pin ভেঙে পুনর্ব্যবহার করে না; একই single-job authorization-এর future canonical reservation gate এখনও বাধ্যতামূলক। Owner self-declaration-কে biometric verification বা independent listening/creative approval বলা হয়নি।

## প্রমাণিত CPU input defect সংশোধন

Intake আগে nonempty confirmation-form instruction-কে transcript হিসেবে গ্রহণ করতে পারত। প্রকৃত user message-এ এমন placeholder আসায় authored-fixture-only নতুন targeted regression দিয়ে defect পুনরুৎপাদন হয়েছে: প্রথম run FAIL। দুই exact published form sentinel-এর জন্য fail-closed rejection যোগ করেছি, যা directory/DB/consent তৈরির আগেই চলে। Actual Bengali transcript rewrite/normalization, ASR বা automated meaning approval যোগ হয়নি।

সংশোধনের পরে **১টি নতুন distinct test,২subcase PASS**। Red/green দুই run-কে দুই independent test হিসেবে গণনা করা হয়নি। পুরোনো successful suite আবার চালানো হয়নি; নতুন প্রকৃত valid consent/prepared request-ও সফল হয়েছে। [Regression evidence](verification/phase2_voice_consent_20261217/regression-evidence.json), [actual test log](verification/phase2_voice_consent_20261217/placeholder-regression.txt)।

## Runtime ও budget

Existing Cloud Shell-এ read-only receipt: একই boot `e77ca99e-ed1d-463f-a3b3-dbeb948ac85d`, canonical owner authorization আছে, `tts-reservation.json` নেই, NVIDIA device0। একই boot-এর accepted16 security checks আবার হয়নি। [Runtime status](verification/phase2_voice_consent_20261217/runtime-status.json)।

TTS **0/1 reserved/submitted**; এক job বাকি। Synthetic decoder **1/1 consumed**; পুনরাবৃত্তি নেই। Story **9/11**, retry authorization নেই। Model-free acceptance **17/18**,21-agent architecture এবং LTX authoritative checksum evidence অক্ষত। নতুন weights download/model inference0।

Modal এখনও GitHub-এর **Authorize Modal** page-এ; displayed scope **Email addresses (read-only)**। সাময়িক disabled button-কে সফল authorization ধরা হয়নি; পরের actual page-এ button আবার enabled। Agent final permission চাপেনি। Account allowance/zero-net-spend, approved equivalent sandbox ও secure CUDA এখনও যাচাই বাকি। Existing unchanged failed GPU-host probes পুনরাবৃত্তি হয়নি।

পরবর্তী execution: owner completes official Modal OAuth → actual allowance/zero-cost/security eligibility → legitimate private reference/consent transfer ও canonical exact binding → সব runtime/rights/resources gates পাস হলে একবারের approved Bengali TTS। Native Wan import-only একই secure CUDA blocker-এ আছে। নতুন generated Bengali audio এখনও নেই; সেটি তৈরি হলে technical QC ও মালিকের listening review হবে। Existing partial historical text review packet অক্ষত।

Source change শুধু private intake-এর placeholder rejection ও targeted regression। Production isolation, Dashboard, model selection বা runtime source বদলায়নি। Render autoDeploy/trigger/previews off যাচাই; main/production/deploy/publishing/paid resource অপরিবর্তিত। Full mandatory Phase2 acceptance ছাড়া Phase3 নয়।
