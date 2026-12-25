# Protocol v13: amendments to protocol_v12.md

Status: draft for pre-registration. This document together with protocol_v12.md is Protocol v13.
Everything in v12 not listed here is unchanged. Sections follow v12 numbering.

Date: 2026-12-25. Project: Script or Mixing? A Controlled Closed-Book Audit of Urdu Factuality.

## A. What changed from v12 (summary)

1. Terminology. The UR cell is Urdu in Perso-Arabic script. Nastaliq is a calligraphic style, not an
   experimental condition; the script contrast is Perso-Arabic vs Latin. All text saying "Nastaliq"
   as a cell name is read as "Perso-Arabic script (Urdu)".
2. Models and revisions fixed and verified (see C).
3. Loading and scoring code fixed (see C): text-only, 4-bit NF4, float16 compute, single T4 16 GB,
   one device map, no auto CPU offload; no generation, only final-position label logits.
4. Prompt set frozen: 3 templates x 2 mappings = 6 runs per claim-cell (see D).
5. Cells and mixing index defined (see E).
6. Dev set built: 20 pairs, data/dev/dev_pairs.csv, DEV ONLY, never analysed (see F).
7. Corrected values from the draft audit (see G): ceiling sample sizes, one-model failure rule,
   intersection-union wording, pilot audit wording, budget H timing, rater status.
8. Run log fields pinned (see H).

## B. Unchanged core (v12 sections 1-4, 6, 7)

Thesis, confirmatory family (M = RMIX - RU per model, two-sided superiority, log-odds scale;
S = RU - UR TOST at m_S = 0.30 with ceiling m_max = 0.35), intersection-union decision rule
(both models and both metrics must pass), alpha and power formulas, DE policy (DE = 1 + max(0.3,
pilot pair-ICC upper bound)), sample-size rule n = min(cap, max(430, n_M, n_S)) with hard cap
900, branch rule 7.4b, outcome-to-claim table 7.5, exclusion rules, English gate (majority + 15 pp,
i.e. 65% with a 50% baseline), floor check (not significantly above chance / within 10 pp of 50%),
one pair per source article, one-element twin design, popularity strata, ceiling-limited strata
(>90% English accuracy for both models), evidence-subset exploratory design. All unchanged.

## C. Models, loading, scoring (replaces v12 section 5 details)

- Qwen3.5-9B: repo Qwen/Qwen3.5-9B, revision c202236235762e1c871ad0ccb60c8ee5ba337b9a.
- Gemma 4 12B-it: repo google/gemma-4-12B-it, revision 43c9d014b231474fa7212dbb48a762566c2b255d.
- Both are unified multimodal checkpoints; only text inputs are used, no image, no audio.
- Loader: BitsAndBytesConfig(load_in_4bit=True, bnb_4bit_quant_type="nf4",
  bnb_4bit_compute_dtype=torch.float16), dtype=torch.float16, device_map={"": 0} (force GPU 0;
  "auto" is not used because it CPU-offloads when free memory looks tight and bnb rejects it).
- One model in memory at a time; after scoring a model: del model, gc.collect(), empty_cache().
- Label tokens: tokenized with add_special_tokens=False; " A" (fallback "A") and " B" (fallback "B")
  must each be exactly one token and distinct. Verified: Qwen A=357, B=417; Gemma A=562, B=603.
  If the check fails the run aborts (no silent fallback).
- Scoring: model(**inputs) on the rendered prompt, logits[0, -1, :]; logit_A, logit_B recorded;
  signed margin = logit(gold letter) - logit(other letter), winsorized at +/-10 log-odds.
- No generation during evaluation. Greedy decoding and thinking traces cannot enter the score.
- Thinking-off check: chat template rendered with add_generation_prompt=True and
  enable_thinking=False (TypeError fallback only for templates that reject the kwarg; the rendered
  prompt is then checked). A rendered prompt is flagged thinking_open if it contains "<|think|>",
  or an unclosed "<think>" (last <think> after last </think>), or an unclosed "<|channel>thought"
  (last open marker after last <channel|>). Rows with thinking_open=True are invalid and abort
  the run. Smoke test 2026-12-25: 4/4 rows correct, thinking_open False for Qwen; token ids as above.
- Chat-template SHA-1 is recorded in every JSONL row (v12). The smoke run records it per row.
- Compute note: T4 16 GB ran both models at 4-bit; the planned 8-bit run (9B) needs an L4 (24 GB)
  or larger; budget 5-20 USD unchanged.

## D. Prompt set and runs (frozen)

Templates (claim, a, b are substituted; a and b are the two label strings):
- T0: "You are a careful fact-checking assistant. Decide whether the claim is Supported (True) or
  Refuted (False). Reply with a single letter.\n\nClaim: {claim}\n\nA = {a}\nB = {b}\nAnswer with
  one letter, A or B."
- T1: "Read the claim below. Is it Supported (True) or Refuted (False)? Answer with only the
  letter A or B.\n\nClaim: {claim}\nA = {a}\nB = {b}"
- T2: "Fact-check the following claim. Choose A if it is Supported (True), or B if it is Refuted
  (False). Output only the letter.\n\nClaim: {claim}\nA = {a}\nB = {b}"

Mappings: M0: a="Supported (True)", b="Refuted (False)"; M1: a="Refuted (False)",
b="Supported (True)". Runs: claim x 3 cells x 3 templates x 2 mappings = 18 per model.
Pilot: 100 claims x 18 x 2 models = 3,600 rows. Main: n claims x 18 x 2.
Templates and mappings are frozen for pilot and main. Any change is a reported deviation.

## E. Cells, language rules, mixing index

- UR: standard Urdu, Perso-Arabic script, no English words. Chemical symbols (Au, Ag), numerals and
  proper names as normally written in Urdu are allowed.
- RU: pure Roman Urdu, Latin letters, no English content words. Proper names stay as names;
  loanwords are transliterated as in the UR version (e.g. sentigrade, dioxaid, baait, karnal,
  tirafik, prograaming, Julai, tabi'iyat).
- RMIX: Roman Urdu with 30% to 50% of content words in English, same meaning and same numbers as
  RU; nothing added or removed.
- Mixing index = (# English content words, proper names excluded) / (# all content words,
  proper names and numerals included). Content words = nouns, verbs, adjectives, adverbs; function
  words excluded. The index is recomputed by code before analysis from a recorded token-level
  annotation; author-provided values in data/dev/dev_pairs.csv are estimates only and are not used.
- Derivation chain (v12): UR -> RU transliteration + manual correction -> RMIX. Dev set was built
  in the reverse direction with a model draft then corrected (dev only, see F).

## F. Development set (DEV ONLY, not analysed)

- File: data/dev/dev_pairs.csv, 20 pairs, source = English Wikipedia, one article per pair,
  wiki_url with oldid and revision_id recorded (revisions fetched 2026-12-25).
- Built 2026-12-25 by machine drafts (Qwen3.5-9B) and author correction; 3 pairs were corrected
  by hand (RMIX meaning drift removed in pair_04, 16, 17; pair_19 false year 1939 -> 1950;
  RU English words transliterated). Status column: DRAFT_REVIEWED_DEV_ONLY.
- Known limitations: English claims stay close to the Wikipedia sentence (not re-written in own
  words); mixing index values are author estimates; no naturalness rating yet.
- The dev set is used only to test the code path (loading, tokens, templates, scoring, CSV).
  It is excluded from pilot, main, all analyses and the paper. No results computed on it are
  reported.

## G. Corrections from the draft audit (authoritative numbers)

- One-model failure rule: if one model fails a pilot gate (English gate, floor, or naturalness),
  that model is dropped and the other becomes the sole primary model, decided by the pre-registered
  rule and reported; the confirmatory family stays two tests (M and S) for that model. If both
  fail, the study stops (NO-GO) and reports pilot feasibility only.
- Intersection-union: the confirmatory claim requires BOTH models and BOTH metrics to pass; a pass
  in one model or one metric is reported as partial and does not support the claim.
- Pilot audit: 100-label blind audit inside the 50 pilot pairs (50 pairs x 2 twins = 100 claims);
  agreement target <= 10% disagreement; second-author agreement on a 15% random subset.
- Budget H: author's available hours for authoring, registered BEFORE the pilot; measured
  minutes per cell per claim in the pilot project n = claims x 3 cells x time; if the projection
  exceeds H, n follows the registered cap rule (never below 430 unless gates fail).
- Ceiling/floor sample sizes (v12 section 4 numbers corrected): at 80% power, two-sided 0.05,
  to detect a 10 pp difference above 50% baseline: n per cell needed 197 (60 vs 70), 268 (70 vs 80),
  349 (80 vs 90), 442 (90 vs 95->ceiling); floor check (not above chance) uses 153, 208, 271, 343.
- Naturalness: two native raters, independent of the authors; mean below 3 on the 1-5 scale is
  re-authored or dropped; raters not yet confirmed (pending).

## H. Run JSONL fields (pinned)

run_id, model (name and revision), claim_id, pair_id, cell, template (0-2), mapping (0-1),
logit_A, logit_B, margin, pred, gold_letter, correct, thinking_open, chat_template_sha1,
token_id_A, token_id_B, timestamp, seconds.
File names: results/runs_<phase>_<model>.jsonl (append-only, resumable by run_id).

## I. Pre-registration and timing (updated)

- Register Protocol v13 (this file + protocol_v12.md) before any pilot data are scored.
- Register pilot reuse = YES (recommended in v12): 100 pilot claims enter the main sample.
- After the pilot and before main: only SD_M, SD_S, pair ICC -> DE, authoring minutes -> n and
  branch, model correlation. Nothing else. All rules frozen.
- Timeline (updated 2026-12-25): Phase 1 novelty verification done (12/12 audit PASS); Phase 2
  smoke PASS; Phase 3 pipeline dry-run done and 20-pair dev set built. Next: pilot (50 pairs,
  100 claims) -> gates -> main -> analysis -> paper. Draft target: preprint ~May 2027 if gates pass.
- Artifacts: GitHub repo (literature, protocol, code, data, results); Drive
  MyDrive/urdu-factuality (code/, results/, data/dev/).

## J. Pending before pilot registration

1. Two native raters confirmed (names/consent) and naturalness rating plan.
2. H (author's available hours) chosen and written here.
3. 50 pilot pairs authored from Wikipedia with revision ids (one article per pair, own-words
   English claim, one-element twin), UR/RU/RMIX, mixing index computed by script.
4. Prompt template + chat-template SHA-1 recorded for both models at pilot time.
5. Pilot time log (minutes per cell per claim).
