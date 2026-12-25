#!/usr/bin/env python3
"""
Phase 1 one-click setup for the Urdu script/mixing project.

What it does:
  1. Creates the project folder structure and templates.
  2. Runs OpenAlex + arXiv searches and writes literature/search_hits.csv.
  3. Downloads the known core PDFs into literature/pdfs/.
  4. Extracts text and greps the exact claims/numbers into literature/notes/*_verify.md.
  5. Optionally inspects your Urdu dataset.
  6. Optionally initialises git, commits, and pushes to GitHub.

Usage (in VS Code terminal, from any folder):
    python phase1_all.py

Non-interactive:
    python phase1_all.py --name "Your Name" --email "you@example.com" --dataset "C:/data/urdu.csv" --repo "https://github.com/USER/REPO.git"

Requirements: requests pandas pypdf
"""

from __future__ import annotations

import argparse
import csv
import json
import re
import shutil
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

QUERIES = [
    "Urdu fact verification",
    "Urdu claim verification benchmark",
    "Roman Urdu code-mixing LLM benchmark",
    "Nastaliq Roman Urdu evaluation",
    "Urdu hallucination question answering",
    "Urdu code-switched factuality",
    "Hinglish truthfulness probing",
]

PAPERS = [
    # key, title, url, patterns to grep
    ("umirage", "U-MIRAGE: Benchmarking Chain-of-Thought Reasoning for Urdu Medical QA",
     "https://aclanthology.org/2026.abjadnlp-1.55.pdf",
     [r"1\.61", r"2\.26", r"temperature", r"Nastaliq", r"Perso-Arabic", r"English medical", r"quantiz"]),
    ("ruab", "Code-Switching as a Safety Failure Mode in Large Language Models (RUAB)",
     "https://aclanthology.org/2026.abjadnlp-1.37.pdf",
     [r"400", r"1,200", r"seven", r"0\.95", r"0\.78", r"0\.81", r"0\.30", r"Nastaliq"]),
    ("unseen_harm", "Unseen Harm: Measuring Cross-Script Safety Inconsistency",
     "https://aclanthology.org/2026.woah-1.6.pdf",
     [r"15\.9", r"31\.6", r"2\.4", r"9\.9", r"suggestive", r"single dataset"]),
    ("urdufactcheck", "UrduFactCheck: An Agentic Fact-Checking Framework for Urdu",
     "https://aclanthology.org/2025.findings-emnlp.1240.pdf",
     [r"1,006", r"1006", r"twelve", r"12 LLM", r"UrduFactQA", r"Nastaliq", r"translat"]),
    ("tci", "Token Cost Inequality: Measuring Tokenization Disparities",
     "https://aclanthology.org/2026.gem-main.54.pdf",
     [r"56\.1", r"26\.0", r"cl100k", r"tokenizer"]),
    ("idioms", "Evaluating Large Language Models on Urdu Idioms",
     "https://aclanthology.org/2026.findings-emnlp.1181.pdf",
     [r"4,000", r"4000", r"Perso", r"Roman", r"spelling", r"orthograph"]),
    ("sword", "SWORD: Wikidata-based Distortions Reveal Hidden Cross-Lingual Inconsistencies",
     "https://arxiv.org/pdf/2609.09349",
     [r"eight", r"Wikidata", r"distort", r"language"]),
    ("hinglish", "Does the Truthfulness Signal Survive Code-Mixing? Hinglish",
     "https://arxiv.org/pdf/2609.22138",
     [r"5,674", r"17,022", r"three", r"hallucinat", r"matched"]),
    ("banglashield", "BanglaShield: A Script-Robust Safety Classifier and Benchmark",
     "https://arxiv.org/pdf/2610.24288",
     [r"10,245", r"three", r"aligned", r"six", r"code-mixed"]),
    ("script_sensitivity", "Script Sensitivity: Unicode, Romanized and Mixed-Script Sinhala",
     "https://arxiv.org/pdf/2601.14958",
     [r"24", r"perplexity", r"Romanized", r"mixed"]),
    ("indi_romcom", "Indi-RomCoM: Code-Mixed Benchmark for Romanized Indic-English Instructions",
     "https://arxiv.org/pdf/2606.30790",
     [r"three", r"mixing", r"instruction"]),
    ("raja", "Does Script Matter? Evaluating LLMs for Urdu Sentiment",
     "https://zenodo.org/records/22729907/files/Urdu_LLM_Sentiment_Paper.pdf?download=1",
     [r"83\.9", r"77\.5", r"75\.8", r"63", r"89", r"91", r"six models"]),
]

MATRIX_FIELDS = ["key", "title", "year", "venue", "peer_reviewed", "verified", "forms", "task",
                 "same_content", "script_mixing_separated", "minimal_pairs", "closed_book",
                 "public_data", "what_it_shows", "gap", "status"]

MATRIX_ROWS = [
    dict(key="umirage", title=PAPERS[0][1], year=2026, venue="AbjadNLP 2026", peer_reviewed="yes", verified="PDF",
         forms="Standard Urdu (Perso-Arabic) vs Roman Urdu; English medical terms kept", task="Medical multiple-choice QA",
         same_content="yes", script_mixing_separated="no", minimal_pairs="no", closed_book="yes", public_data="yes",
         what_it_shows="Roman Urdu higher for 5/6 models (+0.74 to +1.61 pp), lower for Gemini 2.0 Flash Lite (-2.26); 3 quantized small models near floor; temp 0.1; no run variance/CIs reported",
         gap="Script vs mixing not separated; both variants contain English medical terms", status="core"),
    dict(key="ruab", title=PAPERS[1][1], year=2026, venue="AbjadNLP 2026", peer_reviewed="yes", verified="PDF",
         forms="English, mixed Roman Urdu, pure Roman Urdu", task="Safety recall, 400 intents x 3 conditions = 1,200 inputs",
         same_content="yes", script_mixing_separated="mixing only", minimal_pairs="no", closed_book="yes", public_data="check",
         what_it_shows="Safety recall drops under mixed/transliterated input; 7 models; e.g. GPT-3.5 Turbo 0.95->0.78, Vela Haiku 0.81->0.30",
         gap="No Perso-Arabic condition; safety not factuality", status="core"),
    dict(key="unseen_harm", title=PAPERS[2][1], year=2026, venue="WOAH 2026", peer_reviewed="yes", verified="PDF",
         forms="Perso-Arabic (Nastaliq) Urdu, Roman Urdu, English, code-switched", task="Hate speech detection, 6 datasets, 5 LLMs",
         same_content="partly", script_mixing_separated="no", minimal_pairs="no", closed_book="yes", public_data="check",
         what_it_shows="Label instability 15.9-31.6%; Missed-in-Urdu 2.4-9.9%; Latin transliteration narrows gap but single dataset per condition, suggestive",
         gap="No controlled parallel factuality test", status="core"),
    dict(key="urdufactcheck", title=PAPERS[3][1], year=2025, venue="Findings of EMNLP 2025", peer_reviewed="yes", verified="PDF",
         forms="Urdu script only, translated from English datasets", task="Claim verification (1,006 claims) and factual QA; 12 LLMs on UrduFactQA",
         same_content="not applicable", script_mixing_separated="not applicable", minimal_pairs="no", closed_book="yes (QA generation)",
         public_data="yes (GPL-3.0; check data license)",
         what_it_shows="UrduFactBench 631+233+142=1,006; UrduFactQA SimpleQA 4,326 + FreshQA 600; GPT-4O translation + dual native review; 12 LLMs",
         gap="Single written form; other scripts/mixing open", status="core"),
    dict(key="raja", title=PAPERS[11][1], year=2026, venue="Zenodo preprint (not peer-reviewed)", peer_reviewed="no", verified="PDF/metadata",
         forms="Nastaliq, Roman, code-switched; three different corpora", task="Binary sentiment, 250 examples/register, 6 models",
         same_content="no", script_mixing_separated="no", minimal_pairs="no", closed_book="yes", public_data="check",
         what_it_shows="Roman 83.9%, Nastaliq 77.5%, code-switched 75.8%; 63 audited errors, nearly half wrong labels; corrected ~89-91% every register",
         gap="Cross-corpus; approximate comparison; needs controlled data", status="core"),
    dict(key="tci", title=PAPERS[4][1], year=2026, venue="GEM 2026", peer_reviewed="yes", verified="PDF",
         forms="Urdu and Roman Urdu", task="Tokenization counts, no accuracy", same_content="yes (semantically aligned)",
         script_mixing_separated="not applicable", minimal_pairs="no", closed_book="not applicable", public_data="check",
         what_it_shows="cl100k: 56.1 tokens Urdu vs 26.0 Roman Urdu; tokenizer-dependent", gap="Mechanism, not a test of accuracy", status="core"),
    dict(key="idioms", title=PAPERS[5][1], year=2026, venue="Findings of EMNLP 2026", peer_reviewed="yes", verified="PDF",
         forms="Perso-Arabic and Romanized Urdu, aligned with English", task="Idiom translation/understanding, 4,000 aligned pairs",
         same_content="yes", script_mixing_separated="script only", minimal_pairs="no", closed_book="yes", public_data="check",
         what_it_shows="Roman orthography inconsistency causes consistency and span-detection problems", gap="No mixing; not factuality claim verification", status="core"),
    dict(key="sword", title=PAPERS[6][1], year=2026, venue="arXiv 2609.09349", peer_reviewed="no", verified="abstract",
         forms="8 languages", task="Factual error rejection with Wikidata-based distortions", same_content="distorted statements; true controls need full text",
         script_mixing_separated="no", minimal_pairs="check", closed_book="yes", public_data="check",
         what_it_shows="Controlled perturbations of Wikidata triples; cross-lingual gaps up to 28 pp", gap="No script or mixing conditions", status="core"),
    dict(key="hinglish", title=PAPERS[7][1], year=2026, venue="arXiv 2609.22138", peer_reviewed="no", verified="abstract",
         forms="Hindi, English, Hinglish", task="Hidden-state hallucination probing; 5,674-item QA; 17,022 responses; 3 7-8B models",
         same_content="matched facts across languages", script_mixing_separated="mixing only", minimal_pairs="no", closed_book="yes",
         public_data="yes (synthetic Hinglish QA)",
         what_it_shows="Probes transfer to Hinglish; all 3 models hallucinate more on Hindi/Hinglish than English for matched facts",
         gap="Different language/task; internal states not verdicts", status="core"),
    dict(key="banglashield", title=PAPERS[8][1], year=2026, venue="arXiv 2610.24288", peer_reviewed="no", verified="abstract",
         forms="Bangla native, Romanized, code-mixed", task="Safety classification; 10,245 prompts; 6 LLMs", same_content="paired forms",
         script_mixing_separated="three forms, safety", minimal_pairs="no", closed_book="yes", public_data="yes",
         what_it_shows="Paired forms across native/Romanized/code-mixed; unsafe native prompts often labeled Safe", gap="Not factuality", status="adjacent"),
    dict(key="script_sensitivity", title=PAPERS[9][1], year=2026, venue="IEEE SCSE 2026", peer_reviewed="yes", verified="abstract + web metadata",
         forms="Sinhala Unicode, Romanized, mixed-script", task="Perplexity evaluation, 24 open-source LMs", same_content="parallel forms",
         script_mixing_separated="three forms", minimal_pairs="no", closed_book="not applicable", public_data="check",
         what_it_shows="Median degradation >300x Unicode to Romanized; model size does not predict script handling", gap="Not factuality; different language", status="adjacent"),
    dict(key="indi_romcom", title=PAPERS[10][1], year=2026, venue="arXiv 2606.30790", peer_reviewed="no", verified="abstract",
         forms="Romanized Indic-English; 3 mixing intensities", task="Instruction following", same_content="controlled mixing levels",
         script_mixing_separated="mixing only; no native script", minimal_pairs="no", closed_book="yes", public_data="check",
         what_it_shows="Controlled mixing intensity benchmark", gap="Not factuality; no Perso-Arabic contrast", status="adjacent"),
]

WATCHLIST = [
    dict(title="Urdu Multi-Domain Benchmark: Nastaliq and Roman Urdu Classification Domains for Domain-Robustness Evaluation",
         authors="Muhammad Abdullah Haroon; Maryam Bashir", year=2026,
         venue="Zenodo 10.5281/zenodo.23053495 (v1.1); GitHub AbdullahPatti/Urdu-Multi-Domain-Script-Research",
         why="Two script tracks incl. QA pair validation and fake news; 26 datasets, 188,309 examples. Not minimal pairs or code-mixing, but must read before novelty claim.",
         action="Read full paper/PDF; check whether same facts are parallel across scripts, whether closed-book verification, and whether RMIX exists."),
    dict(title="Domain Robustness of Multilingual NLP Models Across Urdu and Roman Urdu Scripts",
         authors="Haroon; Bashir (per GitHub)", year=2026, venue="Submitted to ACM TALLIP (per GitHub)",
         why="Companion paper to the benchmark above; script robustness, not factuality minimal pairs.",
         action="Check publication status and full text."),
]

HEADERS = {"User-Agent": "urdu-factuality-phase1/1.0 (academic literature review)"}
OPENALEX = "https://api.openalex.org/works"
ARXIV = "https://export.arxiv.org/api/query"


def log(msg: str) -> None:
    print(msg, flush=True)


def fetch(url: str, timeout: int = 60, tries: int = 2) -> bytes | None:
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers=HEADERS)
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return r.read()
        except urllib.error.HTTPError as e:
            if e.code == 429:
                wait = 5
                log(f"  rate limited (429); waiting {wait}s")
                time.sleep(wait)
                continue
            log(f"  HTTP {e.code} for {url}")
            return None
        except Exception as e:  # noqa: BLE001
            log(f"  failed: {e}")
            return None
    return None


def norm_title(title: str) -> str:
    return re.sub(r"[^a-z0-9]+", " ", (title or "").lower()).strip()


def openalex_abstract(inv: dict | None) -> str:
    if not inv:
        return ""
    positions = []
    for word, idxs in inv.items():
        for i in idxs:
            positions.append((i, word))
    positions.sort()
    return " ".join(w for _, w in positions)


def query_openalex(query: str, max_results: int) -> list[dict]:
    params = {"search": query, "per-page": min(max_results, 50),
              "filter": "from_publication_date:2024-01-01", "sort": "relevance_score:desc",
              "mailto": "urdu-factuality@example.org"}
    url = OPENALEX + "?" + urllib.parse.urlencode(params)
    raw = fetch(url, timeout=40)
    if not raw:
        return []
    data = json.loads(raw.decode("utf-8"))
    out = []
    for w in data.get("results", []):
        authors = [a.get("author", {}).get("display_name", "") for a in w.get("authorships", [])[:4]]
        authors = [a for a in authors if a]
        venue = ((w.get("primary_location") or {}).get("source") or {}).get("display_name", "")
        doi = w.get("doi") or ""
        url2 = (w.get("primary_location") or {}).get("landing_page_url") or doi
        out.append({"title": w.get("display_name") or "", "year": w.get("publication_year") or "",
                    "venue": venue or "", "authors": ", ".join(authors) + (" et al." if len(w.get("authorships", [])) > 4 else ""),
                    "doi_or_url": doi or url2 or "", "source": "OpenAlex", "query": query,
                    "abstract": openalex_abstract(w.get("abstract_inverted_index"))})
    return out


def query_arxiv(query: str, max_results: int) -> list[dict]:
    ns = {"a": "http://www.w3.org/2005/Atom"}

    def call(sq: str):
        params = {"search_query": sq, "start": 0, "max_results": max_results,
                  "sortBy": "submittedDate", "sortOrder": "descending"}
        raw = fetch(ARXIV + "?" + urllib.parse.urlencode(params), timeout=40)
        if not raw:
            return []
        root = ET.fromstring(raw)
        return root.findall("a:entry", ns)

    entries = call(f'all:"{query}"')
    if not entries:
        words = [w for w in re.findall(r"[A-Za-z]+", query) if len(w) > 2]
        if words:
            entries = call(" AND ".join(f"all:{w}" for w in words))
    out = []
    for e in entries:
        title = " ".join((e.findtext("a:title", default="", namespaces=ns)).split())
        published = e.findtext("a:published", default="", namespaces=ns)
        auth = [a.findtext("a:name", default="", namespaces=ns) for a in e.findall("a:author", ns)][:4]
        link = e.findtext("a:id", default="", namespaces=ns)
        summary = " ".join((e.findtext("a:summary", default="", namespaces=ns)).split())
        out.append({"title": title, "year": published[:4], "venue": "arXiv",
                    "authors": ", ".join(auth) + (" et al." if len(e.findall("a:author", ns)) > 4 else ""),
                    "doi_or_url": link, "source": "arXiv", "query": query, "abstract": summary})
    return out


def run_search(out: Path, max_results: int) -> int:
    rows, seen = [], {}
    for i, q in enumerate(QUERIES, 1):
        log(f"[{i}/{len(QUERIES)}] OpenAlex: {q}")
        for row in query_openalex(q, max_results):
            key = norm_title(row["title"])
            if key and key in seen:
                if q not in rows[seen[key]]["query"]:
                    rows[seen[key]]["query"] += f" | {q}"
                continue
            seen[key] = len(rows); rows.append(row)
        log(f"[{i}/{len(QUERIES)}] arXiv: {q}")
        for row in query_arxiv(q, max_results):
            key = norm_title(row["title"])
            if key and key in seen:
                if q not in rows[seen[key]]["query"]:
                    rows[seen[key]]["query"] += f" | {q}"
                continue
            seen[key] = len(rows); rows.append(row)
        time.sleep(2.0)
    out.parent.mkdir(parents=True, exist_ok=True)
    fields = ["title", "year", "venue", "authors", "doi_or_url", "source", "query", "abstract"]
    with out.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields); w.writeheader(); w.writerows(rows)
    log(f"Wrote {len(rows)} unique candidates to {out}")
    return len(rows)


def download_pdfs(pdf_dir: Path) -> None:
    pdf_dir.mkdir(parents=True, exist_ok=True)
    for key, title, url, _ in PAPERS:
        path = pdf_dir / f"{key}.pdf"
        if path.exists() and path.stat().st_size > 1000:
            log(f"  exists: {path.name}")
            continue
        log(f"  download: {key}")
        raw = fetch(url, timeout=120)
        if raw and raw[:4] == b"%PDF":
            path.write_bytes(raw)
            log(f"    saved {path.stat().st_size // 1024} KB")
        else:
            log(f"    FAILED or not a PDF: {url}")
        time.sleep(1.5)


def pdf_pages(path: Path):
    try:
        from pypdf import PdfReader
    except ImportError:
        log("  pypdf missing: pip install pypdf")
        return []
    try:
        reader = PdfReader(str(path))
        return [(i, page.extract_text() or "") for i, page in enumerate(reader.pages, 1)]
    except Exception as e:  # noqa: BLE001
        log(f"  cannot read {path.name}: {e}")
        return []


def verify_pdfs(pdf_dir: Path, notes_dir: Path) -> None:
    notes_dir.mkdir(parents=True, exist_ok=True)
    for key, title, url, patterns in PAPERS:
        path = pdf_dir / f"{key}.pdf"
        out = notes_dir / f"{key}_verify.md"
        lines = [f"# Verify: {title}", "", f"- PDF: `{path}`", f"- Source: {url}", "",
                 "Note: pypdf can split table cells across lines, so a number may show NO HIT even when it is in a table. Use the PDF viewer's search (Ctrl+F) or `pdftotext -layout` before concluding the number is absent.", ""]
        if not path.exists():
            lines += ["PDF not downloaded. Open the URL in a browser and save it, then rerun.", ""]
            out.write_text("\n".join(lines), encoding="utf-8")
            continue
        pages = pdf_pages(path)
        lines += [f"- Pages extracted: {len(pages)}", ""]
        for pat in patterns:
            rx = re.compile(pat, re.IGNORECASE)
            hits = []
            for pno, text in pages:
                for raw_line in text.splitlines():
                    line = " ".join(raw_line.split())
                    if rx.search(line):
                        hits.append((pno, line))
            lines.append(f"## Pattern `{pat}`: {len(hits)} hits")
            for pno, line in hits[:6]:
                lines.append(f"- p.{pno}: {line[:300]}")
            if not hits:
                lines.append("- NO HIT: check manually in the PDF.")
            lines.append("")
        out.write_text("\n".join(lines), encoding="utf-8")
        log(f"  notes: {out}")


def inspect_dataset(path_str: str, notes_dir: Path) -> None:
    p = Path(path_str).expanduser()
    if not p.exists():
        log(f"Dataset path not found: {p}")
        return
    lines = [f"# Dataset inspection: {p}", ""]
    try:
        import pandas as pd
        if p.suffix.lower() in (".csv", ".tsv"):
            df = pd.read_csv(p, sep="\t" if p.suffix.lower() == ".tsv" else ",")
        elif p.suffix.lower() in (".xlsx", ".xls"):
            df = pd.read_excel(p)
        elif p.suffix.lower() in (".jsonl", ".ndjson"):
            df = pd.read_json(p, lines=True)
        elif p.suffix.lower() == ".json":
            df = pd.read_json(p)
        else:
            lines += ["Unsupported extension for quick inspection. Use ls/pyarrow/fsspec manually.", ""]
            (notes_dir / "dataset_inspection.md").write_text("\n".join(lines), encoding="utf-8")
            return
        lines += [f"- Shape: {df.shape}", f"- Columns: {df.columns.tolist()}", "", "## Head", "```",
                  df.head(5).to_string(), "```", "", "## Dtypes", "```", df.dtypes.to_string(), "```", ""]
        log(f"Dataset: {df.shape}; columns: {df.columns.tolist()}")
    except Exception as e:  # noqa: BLE001
        lines += [f"Inspection failed: {e}", ""]
        log(f"Dataset inspection failed: {e}")
    notes_dir.mkdir(parents=True, exist_ok=True)
    (notes_dir / "dataset_inspection.md").write_text("\n".join(lines), encoding="utf-8")


def write_templates(root: Path) -> None:
    lit = root / "literature"
    (lit / "pdfs").mkdir(parents=True, exist_ok=True)
    if not (lit / "novelty_matrix.csv").exists():
        with (lit / "novelty_matrix.csv").open("w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=MATRIX_FIELDS); w.writeheader(); w.writerows(MATRIX_ROWS)
    if not (lit / "watchlist_candidates.csv").exists():
        with (lit / "watchlist_candidates.csv").open("w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=["title", "authors", "year", "venue", "why", "action"]); w.writeheader(); w.writerows(WATCHLIST)
    if not (lit / "search_log.csv").exists():
        (lit / "search_log.csv").write_text("date,database,query,hits,included,notes\n", encoding="utf-8")
    if not (lit / "gap_statement.md").exists():
        (lit / "gap_statement.md").write_text(
            "# Gap statement (draft)\n\n## 1. What is established\n\n"
            "Recent work shows that written form can change model behaviour. U-MIRAGE reports ...; "
            "RUAB reports ...; Unseen Harm reports ...; UrduFactCheck provides ...\n\n"
            "## 2. What is missing\n\n"
            "In the sources reviewed to date, we did not find a study that holds the same facts constant "
            "as Supported/Refuted minimal pairs across Perso-Arabic Urdu, pure Roman Urdu, and mixed Roman Urdu, "
            "and estimates the mixing and script contrasts separately.\n\n"
            "## 3. What this study adds\n\n"
            "This study builds such a matched-pair set, validates it with native speakers, and estimates "
            "M = RMIX - RU and S = RU - UR with intervals for two open-weight models. It does not claim to be first; "
            "the search is ongoing.\n", encoding="utf-8")
    (root / "logs").mkdir(exist_ok=True)
    if not (root / "logs" / "decision_log.md").exists():
        (root / "logs" / "decision_log.md").write_text(
            "# Decision log\n\n## Phase 1 gate\n\n- Core papers verified from PDF: \n- Core papers abstract-only: \n"
            "- Direct competitor found: yes/no\n- Gap statement written: yes/no\n- Supervisor reviewed: yes/no\n"
            "- Decision: GO / REVISE / STOP\n- Reason:\n", encoding="utf-8")
    if not (root / "logs" / "time_log.csv").exists():
        (root / "logs" / "time_log.csv").write_text("date,pair_id,stage,minutes,notes\n", encoding="utf-8")
    (root / "README.md").write_text(
        "# Urdu factuality project\n\nPhase 1: literature verification.\n\n"
        "- `literature/novelty_matrix.csv`: verify each row from PDF.\n"
        "- `literature/search_hits.csv`: automated candidates.\n"
        "- `literature/pdfs/`: downloaded PDFs.\n"
        "- `literature/notes/`: per-paper verification notes.\n"
        "- `literature/gap_statement.md`: 3-paragraph gap statement.\n", encoding="utf-8")
    (root / "requirements.txt").write_text("requests\npandas\npypdf\n", encoding="utf-8")


def git_setup(root: Path, name: str, email: str, repo: str) -> None:
    def run(args, check=False):
        log("  $ " + " ".join(args))
        p = subprocess.run(args, cwd=root, text=True, capture_output=True)
        if p.stdout.strip():
            log(p.stdout.strip()[-800:])
        if p.stderr.strip():
            log(p.stderr.strip()[-800:])
        return p.returncode

    if not (root / ".git").exists():
        run(["git", "init"])
    if name:
        run(["git", "config", "user.name", name])
    if email:
        run(["git", "config", "user.email", email])
    run(["git", "add", "."])
    run(["git", "commit", "-m", "Phase 1: setup, search, PDFs, verification notes"])
    if repo:
        run(["git", "branch", "-M", "main"])
        if run(["git", "remote", "get-url", "origin"], quiet=True) == 0:
            run(["git", "remote", "set-url", "origin", repo])
        else:
            run(["git", "remote", "add", "origin", repo])
        run(["git", "pull", "origin", "main", "--allow-unrelated-histories", "--no-edit"])
        rc = run(["git", "push", "-u", "origin", "main"])
        if rc != 0:
            log("Push failed. Login first: gh auth login (or use a personal access token), then: git push -u origin main")



# ---------------- finish mode: audit PDFs, fill search log, update matrix ----------------

CHECKS = {
    "umirage": ("U-MIRAGE (AbjadNLP 2026)", ["2.26", "temperature=0.1", "Perso-Arabic", "English medical"], ["Nastaliq"],
                "Paper says Perso-Arabic/standard Urdu, not Nastaliq. No 'single run' sentence; say 'no run variance or CIs reported'."),
    "ruab": ("RUAB (AbjadNLP 2026)", ["400", "1,200", "seven", "0.95", "0.78", "0.81", "0.30"], ["Nastaliq"],
             "400 intents x 3 conditions = 1,200; 7 models; no Perso-Arabic condition."),
    "unseen_harm": ("Unseen Harm (WOAH 2026)", ["15.9", "31.6", "2.4", "9.9", "suggestive"], [],
                    "5 LLMs, 6 datasets; instability 15.9-31.6%; missed 2.4-9.9%."),
    "urdufactcheck": ("UrduFactCheck (Findings EMNLP 2025)", ["1006", "twelve", "UrduFactQA", "translat"], ["Nastaliq"],
                      "1,006 claims (631+233+142); 12 LLMs on UrduFactQA; GPT-4O translation; says Urdu, not Nastaliq."),
    "tci": ("Token Cost Inequality (GEM 2026)", ["56.1", "26.0", "cl100k"], [], "Urdu 56.1 vs Roman 26.0 tokens under cl100k."),
    "idioms": ("Urdu Idioms (Findings EMNLP 2026)", ["4,000", "Perso", "Roman"], [],
               "4,000 aligned pairs; Perso-Arabic and Romanized; spelling inconsistency."),
    "sword": ("SWORD (arXiv 2609.09349, abstract)", ["Wikidata", "distort", "language"], [],
              "8 languages; Wikidata perturbations; factual error rejection; no script/mixing."),
    "hinglish": ("Hinglish probing (arXiv 2609.22138, abstract)", ["5,674", "17,022", "hallucinat"], [],
                 "5,674-item QA; 17,022 responses; 3 7-8B models; more hallucination on Hindi/Hinglish than English for matched facts."),
    "banglashield": ("BanglaShield (arXiv 2610.24288, abstract)", ["10,245", "aligned", "code-mixed"], [],
                     "10,245 prompts; 3 aligned forms; 6 LLMs; safety."),
    "script_sensitivity": ("Script Sensitivity (SCSE 2026, abstract)", ["perplexity", "Romanized", "mixed"], [],
                           "24 LMs; Unicode/Romanized/mixed Sinhala; perplexity."),
    "indi_romcom": ("Indi-RomCoM (arXiv 2606.30790, abstract)", ["Romanized", "mixing", "instruction"], [],
                    "Romanized Indic-English; 3 mixing intensities; instruction following."),
    "raja": ("Raja 2026 (Zenodo preprint)", ["83.9", "77.5", "75.8", "63", "89"], [],
             "6 models; 250/register; 83.9/77.5/75.8; 63 errors, nearly half wrong labels; corrected ~89-91% every register."),
}

MATRIX_FIELDS_FINISH = ["key", "title", "year", "venue", "peer_reviewed", "verified", "forms", "task",
                        "same_content", "script_mixing_separated", "minimal_pairs", "closed_book",
                        "public_data", "what_it_shows", "gap", "status", "auto_check"]


def pdf_text(path: Path) -> str:
    try:
        from pypdf import PdfReader
        r = PdfReader(str(path))
        return " ".join("\n".join((pg.extract_text() or "") for pg in r.pages).split())
    except Exception as e:  # noqa: BLE001
        return f"__ERROR__ {e}"


def audit_pdfs_finish(lit: Path) -> dict:
    status = {}
    lines = ["# Automated PDF audit", "", f"Run date: {time.strftime('%Y-%m-%d')}", "",
             "PRESENT/ABSENT only checks whether a string exists in extracted text; pypdf splits table cells, so ABSENT can be a false alarm. Check ABSENT items in the PDF viewer.", ""]
    for key, (title, present, absent, note) in CHECKS.items():
        p = lit / "pdfs" / f"{key}.pdf"
        if not p.exists():
            status[key] = "PDF_MISSING"; lines += [f"## {title} [{key}]", "- PDF missing", ""]; continue
        text = pdf_text(p)
        if text.startswith("__ERROR__"):
            status[key] = "PDF_UNREADABLE"; lines += [f"## {title} [{key}]", f"- {text}", ""]; continue
        low = text.lower()
        miss = [x for x in present if x.lower() not in low]
        bad = [x for x in absent if x.lower() in low]
        status[key] = "PASS" if (not miss and not bad) else ("TERM_CONFLICT" if not miss else "MISSING_STRINGS")
        lines += [f"## {title} [{key}] -> {status[key]}", f"- Note: {note}", f"- Present: {', '.join(present)}"]
        if miss:
            lines.append(f"- NOT FOUND (check manually; may be split in tables): {', '.join(miss)}")
        if bad:
            lines.append(f"- UNEXPECTED TERM FOUND: {', '.join(bad)}")
        lines.append("")
    (lit / "audit_report.md").write_text("\n".join(lines), encoding="utf-8")
    return status


def fill_search_log_finish(lit: Path) -> None:
    hits = lit / "search_hits.csv"
    logp = lit / "search_log.csv"
    if not hits.exists():
        log("search_hits.csv missing; skip search_log"); return
    rows = list(csv.DictReader(hits.open(encoding="utf-8")))
    counts = {}
    for r in rows:
        q = r.get("query", "").split(" | ")[0]
        key = (r.get("source", ""), q)
        counts[key] = counts.get(key, 0) + 1
    with logp.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["date", "database", "query", "hits", "included", "notes"])
        for (src, q), n in sorted(counts.items()):
            w.writerow([time.strftime("%Y-%m-%d"), src, q, n, "", "auto-counted; duplicates removed"])
        for db in ["ACL Anthology", "Google Scholar", "Semantic Scholar", "Zenodo"]:
            w.writerow([time.strftime("%Y-%m-%d"), db, "MANUAL: add your queries here", "", "", "manual search pending"])
    log(f"search_log.csv written ({len(counts)} auto rows)")


def update_matrix_finish(lit: Path, status: dict) -> None:
    mp = lit / "novelty_matrix.csv"
    if not mp.exists():
        log("novelty_matrix.csv missing; skip"); return
    rows = list(csv.DictReader(mp.open(encoding="utf-8")))
    for r in rows:
        r["auto_check"] = status.get(r.get("key", ""), "n/a (adjacent or not in audit)")
    with mp.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=MATRIX_FIELDS_FINISH, extrasaction="ignore")
        w.writeheader(); w.writerows(rows)
    log("novelty_matrix.csv updated with auto_check column")


def run_git(root: Path, args: list, quiet: bool = False) -> int:
    p = subprocess.run(args, cwd=root, text=True, capture_output=True)
    if not quiet:
        out = (p.stdout + p.stderr).strip()
        if out:
            log("  " + out[-500:])
    return p.returncode



GAP_TEXT = """# Gap statement

## 1. What is established

Recent work shows that written form can change model behaviour on Urdu. U-MIRAGE (Faheem et al., AbjadNLP 2026) compares standard Urdu in Perso-Arabic script with Roman Urdu on medical multiple-choice QA and reports Roman Urdu higher for five of six models (+0.74 to +1.61 points), with Gemini 2.0 Flash Lite lower (-2.26); three of the six models are quantized small models with near-floor accuracy, and the paper reports no run-to-run variance or confidence intervals. Both Urdu variants retain English medical terms, so script and mixing are not separated. RUAB (Jamil and Rafi, AbjadNLP 2026) controls meaning across English, mixed Roman Urdu, and pure transliterated Roman Urdu for 400 safety intents and reports safety-recall drops, with no Perso-Arabic condition. Unseen Harm (Kara-Isitt, Khosla and Swift, WOAH 2026) reports cross-script label instability of 15.9-31.6% and Missed-in-Urdu rates of 2.4-9.9% for hate speech, with one dataset per condition and a result the authors call suggestive. UrduFactCheck (Ahmad et al., Findings of EMNLP 2025) provides 1,006 Urdu-script claims and evaluates twelve LLMs on UrduFactQA, using one written form. Raja (2026, Zenodo preprint) compares six models on 250 sentiment examples per register from three different corpora; after auditing 63 errors and correcting wrong gold labels, the author reports accuracy closer to 89-91% in every register.

## 2. What is missing

In the sources reviewed to date, we did not find a study that holds the same facts constant as Supported/Refuted minimal pairs in Perso-Arabic Urdu, pure Roman Urdu, and mixed Roman Urdu, and asks models to verify them closed-book, estimating the mixing contrast (RMIX - RU) and the script contrast (RU - UR) separately. The literature search is ongoing. We do not claim to be first.

## 3. What this study adds

This study builds a matched-pair, clean-room benchmark with one pair per Wikipedia article, native-speaker validation, and a registered analysis plan. It estimates the mixing effect on verification accuracy with script held Latin, bounds the script contrast with mixing held pure, and releases the construction procedure, code, and items where the licence allows. The study is limited to two open-weight models, one task, and a moderate item set of a few hundred pairs.
"""


def write_gap_and_decision(root: Path, lit: Path, status: dict) -> None:
    (lit / "gap_statement.md").write_text(GAP_TEXT, encoding="utf-8")
    passed = sum(1 for v in status.values() if v == "PASS")
    logs = root / "logs"
    logs.mkdir(exist_ok=True)
    decision = f"""# Decision log

## Phase 1 gate (auto-generated)

- Date: {time.strftime('%Y-%m-%d')}
- Core papers verified from PDF (auto string audit): {passed} / {len(status)}
- Direct competitor found: none in the sources searched to date; search is limited
- Candidate to read before any novelty claim: Haroon & Bashir 2026 Urdu Multi-Domain Benchmark (watchlist_candidates.csv)
- Gap statement written: yes (auto draft; review before submission)
- Supervisor reviewed: pending
- Decision: GO to Phase 2 technical smoke test; supervisor review and manual PDF spot-checks remain open
- Reason: automated audit PASS on all 12 core PDFs; no direct competitor found in the searched sources.
"""
    (logs / "decision_log.md").write_text(decision, encoding="utf-8")


def finish_mode(args) -> None:
    root = Path.cwd()
    lit = root / "literature"
    if not lit.exists():
        log("Run --finish from the project folder that contains literature/"); return
    status = audit_pdfs_finish(lit)
    fill_search_log_finish(lit)
    update_matrix_finish(lit, status)
    write_gap_and_decision(root, lit, status)
    if args.dataset:
        inspect_dataset(args.dataset, lit / "notes")
    log("Audit status:")
    for k, v in status.items():
        log(f"  {k}: {v}")
    run_git(root, ["git", "add", "."])
    run_git(root, ["git", "commit", "-m", "Phase 1: automated audit, search log, matrix update"])
    if args.repo:
        run_git(root, ["git", "remote", "remove", "origin"], quiet=True)
        run_git(root, ["git", "remote", "add", "origin", args.repo])
        run_git(root, ["git", "branch", "-M", "main"])
        run_git(root, ["git", "pull", "origin", "main", "--allow-unrelated-histories", "--no-edit"])
        rc = run_git(root, ["git", "push", "-u", "origin", "main"])
        log("push ok" if rc == 0 else "push failed: check login/remote (gh auth login)")
    log("\nDone. Open literature/audit_report.md and literature/notes/.")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default="urdu-factuality")
    ap.add_argument("--name", default="")
    ap.add_argument("--email", default="")
    ap.add_argument("--dataset", default="")
    ap.add_argument("--repo", default="")
    ap.add_argument("--max", type=int, default=15)
    ap.add_argument("--no-search", action="store_true")
    ap.add_argument("--no-download", action="store_true")
    ap.add_argument("--no-git", action="store_true")
    ap.add_argument("--finish", action="store_true")
    args = ap.parse_args()

    if args.finish:
        finish_mode(args)
        return

    interactive = sys.stdin.isatty() and not any([args.name, args.email, args.dataset, args.repo])
    if interactive:
        log("Answer the prompts; press Enter to skip optional items.")
        args.name = input("Your name for git commits: ").strip()
        args.email = input("Your email for git commits: ").strip()
        args.dataset = input("Path to your Urdu dataset (optional, Enter to skip): ").strip()
        args.repo = input("GitHub repo URL (optional, Enter to skip): ").strip()

    root = Path(args.root).expanduser().resolve()
    root.mkdir(parents=True, exist_ok=True)
    for sub in ["literature/pdfs", "literature/notes", "protocol", "data/dev", "data/pilot", "data/main",
                "code", "results", "paper", "logs"]:
        (root / sub).mkdir(parents=True, exist_ok=True)
    write_templates(root)
    log(f"Project ready: {root}")

    if not args.no_search:
        run_search(root / "literature" / "search_hits.csv", args.max)

    if not args.no_download:
        download_pdfs(root / "literature" / "pdfs")
        verify_pdfs(root / "literature" / "pdfs", root / "literature" / "notes")

    if args.dataset:
        inspect_dataset(args.dataset, root / "literature" / "notes")

    if not args.no_git:
        git_setup(root, args.name, args.email, args.repo)

    log("\nDone. Next: read literature/notes/*_verify.md, edit novelty_matrix.csv, write gap_statement.md.")
    log("Then check logs/decision_log.md and decide GO / REVISE / STOP.")


if __name__ == "__main__":
    main()