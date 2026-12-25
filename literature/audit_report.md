# Automated PDF audit

Run date: 2026-12-25

PRESENT/ABSENT only checks whether a string exists in extracted text; pypdf splits table cells, so ABSENT can be a false alarm. Check ABSENT items in the PDF viewer.

## U-MIRAGE (AbjadNLP 2026) [umirage] -> PASS
- Note: Paper says Perso-Arabic/standard Urdu, not Nastaliq. No 'single run' sentence; say 'no run variance or CIs reported'.
- Present: 2.26, temperature=0.1, Perso-Arabic, English medical

## RUAB (AbjadNLP 2026) [ruab] -> PASS
- Note: 400 intents x 3 conditions = 1,200; 7 models; no Perso-Arabic condition.
- Present: 400, 1,200, seven, 0.95, 0.78, 0.81, 0.30

## Unseen Harm (WOAH 2026) [unseen_harm] -> PASS
- Note: 5 LLMs, 6 datasets; instability 15.9-31.6%; missed 2.4-9.9%.
- Present: 15.9, 31.6, 2.4, 9.9, suggestive

## UrduFactCheck (Findings EMNLP 2025) [urdufactcheck] -> PASS
- Note: 1,006 claims (631+233+142); 12 LLMs on UrduFactQA; GPT-4O translation; says Urdu, not Nastaliq.
- Present: 1006, twelve, UrduFactQA, translat

## Token Cost Inequality (GEM 2026) [tci] -> PASS
- Note: Urdu 56.1 vs Roman 26.0 tokens under cl100k.
- Present: 56.1, 26.0, cl100k

## Urdu Idioms (Findings EMNLP 2026) [idioms] -> PASS
- Note: 4,000 aligned pairs; Perso-Arabic and Romanized; spelling inconsistency.
- Present: 4,000, Perso, Roman

## SWORD (arXiv 2609.09349, abstract) [sword] -> PASS
- Note: 8 languages; Wikidata perturbations; factual error rejection; no script/mixing.
- Present: Wikidata, distort, language

## Hinglish probing (arXiv 2609.22138, abstract) [hinglish] -> PASS
- Note: 5,674-item QA; 17,022 responses; 3 7-8B models; more hallucination on Hindi/Hinglish than English for matched facts.
- Present: 5,674, 17,022, hallucinat

## BanglaShield (arXiv 2610.24288, abstract) [banglashield] -> PASS
- Note: 10,245 prompts; 3 aligned forms; 6 LLMs; safety.
- Present: 10,245, aligned, code-mixed

## Script Sensitivity (SCSE 2026, abstract) [script_sensitivity] -> PASS
- Note: 24 LMs; Unicode/Romanized/mixed Sinhala; perplexity.
- Present: perplexity, Romanized, mixed

## Indi-RomCoM (arXiv 2606.30790, abstract) [indi_romcom] -> PASS
- Note: Romanized Indic-English; 3 mixing intensities; instruction following.
- Present: Romanized, mixing, instruction

## Raja 2026 (Zenodo preprint) [raja] -> PASS
- Note: 6 models; 250/register; 83.9/77.5/75.8; 63 errors, nearly half wrong labels; corrected ~89-91% every register.
- Present: 83.9, 77.5, 75.8, 63, 89
