# Gap statement

## 1. What is established

Recent work shows that written form can change model behaviour on Urdu. U-MIRAGE (Faheem et al., AbjadNLP 2026) compares standard Urdu in Perso-Arabic script with Roman Urdu on medical multiple-choice QA and reports Roman Urdu higher for five of six models (+0.74 to +1.61 points), with Gemini 2.0 Flash Lite lower (-2.26); three of the six models are quantized small models with near-floor accuracy, and the paper reports no run-to-run variance or confidence intervals. Both Urdu variants retain English medical terms, so script and mixing are not separated. RUAB (Jamil and Rafi, AbjadNLP 2026) controls meaning across English, mixed Roman Urdu, and pure transliterated Roman Urdu for 400 safety intents and reports safety-recall drops, with no Perso-Arabic condition. Unseen Harm (Kara-Isitt, Khosla and Swift, WOAH 2026) reports cross-script label instability of 15.9-31.6% and Missed-in-Urdu rates of 2.4-9.9% for hate speech, with one dataset per condition and a result the authors call suggestive. UrduFactCheck (Ahmad et al., Findings of EMNLP 2025) provides 1,006 Urdu-script claims and evaluates twelve LLMs on UrduFactQA, using one written form. Raja (2026, Zenodo preprint) compares six models on 250 sentiment examples per register from three different corpora; after auditing 63 errors and correcting wrong gold labels, the author reports accuracy closer to 89-91% in every register.

## 2. What is missing

In the sources reviewed to date, we did not find a study that holds the same facts constant as Supported/Refuted minimal pairs in Perso-Arabic Urdu, pure Roman Urdu, and mixed Roman Urdu, and asks models to verify them closed-book, estimating the mixing contrast (RMIX - RU) and the script contrast (RU - UR) separately. The literature search is ongoing. We do not claim to be first.

## 3. What this study adds

This study builds a matched-pair, clean-room benchmark with one pair per Wikipedia article, native-speaker validation, and a registered analysis plan. It estimates the mixing effect on verification accuracy with script held Latin, bounds the script contrast with mixing held pure, and releases the construction procedure, code, and items where the licence allows. The study is limited to two open-weight models, one task, and a moderate item set of a few hundred pairs.
