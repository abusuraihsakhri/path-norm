# 🔬 path-norm

**Pathology Terminology Normalizer** — normalize free-text pathology findings to WHO/SNOMED-aligned standard terms from the command line.

Built for pathologists, researchers, and multi-site study teams who need consistent terminology across datasets.

---

## Why

Multi-site research and retrospective datasets are full of inconsistent pathology language:

- `"mod diff adenocarcinoma"` vs `"moderately differentiated adenocarcinoma"` vs `"grade 2 adenocarcinoma"`
- `"SCC"` vs `"squamous cell carcinoma"` vs `"squamous carcinoma"`
- `"DCIS high grade comedo"` vs `"DCIS, comedo-type, nuclear grade 3"`

**path-norm** maps them all to WHO 5th edition / SNOMED CT preferred terms, with confidence scores and ambiguity flags — so your datasets are analyzable.

---

## Features

- ✅ WHO Classification of Tumours 5th edition terminology
- ✅ SNOMED CT preferred terms as fallback
- ✅ Confidence scores per term (`high` / `moderate` / `low`)
- ✅ Ambiguity detection with explanatory notes
- ✅ Pipe-friendly (`cat findings.txt | path-norm -`)
- ✅ Batch mode via `--file` (one finding per line)
- ✅ Multiple output formats: `rich` (terminal) | `markdown` | `json` | `plain`
- ✅ API key via environment variable

---

## Installation

```bash
pip install path-norm
```

Or from source:

```bash
git clone https://github.com/abusuraih/path-norm
cd path-norm
pip install -e .
```

**Requires Python 3.10+**

---

## Setup

Set your Anthropic API key as an environment variable:

```bash
export ANTHROPIC_API_KEY=your_key_here
```

Add this to your `.bashrc` / `.zshrc` to persist it.

---

## Usage

### Single finding

```bash
path-norm "moderately differentiated adenocarcinoma with mucinous features"
```

### Read from stdin (pipe-friendly)

```bash
echo "DCIS, high grade, comedo type" | path-norm -
```

```bash
cat report.txt | path-norm -
```

### Batch mode — one finding per line

```bash
path-norm --file examples/sample_findings.txt
```

### Output formats

```bash
# Default: rich terminal table
path-norm "follicular variant of papillary thyroid carcinoma"

# Markdown table (for reports/notes)
path-norm "Gleason 4+3=7" --output markdown

# JSON (for downstream processing)
path-norm --file findings.txt --output json

# Plain text (no rich dependency needed)
path-norm "GIST, low mitotic rate" --output plain
```

---

## Example Output

**Input:** `SCC, poorly diff, keratinizing`

```
╭──────────────────────────────────────────────────────────────────────────╮
│              Pathology Terminology Normalizer                            │
╰──────────────────────────────────────────────────────────────────────────╯

Input: SCC, poorly diff, keratinizing

┌─────────────────────────┬──────────────────────────────────────────┬────────────┬───────────┬───────────────────────────┐
│ Original Fragment       │ Normalized Term                          │ Confidence │ Ambiguous │ Notes                     │
├─────────────────────────┼──────────────────────────────────────────┼────────────┼───────────┼───────────────────────────┤
│ SCC, poorly diff,       │ Squamous cell carcinoma, poorly          │    HIGH    │    No     │ Mapped to WHO 5th ed.     │
│ keratinizing            │ differentiated, keratinizing type (WHO)  │            │           │ preferred term.           │
└─────────────────────────┴──────────────────────────────────────────┴────────────┴───────────┴───────────────────────────┘

Overall Confidence: HIGH
```

---

## JSON output structure

```json
{
  "input": "SCC, poorly diff, keratinizing",
  "normalized_terms": [
    {
      "original_fragment": "SCC, poorly diff, keratinizing",
      "normalized": "Squamous cell carcinoma, poorly differentiated, keratinizing type (WHO)",
      "confidence": "high",
      "ambiguous": false,
      "notes": "Mapped to WHO 5th edition preferred term."
    }
  ],
  "overall_confidence": "high",
  "flags": []
}
```

---

## Use cases

| Use case | Command |
|---|---|
| Normalize one finding interactively | `path-norm "your finding here"` |
| Normalize a whole dataset column | `path-norm --file findings.txt --output json > normalized.json` |
| Generate a markdown report | `path-norm --file findings.txt --output markdown > report.md` |
| Feed into another tool | `path-norm --file findings.txt --output json \| jq '.normalized_terms[].normalized'` |
| Quick pipe from clipboard | `pbpaste \| path-norm -` |

---

## Options

```
Arguments:
  TEXT    Pathology text to normalize. Use '-' to read from stdin.

Options:
  -f, --file PATH       Text file with one finding per line
  -o, --output TEXT     Output format: rich | markdown | json | plain [default: rich]
  -t, --timeout INT     API request timeout in seconds [default: 30]
  --help                Show this message and exit.
```

---

## Running tests

```bash
pip install pytest
pytest
```

Tests cover all formatter functions and do not require an API key.

---

## Limitations

- Normalization quality depends on the Claude model's training data up to its knowledge cutoff. Always verify critical terms against the latest WHO Classification.
- Requires an internet connection and a valid Anthropic API key.
- Very novel or rare entities may be flagged as low confidence — treat these as a prompt for manual review, not a failure.

---

## Roadmap

- [ ] Confidence threshold filter (`--min-confidence high`)
- [ ] CSV input/output mode for dataset columns
- [ ] HTML report output
- [ ] Offline fallback with a curated terminology dictionary

---

## License

MIT © Abu Suraih


Developed by Dr. Abu Suraih Sakhri
