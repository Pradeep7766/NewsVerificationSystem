# Copilot Instructions for NewsVerificationSystem

## 🎯 Project Overview

This is a **news verification system** that determines if claims are real or fake by searching 5 news platforms simultaneously and assessing source credibility. It combines multi-platform search, semantic matching, and intelligent verdict generation.

## 🏗️ Architecture: 6-Step Verification Pipeline

The system operates as a **linear pipeline** orchestrated by `NewsVerificationSystem`:

1. **Input Processor** (`src/input_processor.py`) - Clean/extract claims from text or URLs
2. **Multi-Platform Search** (`src/multi_platform_search.py`) - Async queries to 5 news APIs concurrently
3. **Content Matcher** (`src/content_matcher.py`) - Calculate similarity between claim and articles (40% threshold)
4. **Credibility Assessor** (`src/source_credibility.py`) - Evaluate source trustworthiness
5. **Verdict Engine** (`src/verdict_engine.py`) - Apply decision rules → REAL/FAKE verdict
6. **Results Presenter** (`src/results_presenter.py`) - Format output (HTML/text/JSON)

**Key insight**: Each step outputs a structured dict passed to the next step. Follow this data flow pattern when adding features.

## 🔌 Integration Points

### External APIs (5 platforms with keys in `config/api_keys.py`)

- **NewsData.io** - Real-time, 25+ languages
- **MediaStack** - Global coverage, business news
- **GNews** - Google News aggregation
- **NewsAPI** - Mainstream outlets
- **SERAPI** - Google Search integration

All searches run **asynchronously** using `asyncio.gather()` for 3-5 second total query time.

### Web Framework

- **Flask app** (`app.py`) wraps `NewsVerificationSystem` with REST endpoints
- `/verify` POST endpoint accepts `{"input": "...", "type": "text|url"}`
- OCR support added via `src/ocr_processor.py` + Tesseract (configured in `.env`)

### CLI Entry Point

- `cli.py` provides interactive command-line interface using `argparse`
- Runs same verification pipeline asynchronously in terminal context

## 📋 Critical Conventions

### Verdict Logic (Most Important)

In `verdict_engine.py`, verdicts follow **30% similarity threshold**:

- **REAL**: At least one match ≥30% similar
- **FAKE**: No matches or all <30% similar
- **UNVERIFIED**: Conflicting evidence (rare)

**Critical**: The `ContentMatcher` similarity_threshold MUST match the VerdictEngine requirement (both at 0.30 / 30%). If mismatched, real news will be marked as FAKE.

This 30% threshold is used because:

- APIs provide only title+description (not full articles)
- Limited text requires lower similarity to be practical
- 30% similarity still requires meaningful content overlap (not random matches)

### Similarity Scoring

`ContentMatcher.match_claim_with_results()` uses **layered matching**:

1. **Keyword overlap** - How many important words match
2. **Sequence similarity** - Character/pattern overlap (SequenceMatcher)
3. **Substring matching** - Exact phrase matches within articles
4. **Weighted combination** - Title 60%, Description 40%

Score calculation per field:

- 75%+ keyword overlap: 0.75-0.90
- 50%+ keyword overlap: 0.50-0.70
- 25%+ keyword overlap: 0.35-0.55
- <25% keywords: Rely on sequence matching (0.7x multiplier)

**Filters below 30%** - these are discarded as too weak

### Data Structure Patterns

Every module returns dicts with consistent keys:

```python
{
    'error': str,  # If processing failed
    'keywords': [str],  # For search
    'matches': [{'source': str, 'similarity_percentage': float, ...}],  # Matched articles
    'verdict': 'REAL|FAKE|UNVERIFIED',
    'confidence_score': int,  # 0-100
    'explanation': str  # Human-readable reasoning
}
```

### URL Handling

- Text URLs extracted via regex in `input_processor.py`
- Full articles fetched with BeautifulSoup (User-Agent headers required)
- Handles redirects via `requests` library

## 🛠️ Developer Workflows

### Running the System

**Web UI (recommended)**:

```bash
python app.py  # Server at http://localhost:5000
```

**CLI**:

```bash
python cli.py -t "Your claim"        # Text verification
python cli.py -u "https://..."       # URL verification
python cli.py -t "Claim" --save --format html  # Save report
```

**Python API** (in tests/scripts):

```python
from src.news_verification_system import NewsVerificationSystem
import asyncio

system = NewsVerificationSystem()
result = asyncio.run(system.verify_claim("Claim text", "text"))
print(result['verdict'])
```

### Testing & Validation

- Test files use `test_*.py` naming; no formal test framework required
- Manual testing via `cli.py` preferred for verification workflow
- Check `requirements.txt` for version pinning (Flask==3.0.0, etc.)

### Common Tasks

**Adding a new news platform**:

1. Add API key to `config/api_keys.py` (PLATFORMS dict)
2. Create `_search_platformname()` async method in `MultiPlatformSearch`
3. Add task to `search_all_platforms()` gather list
4. Update `total_articles` counting

**Adjusting verdict thresholds**:

- Similarity threshold: `ContentMatcher.similarity_threshold = 0.X`
- Confidence calc: `VerdictEngine._calculate_confidence()`
- Rules: `VerdictEngine._apply_verdict_rules()`

**Changing output formats**:

- HTML: `ResultsPresenter.generate_html_report()`
- Text: `ResultsPresenter.generate_text_report()`
- JSON: `ResultsPresenter.generate_json_report()`

## 📂 Key Files Reference

| File                              | Role                               |
| --------------------------------- | ---------------------------------- |
| `app.py`                          | Flask server + `/verify` endpoint  |
| `cli.py`                          | Command-line interface             |
| `src/news_verification_system.py` | Pipeline orchestrator              |
| `src/input_processor.py`          | Step 1: claim extraction           |
| `src/multi_platform_search.py`    | Step 2: concurrent API queries     |
| `src/content_matcher.py`          | Step 3: similarity calculation     |
| `src/source_credibility.py`       | Step 4: source trustworthiness     |
| `src/verdict_engine.py`           | Step 5: verdict rules + logic      |
| `src/results_presenter.py`        | Step 6: output formatting          |
| `config/api_keys.py`              | API credentials + platform configs |

## ⚡ Performance Considerations

- **Async I/O**: All API calls concurrent; search takes 3-5 seconds total
- **No caching**: Fresh results per query (design choice)
- **Large datasets**: Uses `asyncio.gather()` to parallelize—don't convert to sync calls
- **Memory**: Results stored in-memory; in production add database

## 🚀 Quick Debugging

**"No matches found"**: Check `ContentMatcher` similarity threshold (likely >40%) or API failures in `search_results` dict.

**"Verdict conflicts"**: Multiple high-credibility sources with conflicting claims trigger UNVERIFIED; review `credibility_summary` dict.

**API timeouts**: Adjust `timeout` values in `SEARCH_CONFIG` (`config/api_keys.py`); SERAPI often slowest.

**Async errors**: Ensure `asyncio.run()` context in Flask threads via `run_async_task()` helper in `app.py`.
