# একবারের private Bengali TTS গবেষণা — reference জমার ফর্ম

এটি template; কোনো recording, actor consent বা human review সম্পন্ন নয়। মালিক শেষবার নিশ্চিত করেছেন reference/consent এখনও জমা নেই।

Existing private research Studio-র Producer reference workflow ব্যবহার করুন। Public repository, HF discussion, publisher demo voice বা Render production-এ recording পাঠাবেন না। Existing uploader-এর label: **Story, casting, location, audio or film references**। শুধু ফাইল দিলেই consent অনুমোদন হয় না; existing `VoiceConsents` review-ও লাগবে।

| দরকার | জমার শর্ত |
|---|---|
| Original recording | নিজের বা স্পষ্ট অনুমতিপ্রাপ্ত actor-এর ৪–৬ সেকেন্ডের মূল mono PCM16, ২৪ kHz WAV; নীরব/কাটা/অন্যের কণ্ঠ নয় |
| Verbatim transcript | recording-এ প্রকৃতপক্ষে বলা প্রত্যেকটি শব্দ; অনুমান বা automatic ASR নয় |
| Actor ID | actual approved actor identity; template থেকে বানানো হবে না |
| Reference ID/version | existing private reference store-এ audio জমার পরে পাওয়া ID/version ও original hash |
| Consent document | actor-এর ঐ নির্দিষ্ট reference voice দিয়ে একবার private research TTS/voice-cloning evaluation-এর অনুমতি; model voice identity ব্যবহারের উদ্দেশ্য স্পষ্ট থাকবে |
| Actual task binding | reference/document version, actor, actual task ID/revision, transcript hash; proposal ID alone যথেষ্ট নয় |
| Human confirmation | existing VoiceConsents-এ human confirmation; revocation ও staleness checks অক্ষত |

Reference-এর সম্ভাব্য কথা: “সকাল থেকে আকাশে মেঘ জমেছে। আমরা কিছুক্ষণ বাড়িতে অপেক্ষা করব।” ভিন্নভাবে বললে প্রকৃত transcript-ই দিতে হবে। Template বাক্যকে recording হিসেবে ধরা হবে না।

একবারের target output অপরিবর্তিত: “আজ বিকেলে আমরা নদীর ধারে যাব। তুমি সময়মতো এসো।” Research job budget ০/১; reference/consent পাওয়া গেলেও secure CUDA/runtime/limits gates যাচাই না করে reserve বা launch করা যাবে না।
