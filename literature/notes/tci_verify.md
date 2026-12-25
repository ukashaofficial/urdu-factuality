# Verify: Token Cost Inequality: Measuring Tokenization Disparities

- PDF: `C:\Users\Ukash\Documents\urdu-factuality\urdu-factuality\literature\pdfs\tci.pdf`
- Source: https://aclanthology.org/2026.gem-main.54.pdf

Note: pypdf can split table cells across lines, so a number may show NO HIT even when it is in a table. Use the PDF viewer's search (Ctrl+F) or `pdftotext -layout` before concluding the number is absent.

- Pages extracted: 11

## Pattern `56\.1`: 2 hits
- p.1: 56.1 tokens on average while Roman Urdu requires
- p.7: Roman-Urdu-Parl cl100k 25.960 56.111 0.463

## Pattern `26\.0`: 1 hits
- p.1: only 26.0. At a fixed budget of 16 tokens, native

## Pattern `cl100k`: 45 hits
- p.1: ilies (cl100k, mT5, and ByT5), we find that
- p.1: Under cl100k tokenization, native Urdu consumes
- p.2: cl100k at B=16, Roman Urdu achieves a reten-
- p.4: • cl100k_base: a BPE tokenizer used in
- p.5: efficient than native Urdu under cl100k (mean TCI
- p.5: pattern, with Roman Urdu cheaper under cl100k

## Pattern `tokenizer`: 64 hits
- p.1: budget retention. Across three tokenizer fam-
- p.1: tokenization disparities are strongly tokenizer-
- p.1: arise primarily from tokenizer design rather
- p.1: three tokenizer families across 10,000-example
- p.1: tokenizer-dependent, with TCI ranging from 0.47
- p.2: arise primarily from tokenizer design rather than
