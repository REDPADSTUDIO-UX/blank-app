# Phase 2 receiver recovery — ২২ ডিসেম্বর ২০২৬

Latest remote feature HEAD `31f4b18944e85614eff4a452e01a289a582e9a23` থেকে কাজ চালানো হয়েছে। আগের unknown partial-upload state এখন সরাসরি receiver filesystem থেকে নিষ্পত্তি হয়েছে। **Phase 2 এখনও BLOCKED; 17/18 model-free PASS ও 21-agent architecture অক্ষত।**

| কাজ | এই session-এর প্রকৃত ফল |
|---|---|
| Browser / Cloud Shell | বিদ্যমান Chrome ও authenticated Modal session উদ্ধার; Cloud Shell-এর lost-connection alert-এর পরে একবার normal Reconnect সফল। |
| Receiver inspection | Existing owner-private canonical directory `0700`, UID matches, parent symlink নেই। আগের ZIP/partial match, reference-v2 এবং TTS reservation—সব absent। |
| Replacement boot security | Boot `9859de22-8ffc-454f-8022-94c6bfd6384e`-এ Bubblewrap ছিল না। Cached official package ও exact source hashes যাচাই করে restore; unchanged boundary probe-এ **16 checks PASS, exit0**। Private-read denial, read-only input, confined output, network denial, timeout, cancellation, controller-loss cleanup—দুই existing worker-এ যাচাই। এটি GPU বা model-profile acceptance নয়। |
| Private transfer | খালি receiver ও recovered terminal নিশ্চিত করার পরে official Upload dialog-এ exact v2 ZIP নির্বাচন এবং **একবার** submit। আবার **Transferred 0 items; Failed**, বিস্তারিত কেবল **Error: Failed**। Retry button চাপা হয়নি। পরে filesystem আবার পরীক্ষা: ZIP/partial নেই, binding নেই, reservation নেই। |
| Modal current allowance | Reload করা authenticated account UI: **$1 free compute credit, $1 usage cap (Set by Modal), $0 usage / $0 charge**। Cap বাড়াতে payment method চায়; কোনো change করা হয়নি। GPU quota10, usage0; quota actual allocation নয়। |
| Actual output | নতুন model call/download/forward/audio/video/music0। Human creative acceptance হয়নি। |

Security log SHA256: `8c78bc59a89014de4c7f7e2e519094bed42f0c3e8bba1aa7cc82c3b793b264a0`; private receipt `phase2-canonical-20261222-9859de22/kernel-result.json`। পুরোনো accepted profiles, 447-tensor test, decoder forward বা unchanged failed GPU-host probes পুনরাবৃত্তি হয়নি।

## Consent এবং budget

Owner-confirmed reference, existing task/consent/prepared IDs ও sealed v2 snapshot সংরক্ষিত। নতুন recording/confirmation লাগবে না। Exact ZIP **744468 bytes**, SHA256 `da24d501690bc57a4e9417a3b748a2c2b8fbb6ef66be4b371944b566305b933c`। Private voice/DB/transcript/ZIP Git-এ নেই। Canonical binding PASS দাবি করা হয়নি।

TTS **0/1**, old synthetic decoder **1/1 consumed**, Story **9/11**—অপরিবর্তিত; Story retry authorized নয়। Reservation absent মানে ঐতিহাসিক budget reset নয়। LTX authoritative checksum ও অন্য historical evidence অপরিবর্তিত।

## Modal eligibility এবং পরবর্তী বাধা

Official [resources](https://modal.com/docs/guide/sandbox-resources), [network](https://modal.com/docs/guide/sandbox-networking), [budgets](https://modal.com/docs/guide/budgets) আবার পড়া হয়েছে। GPU sandbox gVisor-only; default public outbound বন্ধ করতে explicit `block_network=True` দরকার। Budget docs-এ usage cap ও net-charge spend limit পৃথক; default net limit usage minus credits। Current displayed $1/$1 থেকে default net limit0 **inference**, account-level enforced execution proof নয়। UI-তে আলাদা custom net-limit control পাওয়া যায়নি।

Vendor documentation বা quota REDPAD security equivalence প্রমাণ করে না। Exact SDK/image/source/ABI, filesystem/process/network guarantees এবং controller-loss cleanup-এর actual acceptance বাকি। Existing [pilot approval boundary](verification/phase2_secure_alternatives_20261215/managed-sandbox-approval-boundary.json) ও [mandatory equivalence contract](verification/phase2_secure_alternatives_20261215/equivalence-acceptance-contract.json) অপরিবর্তিত। নতুন sandbox/token/image/GPU তৈরি হয়নি। নতুন resource/equivalent architecture pilot-এর পৃথক owner approval এবং exact reviewed binding ছাড়া compute নয়।

Native Wan ও IndicF5 TTS secure CUDA host ছাড়া BLOCKED। Cloud Shell-এর current NVIDIA device count0। Commercial provenance clearance, trained output QC এবং independent listening/creative review পৃথক বাকি। Phase 3 শুরু হয়নি।

## সুনির্দিষ্ট resume

1. Official Cloud Shell UI-তে owner-assisted exact sealed v2 ZIP transfer দরকার; extension file selection সফল হলেও provider transfer ব্যর্থ। Manual transfer-এর আগেও receiver inspect, existing verified file থাকলে reuse। Upload-policy workaround নয়।
2. Delivery হলে full size/SHA256, safe member integrity, canonical source/consent binding যাচাই; existing IDs ও one-job root অপরিবর্তিত রাখতে হবে।
3. Modal-এর exact pilot configuration/security/resource approval পূরণ হলে কেবল model-free equivalence পরীক্ষা; GPU/TTS-এর mandatory gates পৃথক। বর্তমান unchanged CPU boot probe আবার নয়।

[Receiver/transfer receipt](verification/phase2_receiver_resume_20261222/receiver-and-transfer.json), [current-boot security](verification/phase2_receiver_resume_20261222/current-boot-security.json), [Modal account/eligibility](verification/phase2_receiver_resume_20261222/modal-live-eligibility.json), [central continuation](verification/phase2_receiver_resume_20261222/progress.json)।

Save-এর আগে Render তিন service-এ autoDeploy=no, trigger=off, previews=off read-only যাচাই; কোনো production action নয়। Application source, security backend, main ও Dashboard পরিবর্তন নেই।
