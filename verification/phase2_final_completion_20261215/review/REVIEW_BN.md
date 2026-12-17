# REDPAD — consolidated review package

**পূর্ণ Studio final acceptance-এর জন্য NOT READY।** এই package-এ কেবল পূর্বে তৈরি প্রকৃত fictional benchmark text আছে। নতুন inference নেই; missing audio/video/image-কে simulation দিয়ে পূরণ করা হয়নি।

Base feature commit: `16bc816180874cfde4ef5705ed64cd44f22ba514`। Source identities ও exact hashes [ARTIFACT_MANIFEST.json](ARTIFACT_MANIFEST.json)-এ আছে।

## বাস্তব samples

| Sample | কাজ | প্রকৃত সীমা |
|---|---|---|
| [story-foundation-v2](outputs/story-foundation-v2.txt) | story | Historical research; selected current model acceptance নয়; human review PENDING |
| [story-act1-v3](outputs/story-act1-v3.txt) | story | Historical research; selected current model acceptance নয়; human review PENDING |
| [story-act2-failed](outputs/story-act2-failed.txt) | story | Historical research; selected current model acceptance নয়; human review PENDING |
| [historical-qwen-natural_dialogue](outputs/historical-qwen-natural_dialogue.txt) | script | Historical research; selected current model acceptance নয়; human review PENDING |
| [historical-qwen-targeted_rewrite](outputs/historical-qwen-targeted_rewrite.txt) | script, director | Historical research; selected current model acceptance নয়; human review PENDING |
| [historical-qwen-causal_outline](outputs/historical-qwen-causal_outline.txt) | story | Historical research; selected current model acceptance নয়; human review PENDING |
| [historical-qwen-clean_abstention](outputs/historical-qwen-clean_abstention.txt) | qc, director | Historical research; selected current model acceptance নয়; human review PENDING |
| [historical-qwen-director_criticism](outputs/historical-qwen-director_criticism.txt) | qc, director | Historical research; selected current model acceptance নয়; human review PENDING |
| [historical-gemma-dialogue](outputs/historical-gemma-dialogue.txt) | script | Historical research; selected current model acceptance নয়; human review PENDING |
| [historical-gemma-director_plan](outputs/historical-gemma-director_plan.txt) | director | Historical research; selected current model acceptance নয়; human review PENDING |
| [historical-gemma-locked_camera_revision](outputs/historical-gemma-locked_camera_revision.txt) | director | Historical research; selected current model acceptance নয়; human review PENDING |
| [historical-gemma-source_questions](outputs/historical-gemma-source_questions.txt) | director | Historical research; selected current model acceptance নয়; human review PENDING |

Foundation v2/Act1 v3-এর structural handoff PASS; failed Act2-এর সাত findings অক্ষত। Act3/reflection নেই, তাই complete story/ending বা পূর্ণ15-criterion artistic verdict দেওয়া হয়নি। Story budget9/11; remaining2 থাকলেও recovery retry অনুমোদিত নয়। এই package কোনো retry করে না।

Qwen clean-abstention case-এ false-positive criticism ছিল; natural-dialogue case technical validation FAIL ছিল। Director planning response incomplete/contract FAIL। এগুলোও অপরিবর্তিত আছে। Hosted Gemma serving revision/settings অজানা, তাই controlled model ranking নয়।

## ২১-agent অবস্থা

| Agent | Current candidate | Genuine selected-runtime / creative acceptance |
|---|---|---|
| Director AI | `qwen35_27` | NOT VERIFIED / PENDING |
| Quality Control AI | `qwen35_27` | NOT VERIFIED / PENDING |
| Story AI | `qwen35_27` | NOT VERIFIED / PENDING |
| Script AI | `qwen35_27` | NOT VERIFIED / PENDING |
| Character AI | `qwen35_27` | NOT VERIFIED / PENDING |
| Art Director AI | `flux2_klein4` | NOT VERIFIED / PENDING |
| Location AI | `flux2_klein4` | NOT VERIFIED / PENDING |
| Costume Designer AI | `flux2_klein4` | NOT VERIFIED / PENDING |
| Storyboard AI | `flux2_klein4` | NOT VERIFIED / PENDING |
| Performance Director AI | `qwen35_27` | NOT VERIFIED / PENDING |
| Cinematographer AI | `qwen35_27` | NOT VERIFIED / PENDING |
| Motion & Physics AI | `wan_animate2` | NOT VERIFIED / PENDING |
| Video Generation AI | `wan22_5` | NOT VERIFIED / PENDING |
| Voice & Dialogue AI | `indic_speak` | NOT VERIFIED / PENDING |
| Continuity Supervisor AI | `qwen35_27` | NOT VERIFIED / PENDING |
| Music & SFX AI | `ace15` | NOT VERIFIED / PENDING |
| Editing & VFX AI | `qwen35_27` | NOT VERIFIED / PENDING |
| Production Manager AI | `qwen36_27` | NOT VERIFIED / PENDING |
| Growth AI | `qwen35_27` | NOT VERIFIED / PENDING |
| YouTube AI | `qwen35_9` | NOT VERIFIED / PENDING |
| Casting Director AI | `qwen35_27` | NOT VERIFIED / PENDING |

Full pins, responsibilities, dependency handoffs ও remaining gates: [21-agent-current.json](../21-agent-current.json)। Original historical20-agent matrix পরিবর্তন হয়নি।

## যা তৈরি হয়নি

- Complete integrated story-to-video demo: NOT GENERATED।
- Verified selected-model image/video output, Bengali TTS, lip-sync, music/SFX ও final export: এই package-এ নেই।
- নতুন human/expert score, independent QC recommendation বা owner approval: নেই।
- Synthetic decoder-এর পুরোনো technical waveform test Bengali speech বা music sample নয়।

## Review পদ্ধতি

১. প্রতিটি UTF-8 text খুলে exact quotation দিয়ে শক্তি/দুর্বলতা লিখুন। Original underscores/formatting অপরিবর্তিত। প্রতিটি sample-এর সংরক্ষিত exact input/settings [requests](requests/) folder-এ আছে।
২. চাইলে আগের anonymous writing packet ব্যবহার করুন: [writing reviewer packet](../../approved_gpu_writing/reviewer_packet/README_BN.md) এবং [Director packet](../../director_recovery_20261113/reviewer_packet/REVIEW.md)। Model identity জানা থাকলে review-কে blind বলা যাবে না।
৩. [OWNER_REVIEW.csv](OWNER_REVIEW.csv) এবং প্রয়োজনে [১৫-criterion Story form](STORY_15_CRITERION_REVIEW.csv) পূরণ করুন। Missing output-এর artistic rating NOT ASSESSABLE রাখুন। Blank form approval নয়; এটি approval controller-এ কোনো mutation করে না।
৪. পুরোনো text পছন্দ হওয়া current selected candidate, secure worker, voice consent বা integrated production approval দেয় না।

## Human approval checklist

- [ ] আমি যে actual artifact IDs ও hashes পড়েছি সেগুলো উল্লেখ করেছি।
- [ ] আমার reviewer identity/date ও independence/owner ভূমিকা স্পষ্ট।
- [ ] Causality, motivation, Bangladeshi dialogue, emotion, humor ও continuity বিষয়ে exact quote দিয়েছি।
- [ ] অসম্পূর্ণ ending/romance/full story/video/audio-কে NOT ASSESSABLE রেখেছি।
- [ ] প্রতিটি output-এর accept/revise/reject মতামত দিয়েছি; technical/software PASS থেকে artistic acceptance অনুমান করিনি।
- [ ] Voice/reference authorization ও commercial clearance-কে creative preference থেকে আলাদা রেখেছি।
- [ ] Final Studio acceptance দিইনি যতক্ষণ mandatory integrated/technical/security gates সম্পূর্ণ হয়নি।

Review status: PENDING। Production activation CLOSED। Phase3 NOT STARTED।
