# Script or Mixing? A Controlled Closed-Book Audit of Urdu Factuality
FINAL protocol, v12 (22 Dec 2026). Supersedes v11; FROZEN for pre-registration (second review).
v11 + second-review fixes (the review was written against the v8.1 four-cell note; items already
settled in v6-v11 are restated in Section 0):
(1) thesis neutralised: "which factor, if any"; no "mixing, not script" claim, no gap assumed;
(2) task and memorisation wording fixed: closed-book binary claim verification (Supported /
    Refuted twins, A/B label tokens); English-known facts with headroom are REQUIRED;
    no contamination exclusion;
(3) one pair per source article; the cluster is the twin pair (the 6 runs are not a cluster);
(4) cap guidance: 430 is the baseline; 430-600 is the realistic first-project range; 900 only
    if pilot-measured authoring time allows;
(5) small effects (0.9-1.6 pp, as in U-MIRAGE) are not ruled out by m_S; stated in Section 9;
(6) thinking mode verified off and chat-template hash recorded (code/run_eval.py); pilot reuse
    recommended = yes;
(7) related work: RUAB (Jamil & Rafi, AbjadNLP 2026) added as closest design prior art
    (safety); Ghaib now cited from the WOAH 2026 Anthology version; target degree MS AI.
No results yet.

## 0. Reconciliation table (v6 vs the v8.x intermediate notes vs final)
| Item | v6 (design of record) | v8.x intermediate notes | FINAL v12 decision |
|---|---|---|---|
| Cells | 3: UR (Nastaliq, pure), RU (Latin, pure), RMIX (Latin, Urdu + English content words) | 4: added UMIX (Nastaliq + English) | v6 3 cells. UMIX retired; the bidi-isolate rule (U+2068...U+2069) is not needed and is kept only as a note for any future 4-cell extension. |
| Contrasts | Primary M = RMIX - RU (script held Latin); secondary S = RU - UR (mixing held pure); RMIX - UR confounded, not interpreted | S and M as averages over two differences | v6 contrasts. M is the confirmatory contrast; S is the secondary equivalence contrast. |
| Unit and n | 430 claims = 215 minimal pairs; sample rule capped at 600 claims | 700 items | 430 claims baseline; hard ceiling 900 claims (450 pairs). After pilot: cap = min(900, feasible n from measured authoring time and the pre-registered hours budget); n = min(cap, max(430, n_M, n_S)). |
| Metrics | Co-primary accuracy and signed margin; both models and both metrics must pass | accuracy primary; signed margin secondary (v8.3-v9) | v10-v11: SIGNED MARGIN primary (log-odds, winsorized +/-10); accuracy secondary (pp, descriptive). One scale (log-odds) carries the confirmatory claim. FROZEN. Accuracy becomes primary ONLY under the pre-registered pilot-SD branch rule (7.4b). |
| DE | Numbers assume DE = 1 (TOST 7.9 pp at 430; superiority MDE 6.8 pp at 80%; 0.156 x SD) | DE = 1 + max(0.3, pilot ICC upper bound), floor 1.3 | DE floor 1.3 kept. Consequence: v6 numbers shift (Section 6); at q = 25% (sigma 0.5), 430 gives TOST margin 9.04 pp, so the sample rule pushes n up to 600 (7.66 pp). |
| Target effect | Success bar: mixing > 8 pp; "cannot detect effects below about 6-8 pp" | delta_min = 5 pp (4-cell) | v12: delta_min = 0.30 log-odds (logistic conversion: about 4.4 pp at an 80% baseline, 2.4 pp at 90%); S equivalence margin m_S = 0.30 log-odds, acceptance ceiling m_max = 0.35 log-odds. At cap 600, DE 1.3, SD 2.0: M MDE = 0.336 log-odds (about 4.8 pp at 80% baseline); fallback TOST on M at +/-0.30 log-odds. Branch B (if pilot SD_M > 2.19 at DE 1.3): accuracy primary, delta_min = m_S = m_max = 8 pp. Effects smaller than m_S (e.g., 0.9-1.6 pp in U-MIRAGE) are NOT ruled out. |
| Prompt/runs | English prompt, A=True, B=False, constrained single-letter tokens A/B, 3 templates, greedy temp 0 | 2 option mappings added | Keep v6 prompt; retain A/B mapping counterbalancing (A=True/B=False and A=False/B=True): 3 templates x 2 mappings = 6 runs per claim-cell. |
| Conversion | n/a | none | v11: one logistic rule, P' = sigmoid(logit(P) + mu); pp values labelled approximate at a stated baseline; accuracy never enters a Branch A formula. |
| Branch rule | n/a | none | v11: Branch A (log-odds) if n_M <= 900; Branch B (accuracy, 8 pp margins) if n_M > 900. Decided once from pilot SD_M and DE only. |
| Task wording | closed-book binary claim verification, A=True/B=False letter tokens | "factual QA"; "answers unlikely to be memorised" (v8.1 note) | v12: closed-book binary claim verification (Supported/Refuted twins; single-letter A/B tokens; no generated text). English-known facts with headroom are REQUIRED for a within-item contrast; memorisation is not a confound; no contamination exclusion. |
| Clustering / DE | pairs (T/F twins) | runs treated as clusters | v12: cluster = twin pair (2 claims from the same sentence). The 6 runs per claim-cell are averaged within the item and are NOT a cluster. One pair per source article removes article-level clustering. DE = 1 + max(0.3, pilot pair-ICC upper bound); DE=1 is used only if the upper bound supports it (the 0.3 floor is conservative). |

## 1. Topic, thesis and why it survived
Working title: "Script or Mixing? A Controlled Closed-Book Audit of Urdu Factuality".
One-line thesis (v12, neutral): Hold Wikipedia-sourced claims constant as Supported/Refuted
minimal pairs across Urdu Nastaliq (UR), pure Roman Urdu (RU), and Urdu-English mixed text
(RMIX), and ask which factor, if any, accounts for script-linked differences in verification:
estimate the mixing contrast M = RMIX - RU (script held Latin) and bound the script contrast
S = RU - UR (mixing held pure) on the item-level signed margin. No existence or direction of
a gap is assumed; neither contrast is assumed to be the cause; small effects (0.9-1.6 pp as
reported in U-MIRAGE) are not ruled out.
- Gap tier C: no 2026 paper (to our knowledge; full search pending) reports a parallel
  minimal-pair factuality benchmark that separates script (Nastaliq vs Roman) from mixing; the
  framing is a measurement question, stated plainly in the paper.
- Occupancy: the LUMS group (U-MIRAGE, DR-RAG) is active; scoop risk is real. RUAB (AbjadNLP
  2026; Jamil & Rafi) is the closest design prior art: a semantically aligned English /
  mixed Roman Urdu / pure Roman Urdu benchmark in the safety domain (no Nastaliq condition,
  no factuality). Adjacent works (PunjabiSafetyBench, BanglaShield, PakLegalQA) use the same
  template in safety/legal domains, not factuality.
- Portfolio: this is the primary topic; backup on NO-GO is the PRIMEAPE script-presentation
  extension or a tool-calling probe.

## 2. Verified evidence (from v6; model hashes re-checked on the HF API 22 Dec 2026)
| Work | Verified fact | Implication |
|---|---|---|
| U-MIRAGE (AbjadNLP 2026) | Zero-shot Roman minus Urdu: +1.61, -2.26 (Gemini), +0.74, +1.22, +0.99, +0.87 pp; CoT: +0.88 to +5.86 pp. Single run, temperature 0.1, no CIs. Both Urdu variants retain English medical terms. Quantization threshold inconsistent (text says <2B, limitations says 2B; Table 4 Gemma 2 2B quantized 42.03/32.46/31.24). | Script effect ~1 pp zero-shot, confounded by mixing, not testable as superiority. The premise is weak. |
| UrduFactCheck (Findings of EMNLP 2025, 2025.findings-emnlp.1240, arXiv 2505.15063) | 1,006 claims (233 + 631 + 142); GPT-4o translation plus dual native review; labels inherited from English sources; binary True/False; no evidence passages, no NEI. Table 4 has only Random, Always True, Always False, Factool with retrieval. Section 5.4 evaluates 12 LLMs on UrduFactQA closed-book. (Paper existence and venue re-checked 22 Dec 2026; per-split counts from v6.) | Closed-book Urdu factuality is not new. No LLM-only closed-book claim verification baseline. Urdu text is translation, not native authorship. |
| RUAB (Jamil & Rafi, AbjadNLP 2026, 2026.abjadnlp-1.37, pp. 295-300) | Safety, not factuality. 400 safety-relevant intents in 4 categories, each in 3 semantically aligned forms: English (EN), mixed Roman Urdu (RU-MIX), purely transliterated Roman Urdu (RU-PURE); 1,200 inputs; 7 models; macro safety recall. Recall degrades under code-switched and transliterated inputs (passive suicidal ideation: GPT-3.5 Turbo 0.95 EN -> 0.78 RU-MIX; Claude Haiku 0.81 -> 0.30). No Nastaliq condition. (PDF read directly, 22 Dec 2026.) | Closest design prior art for the mixing contrast (RU-MIX vs RU-PURE); leaves the Nastaliq-vs-Roman script contrast and factuality open. |
| Unseen Harm (WOAH 2026, Anthology 2026.woah-1.6, pp. 49-62; authors F. Kara-Isitt, S. Khosla, S. Swift) | Label instability 15.9% to 31.6% between Urdu script and English translation, hate speech; Missed-in-Urdu 2.4-9.9%. PDF p.7 (print p.55), paragraph before Section 4.4: Latin-script transliteration "does seem to narrow the cross-script gap relative to Nastaliq" but is "suggestive rather than conclusive" (one dataset per condition). The arXiv version (2608.24191) has a different title and author list; cite the Anthology version. | Not a direct estimate for this task, but argues for planning discordance at 20% to 30%. |
| Licenses | BingCheck repo: no license. Factcheck-GPT repo: Apache-2.0 (README says code license). FacTool repo: Apache-2.0. UrduFactCheck repo: GPL-3.0, no separate data license. | Upstream chain not releasable, hence clean-room items. |
| Wikipedia | Text is CC BY-SA 4.0 (co-licensed with GFDL); copyright covers expression, not ideas. | Derived claim text released under CC BY-SA 4.0 with attribution and change notice, not CC BY 4.0. |
| Models (HF API + model cards, 22 Dec 2026) | Qwen3.5-9B: 9,653,104,368 params, sha c202236235762e1c871ad0ccb60c8ee5ba337b9a, created 27 Feb 2026, Apache-2.0. Gemma 4 12B-it: 11,959,730,224 params, sha 43c9d014b231474fa7212dbb48a762566c2b255d, created 23 May 2026, Apache-2.0. Both multimodal unified checkpoints. Both cards document configurable thinking (Qwen3.5 thinks by default; enable_thinking=False). | Text-only use; thinking off is checked in the runner (Section 5) and the chat-template hash is recorded. |

## 3. Task and cells (v12)
- Task (v12, definition of record): closed-book binary claim verification. Each item is one
  claim about a single Wikipedia fact; the model answers whether the claim is Supported (True)
  or Refuted (False) by emitting one label letter, A or B. No answer text is generated and no
  answer string is matched (this is not open-ended QA). The prompt is English; A = True,
  B = False is counterbalanced with A = False, B = True. Three paraphrased templates run on
  all items, template as a fixed factor. Only the logits of the two label tokens are scored.
- Memorisation (v12): items must be facts that English-reading models can plausibly know, with
  headroom: the English reference condition must clear the English gate (Section 4), and
  strata where both models exceed 90% English accuracy are ceiling-limited (Section 4).
  Memorisation is required for the within-item contrast (Supported vs Refuted twins); it is
  not a confound and no contamination exclusion is applied.
- Cells: UR (Nastaliq, pure Urdu), RU (Latin, pure Urdu), RMIX (Latin, Urdu with English
  content words). English source claims only for the English gate.
- Contrasts: primary = RMIX minus RU (mixing, script held Latin); secondary = RU minus UR
  (script, mixing held pure). RMIX vs UR is confounded and not interpreted.

## 4. Items (v6 + v9 + v12 decisions)
- 430 claims = 215 minimal pairs. Each pair: one True and one False claim differing in exactly
  one element of the same type, near and plausible. Pair-level accuracy is secondary.
- One pair per source article (v12): a Wikipedia article contributes at most one pair. This
  removes article-level clustering; the only remaining cluster is the twin pair. Items are
  never selected or dropped on target-language (UR/RU/RMIX) accuracy; English accuracy may
  define the gate and ceiling strata only.
- Source: Wikipedia sentences, clean-room; revision ID and URL recorded. English claim written
  in our own words from one sentence; True matches, False contradicts one element.
- Filters: single fact, time-insensitive, non-opinion, no numeric ambiguity.
- Popularity strata: pageview-based head/tail thresholds fixed before sampling. Items are not
  selected or dropped on target-model accuracy.
- Ceiling-limited strata (v9 adaptation): if a stratum exceeds 90% English accuracy for both
  models, it is marked ceiling-limited; no accuracy-based confirmatory claim is made there,
  and only a descriptive signed-margin summary is reported.
- Derivation chain: UR native -> RU transliteration plus manual correction -> RMIX with 30% to
  50% content words in English, mixing index recorded. 100-item natural-spelling ablation with
  a second speaker. Two native raters score naturalness 1 to 5; mean below 3 is re-authored or
  dropped.
- Quality: 100-label blind audit; 15% second-author agreement; English gate (majority + 15 pp;
  for balanced pairs this means 65% when the baseline is 50%); floor check (within 10 pp of
  50% or not significantly above chance, i.e. not significantly above chance).
- Pilot gates (100 claims = 50 pairs, feasibility only): both models pass the English gate (or
  one passes as the sole primary); no cell floor-limited; audit disagreement <= 10%; measured
  authoring time (all cells) projects to <= H hours for the planned n (H = registered budget;
  at 5 min per cell per claim, 430 claims = 107.5 h and 600 claims = 150 h). The effect
  estimate is NOT a pilot gate: at 100 claims, DE 1.3, SD 2.0 the MDE is about 0.82 log-odds,
  so the pilot only calibrates SD, DE, time and the branch. Register before the pilot so that
  only sample-size recalibration happens afterwards.
- Pre-register whether the 100 pilot claims are reused in the main sample or disjoint.

## 5. Models and compute (v6 + v12)
- Qwen3.5-9B and Gemma 4 12B-it, text only, revision hashes recorded (above), thinking mode off.
- 4-bit for both on a 16 GB T4; at least one 8-bit run (9B at 8-bit fits a T4; 12B at 8-bit
  needs a 24 GB L4 or larger). Budget about 5 to 20 USD for an L4 or A100.
- 12B BF16 is about 24 GB, 9B BF16 about 18 GB; a T4 16 GB cannot run BF16.
- Calls per model: 1 claim x 3 cells x 6 runs = 18; 430 claims = 7,740; 600 claims = 10,800;
  pilot 100 claims = 1,800.
- Thinking mode (v12, pinned and checked): Qwen3.5-9B thinks by default (model card) and
  Gemma 4 12B-it has a configurable reasoning mode; both document enable_thinking=False. The
  runner (code/run_eval.py) renders the chat template with enable_thinking=False, raises if
  the rendered prompt still contains a thinking token (<|think|> or an open <think> suffix)
  instead of falling back silently, and records the chat-template SHA-1 hash in every JSONL
  row. No generation is performed: only the logits of the A/B label tokens at the final prompt
  position are scored, so greedy decoding and thinking traces cannot interfere with scoring.

## 6. Outcomes and metrics (v12)
- PRIMARY (confirmatory): signed margin = log p(gold letter) - log p(other letter), in log-odds,
  winsorized at +/-10 log-odds (v6), averaged over 6 runs (3 templates x 2 mappings) per
  claim-cell. Item-level signed margin per claim; contrasts M and S on this scale.
- SECONDARY (descriptive, no confirmatory claim): accuracy on the claim's gold label (0/1 per
  response, cell accuracy per claim = mean over 6 runs) in percentage points; pair-level
  accuracy; all reported with CIs.
- Why: accuracy is the signed margin dichotomised; it discards information and is far noisier.
  At cap 600, DE 1.3, q = 25% (sigma 0.5) the accuracy MDE is 8.39 pp; the signed margin at the
  same n, DE 1.3, SD 2.0 has MDE 0.336 log-odds, about 4.8 pp at an 80% baseline. The primary
  scale is log-odds; every confirmatory formula below is in log-odds, and pp values are
  descriptive translations using the observed baseline.
- Conversion rule (the ONLY one used in the paper): P' = sigmoid(logit(P) + mu), i.e. a margin
  shift mu is added on the log-odds scale of the binary correct/incorrect answer.
  At baseline P = 0.80: 0.30 -> 4.4 pp; 0.336 -> 4.8 pp; 0.274 -> 4.0 pp; 0.35 -> 5.0 pp.
  At P = 0.90: 0.30 -> 2.4 pp; 0.336 -> 2.6 pp. At P = 0.50: 0.30 -> 7.4 pp; 0.336 -> 8.3 pp.
  Caveat: this assumes every item's margin shifts by mu. Items with very large margins barely
  move, so the observed accuracy change is usually smaller than the translation. Write
  "approximately, at an 80% baseline" whenever a pp value is given; never use a pp value in
  a hypothesis, power formula or decision rule in Branch A. Accuracy stays descriptive.

## 7. Statistical plan (v12, all confirmatory formulas in log-odds; Branch B in pp)
7.1 Confirmatory family and direction rule.
- Confirmatory family = exactly two tests: M (= RMIX - RU) in each model, two-sided superiority
  (H0: M = 0 vs H1: M != 0), alpha = 0.05 each, on the item-level signed margin.
- Joint family power target 90%: per-test power 95% gives 0.95^2 = 90.25% independent; positive
  cross-model correlation raises it. Report simulated joint power after the pilot.
- Direction rule: confirmatory claim ONLY if both models are significant in the SAME direction.
  Both significant with opposite signs = model-dependent heterogeneity (exploratory). One model
  significant only = exploratory ("signal in one model"). Neither -> Section 7.5 fallback.
  (Allowing "at least one model" would give 1 - 0.95^2 = 9.75% under the null.)
- S (= RU - UR) equivalence is SECONDARY (TOST); 4-test joint power is not the confirmatory
  calculation (per-test 95% on 4 tests = 81.5% independent, reference only).

7.2 M (confirmatory, signed margin) power: two-sided superiority.
- n_M = (z_{1-alpha/2} + z_{1-beta})^2 * SD_M^2 * DE / delta_min^2, per model.
- Per-test power 95% (beta = 0.05): z = 1.96 + 1.645 = 3.605.
- delta_min = 0.30 log-odds: the smallest mixing effect of scientific interest on this scale
  (logistic conversion, Section 6: about 4.4 pp at an 80% baseline and 2.4 pp at 90%; below
  this the effect is too small to change benchmark conclusions). SD_M is measured in the
  pilot; v6 illustration SD = 2.0.
- Required n (claims) at delta 0.30, per-test 95% power, DE = 1.0 / 1.3 / 1.34:
    SD 1.5:  325 / 422 / 435
    SD 2.0:  578 / 751 / 774
    SD 2.5:  902 / 1173 / 1209
- M MDE (log-odds) at per-test 95% power, DE = 1.3, SD = 1.5 / 2.0 / 2.5:
    n=600: 0.252 / 0.336 / 0.419
    n=750: 0.225 / 0.300 / 0.375
    n=900: 0.206 / 0.274 / 0.343
- For comparison only: accuracy primary at cap 600, sigma 0.5, DE 1.3 had MDE 8.39 pp.

7.3 S (secondary) equivalence: TOST on the signed margin.
- TOST, one-sided alpha = 0.05 per test; power = 2*Phi(margin/SE - 1.645) - 1; 90% power needs
  margin/SE = 3.290.
- Margin (log-odds) at 90% TOST power, DE = 1.3, SD_S = 1.5 / 2.0 / 2.5:
    n=430: 0.271 / 0.362 / 0.452
    n=600: 0.230 / 0.306 / 0.383
    n=750: 0.205 / 0.274 / 0.342
    n=900: 0.188 / 0.250 / 0.313
- Registered margin m_S = 0.30 log-odds; acceptance ceiling m_max = 0.35 log-odds. If the
  margin achievable at the final n exceeds m_max, drop the equivalence claim and report S
  descriptively with its CI.
- Required n for TOST margin 0.30 at 90% power, DE = 1.3: SD 1.5 -> 352; SD 2.0 -> 625;
  SD 2.5 -> 977.
- DE policy (v12 clarification): the unit of clustering is the twin pair (Supported and
  Refuted claims built from the same sentence; 2 claims per pair). The 6 runs per claim-cell
  are averaged within the item and are NOT a cluster. With one pair per source article there
  is no article-level clustering. DE = 1 + max(0.3, pilot pair-ICC upper bound), never below
  1.3. If the pilot pair-ICC upper bound is below 0.3, the floor 0.3 is conservative.
  Reference only (accuracy scale, not Branch A), 90% TOST margin at n = 430 in pp for
  sigma = 0.30 / 0.35 / 0.40 / 0.45: DE = 1.3: 5.4 / 6.3 / 7.2 / 8.1; DE = 1.0: 4.8 / 5.6 /
  6.3 / 7.1.

7.4 Sample-size rule and adaptive cap.
- Pre-register the authoring hours budget H (your own available hours; e.g., 190 h). After the pilot, measure minutes per
  cell-claim (all stages) and set feasible_n = floor(H*60 / minutes_per_claim).
- cap = min(900, max(430, feasible_n)); hard ceiling 900 claims.
- n = min(cap, max(430, n_M, n_S)), with n_M from 7.2 and n_S from 7.3 using pilot SD and DE.
- If n_M or n_S exceeds the cap: n = cap; report the MDE and the achievable TOST margin at cap.
  If the achievable margin exceeds m_max = 0.35 log-odds, drop the equivalence claim.
  (When the cap binds below n_M a no-decision gap opens between the superiority and TOST
  regions; see 7.5 for its size.)
- Cap guidance (v12): 430 claims is the baseline and the floor; 430-600 is the realistic range
  for a part-time first project; 750-900 only if pilot-measured authoring time allows. Nothing
  in the design requires more than 430. Note the arithmetic: at n = 430, SD_S = 2.0, DE 1.3
  the achievable S TOST margin is 0.362 log-odds, above m_max 0.35, so the equivalence claim
  would be dropped; n_S = 625 is what brings it to 0.30. The adaptive rule exists for exactly
  this reason.

7.4b Branch rule (registered; pilot-SD and DE only, never an effect estimate).
- Branch A (default; signed margin primary) is used if n_M from 7.2, computed with pilot SD_M
  and DE, is <= 900.
- Branch B (accuracy primary fallback) is used if n_M > 900. Equivalent thresholds:
  SD_M > 2.19 at DE 1.3; SD_M > 2.16 at DE 1.34; in general SD_M > 0.30*sqrt(900/(3.605^2*DE)).
  n_M by SD (DE 1.3, delta 0.30): 2.5 -> 1173; 3.0 -> 1689; 3.5 -> 2300; 4.0 -> 3004.
  Why: the accuracy scale is bounded (sigma <= 0.5), the signed-margin SD is not; if the pilot
  shows a large SD, the log-odds scale cannot reach delta_min within the 900 ceiling, so the
  pre-registered accuracy design takes over.
- Branch B (the v9 accuracy design, fully specified here):
  primary outcome = accuracy (pp) on the gold label, cell accuracy per claim averaged over 6
  runs; delta_min = 8 pp; M = RMIX - RU two-sided superiority, per model, 95% per-test power
  (z = 3.605); S = RU - UR TOST margin m_S = 8 pp at 90% power (z = 3.290); acceptance ceiling
  m_max = 8 pp; fallback TOST on M at +/-8 pp if M is not significant; same direction rule,
  same outcome-to-claim table with pp in place of log-odds.
  n_M = (3.605*sigma_M/0.08)^2*DE; n_S = (3.290*sigma_S/0.08)^2*DE.
  At sigma 0.5, DE 1.3: n_M = 660, n_S = 550. At sigma 0.45, DE 1.3: n_M = 535, n_S = 445.
  Accuracy MDE at per-test 95% power, DE 1.3, sigma 0.5: n = 430 9.91 pp; 600 8.39; 750 7.50;
  900 6.85. TOST margin at 90% power: n = 430 9.04 pp; 600 7.66; 750 6.85; 900 6.25.
  (sigma 0.45: MDE 8.92 / 7.55 / 6.75 / 6.17; TOST 8.14 / 6.89 / 6.16 / 5.63 at 430/600/750/900.)
  n = min(cap, max(430, n_M, n_S)) as in 7.4; if DE is so high that n_M exceeds 900, n = cap and
  the MDE at cap is reported.
- The branch is chosen ONCE after the pilot. Both branches are registered here, so the choice
  is not a protocol deviation. If the pilot ICC makes DE > 1.3 the same formulas apply with the
  higher DE.

7.5 Outcome-to-claim table (registered; Branch A shown; Branch B is identical with pp).
| Outcome | Pre-registered statement |
|---|---|
| M significant in both models, same sign | Confirmatory claim: "code-mixing changed the signed verification margin by [estimate] log-odds (95% CI ...) in both models." |
| M significant in one model only | Exploratory: "signal in model X; not confirmed in model Y." No confirmatory claim. |
| M significant in both, opposite signs | "Model-dependent"; exploratory, reported separately. |
| M not significant | Report the 90% CI; run the pre-registered fallback TOST on M at +/-0.30 log-odds (same data, labelled secondary). If the CI lies inside +/-0.30: "no mixing effect larger than 0.30 log-odds (approximately 4.4 pp at an 80% baseline, 2.4 pp at a 90% baseline)." Otherwise: "inconclusive; CI is [..]." |
| S TOST passes at m_S | "Script contrast bounded within +/-m_S log-odds (secondary)." |
| S TOST fails | Report S with its CI; no equivalence claim. |
Fallback TOST on M at +/-0.30, DE 1.3, SD 2.0: power 88.5% at n=600, 95.0% at n=750, 97.9% at
n=900 (per model).

Honest power statement (registered wording; replaces any "guaranteed clear answer" phrasing).
- A clear answer is likely when the true M is near zero (the fallback TOST passes) or at least
  delta_min (superiority). It is NOT guaranteed for every effect size.
- At the design point n = n_M (e.g., n=750, SD 2.0, DE 1.3) the superiority region
  (|estimate| > 1.96*SE) and the TOST pass region (|estimate| < m_S - 1.645*SE) meet exactly
  (both boundaries at 0.163 log-odds), so the outcome is always one of the two. Per-test power
  is split: true M = 0.10 -> 22% superior / 78% bounded; 0.15 -> 44% / 56%; 0.20 -> 67% / 33%;
  0.25 -> 85% / 15%; 0.30 -> 95% / 5%; 0.35 -> 99% / 1%.
- When the cap binds below n_M (e.g., n=600, SD 2.0, DE 1.3), a gap opens: the probability
  that neither test is decisive is about 12% at M=0.10, 15% at 0.15, 14% at 0.20, 10% at 0.25.
- In that case the paper reports "inconclusive" with the estimate and its CI. No decisive
  result is promised for every possible effect.

7.6 Analysis.
- Item-clustered bootstrap; McNemar/permutation tests on accuracy; mixed-effects model with
  item, pair and stratum random effects; per-model estimates primary, model average
  descriptive only. In Branch A all confirmatory inference is on the signed margin (7.1-7.4);
  accuracy and pair-level accuracy are descriptive. In Branch B the same tests are run on
  accuracy (7.4b); the signed margin is then descriptive.
- Checks: template and mapping effects; popularity stratum as covariate; sensitivity with and
  without audit-flagged items, floor/ceiling items, ceiling-limited strata and reused pilot
  items.

7.7 Pre-registration timing.
- Registered BEFORE the pilot: hypotheses, confirmatory family and direction rule, contrasts,
  formulas, delta_min = 0.30 log-odds, m_S = 0.30, m_max = 0.35, DE policy, gates (English
  majority + 15 pp, floor check, blind naturalness, pilot gates), strata, audit plan, hard
  ceiling 900 and cap rule, hours budget H, fallback TOST, outcome-to-claim table, exclusion
  rules, analysis plan.
- After the pilot and before the main data: only pilot inputs (SD_M, SD_S, ICC -> DE, model
  correlation, minutes per claim) are entered; branch, n, cap and margin follow from the
  registered formulas. No rule changes after the pilot. Recommended: register pilot reuse =
  YES (saves 100 claims of authoring; only nuisance parameters are re-estimated, never the
  effect).
- FREEZE (v11; unchanged in v12). The primary outcome is the signed margin because it uses the continuous
  log-odds information; accuracy is the same data dichotomised (Section 6). This choice is
  final. The only permitted switch is the Branch A/B rule in 7.4b, which uses pilot SD_M and
  DE only. After the pilot: branch, n, cap and margin follow from the registered formulas; no
  other change (outcome, delta_min, m_S, m_max, tests, direction rule, alpha) is allowed. Any
  later change is reported as a deviation with date and reason.

## 8. Evidence subset (exploratory, v6)
- 100 items, claim in UR/RU/RMIX, evidence in the same variant or in English, 1 to 2 sentences,
  native-corrected.
- Tests whether evidence changes the pattern and how much English evidence inflates RMIX
  through lexical overlap. Not part of the primary decision.

## 9. What the paper can and cannot claim (v6, updated for v12)
Can claim:
- A minimal-pair, clean-room, closed-book benchmark isolating script and mixing.
- An estimate of the code-mixing effect on the signed verification margin with script held
  constant (M = RMIX - RU), with a pp translation at the observed baseline (descriptive),
  "approximately, at [baseline]% baseline". If Branch B applies, the same estimands on
  accuracy (pp).
- A descriptive bound on the Roman vs Nastaliq script effect (S = RU - UR, secondary TOST in
  log-odds) and an audit showing the U-MIRAGE claim (0.9 to 1.6 pp zero-shot, one reversal,
  single run, no CIs, both variants mixed) does not separate script from mixing.
- An exploratory evidence-language ablation.
Cannot claim:
- First closed-book Urdu factuality evaluation (UrduFactQA already did 12 LLMs).
- Superiority of Roman Urdu.
- Detection of effects below the pilot-determined MDE (illustratively 0.336 log-odds at 600
  claims, about 4.8 pp at 80% baseline); "no effect" only as "no effect larger than [MDE]",
  or, when the fallback TOST passes, "no effect larger than 0.30 log-odds". A decisive result
  is not guaranteed at intermediate effects or when the cap binds (7.5).
- Generalization beyond the two tested models or causal claims about tokenizers.
- That "mixing, not script" explains a factuality gap: no gap is assumed and neither contrast
  is assumed to be the cause; the paper reports the two contrasts.
- Effects smaller than the margin: at m_S = 0.30 log-odds the bound is about 4.4 pp at an
  80% baseline, 3.4 pp at 85%, and 2.4 pp at a 90% baseline. Effects of the size U-MIRAGE
  reports (0.9-1.6 pp) are not ruled out, and the equivalence claim does not exclude them.
Limitations (v6 + v12): pure English-free Roman Urdu may be less natural than everyday
Pakistani Roman Urdu; transliteration-derived RU may read mechanically; label truth depends
on the Wikipedia revision; English facts may be memorized, which is required for the
within-item contrast (Supported vs Refuted twins) and is not treated as contamination.

## 10. Related work (verified; v6 + 22 Dec 2026 check)
| # | Title | Year | Authors | Key Finding | Link |
|---|---|---|---|---|---|
| 1 | Does Script Matter? Evaluating LLMs for Urdu Sentiment across Nastaliq, Roman Urdu, and Code-Switched Text | 2026 | Raja (Zenodo preprint, DOI 10.5281/zenodo.22729907) | 250 examples/register from THREE different corpora (p.2, Section III: "comparisons across registers are only approximate"); p.7 (Section VIII): "the cleanest fix would be to transliterate a single dataset into all three forms"; Roman 83.9%, Nastaliq 77.5%, mixed 75.8%; 63 audited errors, 49% wrong gold labels; code-switched set political (MultiSenti), 54% wrong-label rate among 13 audited items | https://zenodo.org/records/22729907 |
| 2 | Code-Switching as a Safety Failure Mode in Large Language Models: An Empirical Study of Roman Urdu across English, Mixed, and Transliteration-Only Inputs | 2026 | Jamil, Rafi (AbjadNLP 2026, pp. 295-300) | RUAB: 400 safety intents x 3 semantically aligned conditions (English, RU-MIX, RU-PURE) = 1,200 inputs; 7 LLMs; safety recall degrades under code-switched and transliterated inputs (passive suicidal ideation: GPT-3.5 Turbo 0.95 -> 0.78; Claude Haiku 0.81 -> 0.30); no Nastaliq condition. Closest design prior art for the mixing contrast; safety, not factuality | https://aclanthology.org/2026.abjadnlp-1.37/ |
| 3 | Unseen Harm: Measuring Cross-Script Safety Inconsistency with "Missed-in-Urdu" Scores in LLM Hate Speech Detection | 2026 | Kara-Isitt, Khosla, Swift (WOAH 2026, pp. 49-62) | Hate-speech safety, not factuality. Abstract: 5 LLMs, 6 datasets; label instability 15.9% (Gemini 2.5 Flash) to 31.6% (Qwen-2.5); Missed-in-Urdu 2.4-9.9%. PDF p.7 (print p.55), paragraph before Section 4.4: Latin-script transliteration "does seem to narrow the cross-script gap relative to Nastaliq" but is "suggestive rather than conclusive" (one dataset per condition) | https://aclanthology.org/2026.woah-1.6/ |
| 4 | UrduFactCheck: An Agentic Fact-Checking Framework for Urdu with Evidence Boosting and Benchmarking | 2025 | Ahmad et al. (Findings of EMNLP 2025, pp. 22788-22802) | UrduFactBench (claim verification) + UrduFactQA; 1,006 claims (233 + 631 + 142, per v6); GPT-4o translation + dual native review; binary True/False; no evidence passages, no NEI; Section 5.4 evaluates 12 LLMs on UrduFactQA closed-book; no LLM-only closed-book claim-verification baseline | https://aclanthology.org/2025.findings-emnlp.1240/ |
| 5 | U-MIRAGE: Benchmarking Chain-of-Thought Reasoning for Urdu Medical QA | 2026 | Faheem, Ullah, Hammad, Hassan, Ayub, Karim (AbjadNLP 2026, pp. 453-460) | Medical QA; 6 LLMs (open models 0.5B-3B); Roman Urdu improves 0.9% to 1.6% over standard Urdu across models; exception Gemini 2.0 Flash Lite; zero-shot per-model: +1.61, -2.26 (Gemini), +0.74, +1.22, +0.99, +0.87 pp; CoT +0.88 to +5.86 pp; single run, temperature 0.1, no CIs; both variants retain English medical terms | https://aclanthology.org/2026.abjadnlp-1.55/ |
| 6 | Token Cost Inequality: Measuring Tokenization Disparities Across Scripts in Roman Urdu and Urdu | 2026 | Jamil, Rafi, Yu (GEM 2026, pp. 563-573) | "Under cl100k tokenization, native Urdu consumes 56.1 tokens on average while Roman Urdu requires only 26.0"; disparities vary strongly by tokenizer (cl100k, mT5, ByT5) | https://aclanthology.org/2026.gem-main.54/ |
| 7 | Evaluating Large Language Models on Urdu Idioms | 2026 | Khan, Akter (Findings of EMNLP 2026) | 4,000 aligned Urdu-English idiom-sentence pairs in Perso-Arabic and Romanized Urdu; lack of standardised Roman orthography causes substantial challenges for consistency and idiom-span detection | https://aclanthology.org/2026.findings-emnlp.1181/ |

Novelty wording (v12): do NOT write "first" until the full search is done. Closest prior art:
RUAB (safety; parallel EN / RU-MIX / RU-PURE; no Nastaliq; recall) and DSM (sentiment; three
non-parallel corpora; calls for transliterating a single dataset into all three forms). Our
contribution is a parallel minimal-pair factuality benchmark with a Nastaliq condition and a
signed-margin contrast that separates mixing from script.

## 11. Labour, timeline, verdict (v12)
- Authoring labour (updated): about 5 min per cell per claim (UR authoring, RU transliteration,
  RMIX mixing), UNVERIFIED; measured in the pilot (time_ur_min, time_ru_min, time_rmix_min)
  and used for feasible_n. Projection: 430 claims = 430 x 3 x 5 min = 107.5 h; 600 = 150 h;
  750 = 187.5 h; 900 = 225 h. Add verification, naturalness rating and audit time
  (time_verify_min) on top. v6's 60-100 h assumed fewer cells/minutes per claim and no longer
  applies. At 8-10 h/week, 750-900 claims is 5-6 months of part-time work; this is why the cap
  is adaptive and the pilot-measured time decides it.
- Scope guidance (v12): 430 claims is the baseline and is enough for the design; 430-600 is
  the realistic first-project range. 900 is a ceiling for the case where the pilot shows
  authoring is fast; it is not a target. Target degree: MS AI (application materials should
  say MS AI, not MPhil).
- Analysis and writing: 40-60 h (unchanged estimate).
- Timeline: Jan 2027 start -> pilot ~Feb, registered protocol and main runs ~Mar-Apr, preprint
  ~May 2027 if the pilot gates pass. 2027 intake deadlines are earlier, so this cycle's
  deliverables: pilot results, registered protocol, public repo, manuscript in progress. Not
  an accepted paper.
- Scoop risk: LUMS group active; monthly arXiv/Anthology check.
- If pilot gates fail: tool-calling backup or PRIMEAPE pivot.
- Honest verdict: the probability that the true mixing effect exceeds delta_min is unknown;
  the pilot SD decides the branch and n, and the outcome table (7.5) says what each result
  will mean. There is no guaranteed decisive answer at intermediate effects or when the cap
  binds. If M is large: short paper/workshop reporting the mixing contrast for these two
  models. If M is near zero: resource + equivalence bound + audit, workshop-level. If
  inconclusive: honest "inconclusive" report with CI and MDE. The paper does not assert that
  mixing rather than script explains a gap; it reports M and bounds S.
- Authors' roles (v6 + v9): UR authoring; transliteration; RMIX mixing; naturalness rating (two
  native raters, independent of authors); 100-label blind audit (independent); English gate;
  model runs and analysis code; writing. Named owner and time log per role; authors do not
  rate or audit their own items.

## 12. Verified vs pending
Verified by me (PDF/HF read directly): DSM quotes p.2 and p.7; its three-corpus design, models,
accuracy numbers; Ghaib abstract numbers and the p.7 transliteration quote (WOAH 2026 Anthology
PDF, 2026.woah-1.6, pp. 49-62; authors Kara-Isitt, Khosla, Swift); RUAB design, numbers 400
intents x 3 conditions = 1,200 inputs, 7 models, recall examples (AbjadNLP 2026 Anthology PDF,
2026.abjadnlp-1.37, pp. 295-300; authors Jamil, Rafi); U-MIRAGE 0.9-1.6%; token counts 56.1 vs
26.0 (cl100k); idioms paper; Qwen3.5-9B and Gemma 4 12B-it repos, hashes, licenses, param
counts (HF API, 22 Dec 2026) and configurable thinking modes (model cards, 22 Dec 2026);
UrduFactCheck paper/venue.
From v6, not re-verified in this session: UrduFactCheck split counts (233+631+142) and Section
5.4/Table 4 details; U-MIRAGE per-model numbers and quantization threshold; repository
licenses (BingCheck, Factcheck-GPT, FacTool, UrduFactCheck).
v11 checks (22 Dec 2026, Python): logistic conversion table (0.30 -> 4.37 pp, 0.336 -> 4.84 pp
at 80% baseline; 2.39 / 2.64 pp at 90%); SD thresholds 2.19 (DE 1.3) and 2.16 (DE 1.34) for
n_M = 900; n_M by SD 2.5/3.0/3.5/4.0 = 1173/1689/2300/3004; Branch B n_M = 660, n_S = 550 at
sigma 0.5 DE 1.3; accuracy MDE and TOST margins at 430/600/750/900; grid at n=750 SD 2.0 DE 1.3
(superiority / TOST: 0.10 22.5/77.5; 0.15 43.7/56.2; 0.20 67.1/32.9; 0.25 85.1/14.8); gap at
n=600 SD 2.0 DE 1.3 (12% at 0.10, 15% at 0.15, 14% at 0.20, 10% at 0.25). v12 checks: logistic
pp equivalents at baseline 85% (0.30 -> 3.44 pp) and 95% (0.30 -> 1.23 pp); DE table at n=430
(DE 1.0: 4.76/5.55/6.35/7.14 pp; DE 1.3: 5.43/6.33/7.24/8.14 pp for sigma .30/.35/.40/.45);
S TOST margin at n=430, SD 2.0, DE 1.3 = 0.362 log-odds (> m_max 0.35, so the equivalence claim
would be dropped at the 430 floor).
Pending: full literature search (ACL Anthology, arXiv, Semantic Scholar; queries "Roman Urdu",
"Nastaliq", "code-mixed Urdu", "Urdu script" x "factuality", "claim verification", "True/False
verification", "hallucination"); authoring time; blind naturalness ratings; 100-label audit;
pilot data. Pilot reuse decision: recommended YES (register before the pilot).
