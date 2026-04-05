# News Verification System

A comprehensive system that automatically verifies news stories by searching multiple sources simultaneously and providing a clear real/fake verdict with supporting evidence.

## 🎯 Features

### Core Functionality
- **Multi-Platform Search**: Simultaneously searches 5 major news platforms
  - NewsData.io
  - MediaStack
  - GNews
  - NewsAPI
  - SERAPI (Google News)

- **Smart Content Matching**: Compares user claims against search results with similarity scoring
  - Strong Match: 80-100% similarity
  - Partial Match: 60-79% similarity
  - Weak Match: Below 60%

- **Source Credibility Assessment**: Evaluates trustworthiness of news sources
  - Trusted Sources (Major news agencies, established newspapers)
  - Moderate Sources (Regional outlets, newer digital platforms)
  - Untrustworthy Sources (Clickbait, misinformation sites)

- **Intelligent Verdict System**: Determines real/fake status based on evidence
  - REAL: At least one trusted source with 80%+ similarity
  - FAKE: No trusted sources found
  - UNVERIFIED: Conflicting or insufficient evidence

- **Comprehensive Reporting**: Multiple output formats
  - Interactive HTML report
  - Plain text report
  - JSON API responses

## 🚀 Quick Start

### Installation

1. **Clone or download the project**:
```bash
cd "d:\Ai Trading\Fake News Detector"
```

2. **Create a virtual environment** (recommended):
```bash
python -m venv venv
source venv/Scripts/activate  # On Windows: venv\Scripts\activate
```

3. **Install dependencies**:
```bash
pip install -r requirements.txt
```

### Running the Application

#### Option 1: Web Interface (Recommended)
```bash
python app.py
```
Then open your browser to: `http://localhost:5000`

#### Option 2: Command Line Usage
```python
from src.news_verification_system import verify_news

# Verify text claim
result = verify_news("Government announces free money for everyone", "text")
print(result)

# Verify URL
result = verify_news("https://example.com/news-article", "url")
print(result)
```

## 📋 Workflow Steps

### Step 1: Process User Input
- Accepts text claims or article URLs
- Extracts main claim
- Removes emotional language
- Identifies key entities and keywords

### Step 2: Multi-Platform Search
- Queries all 5 platforms simultaneously (3-5 minutes)
- Searches using extracted keywords
- Returns relevant articles with metadata

### Step 3: Content Matching
- Compares user claim with each article
- Calculates similarity percentage
- Removes duplicate articles
- Groups similar content

### Step 4: Source Credibility Assessment
- Evaluates source reputation
- Categorizes sources (trusted/moderate/untrustworthy)
- Verifies editorial standards

### Step 5: Verdict Decision
- Applies decision rules
- Calculates confidence score
- Generates explanation
- Prepares supporting evidence

### Step 6: Results Presentation
- Displays verdict with visual indicators
- Shows primary and additional sources
- Provides analysis explanation
- Offers download options

## 🔌 API Endpoints

### POST /verify
Verify a news claim or URL

**Request**:
```json
{
  "input": "News claim or URL",
  "type": "text" | "url"
}
```

**Response**:
```json
{
  "claim": "Cleaned claim",
  "verdict": "REAL | FAKE | UNVERIFIED",
  "confidence_score": 85,
  "confidence_level": "High",
  "matching_articles": 5,
  "trusted_sources_found": 2,
  "supporting_evidence": { ... },
  "explanation": "..."
}
```

### POST /report/<format>
Generate report in specified format (html, text, json)

### GET /recent
Get recently verified claims

### GET /stats
Get verification statistics

### GET /health
Health check endpoint

## 🔐 API Keys Configuration

All API keys are configured in `config/api_keys.py`:

```python
API_KEYS = {
    'newsdata_io': 'your_key',
    'mediastack': 'your_key',
    'gnews': 'your_key',
    'newsapi': 'your_key',
    'serapi': 'your_key'
}
```

**Current Keys** (provided):
- NewsDataIO: `pub_b551cf125ddf4eefa26b80c1efa9b16c`
- MediaStack: `72175e598e7bbcb04e50702c85ee5874`
- GNews: `eadbd42780e6c64fd33364558cf4155f`
- NewsAPI: `7e7a5f898ebf469cb315119d50a5f4fd`
- SERAPI: `88fe4678b8cf08a417483398e75c783d0025c0172b0dab6b97847b8edfb44ae1`

## 📁 Project Structure

```
Fake News Detector/
├── app.py                          # Flask web application
├── requirements.txt                # Python dependencies
├── README.md                       # This file
├── config/
│   └── api_keys.py                # API keys and platform configs
├── src/
│   ├── input_processor.py          # Step 1: Process user input
│   ├── multi_platform_search.py    # Step 2: Multi-platform search
│   ├── content_matcher.py          # Step 3: Content matching
│   ├── source_credibility.py       # Step 4: Source credibility
│   ├── verdict_engine.py           # Step 5: Verdict decision
│   ├── results_presenter.py        # Step 6: Results presentation
│   └── news_verification_system.py # Main orchestrator
├── templates/
│   └── index.html                  # Web UI
└── static/                         # CSS/JS assets
```

## 🎨 User Interface

The web interface provides:
- **Clean, modern design** with gradient backgrounds
- **Tab-based input** for text claims and URLs
- **Real-time verification** with loading indicator
- **Visual verdict display** (green for real, red for fake, yellow for unverified)
- **Detailed evidence section** with source information
- **Download options** for HTML and text reports
- **Recent verifications** display

## ⚙️ Technical Details

### Technologies Used
- **Backend**: Flask, aiohttp, asyncio
- **Frontend**: HTML5, CSS3, vanilla JavaScript
- **Text Processing**: difflib, regex
- **Web Scraping**: BeautifulSoup4, requests
- **Async Operations**: asyncio, aiohttp

### Performance
- Parallel searches across 5 platforms
- Similarity scoring using SequenceMatcher
- Efficient duplicate detection
- Optimized source credibility lookup

### Security
- CORS enabled for cross-origin requests
- Input validation and sanitization
- Safe error handling
- No sensitive data in responses

## 🧪 Example Usage

### Web Interface
1. Open `http://localhost:5000`
2. Paste a news claim or URL
3. Click "Verify News"
4. Review the results and download report

### Python Script
```python
from src.news_verification_system import NewsVerificationSystem
import asyncio

system = NewsVerificationSystem()

# Verify a claim
result = asyncio.run(system.verify_claim(
    "Government announces free money for everyone",
    "text"
))

print(f"Verdict: {result['verdict']}")
print(f"Confidence: {result['confidence_level']}")
print(f"Evidence: {result['supporting_evidence']}")

# Generate report
html_report = system.generate_report(result, 'html')
```

## 📊 Verdict Logic

### REAL ✅
- At least one trusted source publishes matching content (80%+ similarity)
- Multiple moderate sources confirm the claim
- Information from reliable journalism

### FAKE ❌
- No trusted sources publish matching content
- Only untrustworthy sources mention the claim
- Contradictions from reliable sources

### UNVERIFIED ⚠️
- Limited evidence available
- Conflicting information
- Insufficient source coverage

## 🔍 Special Cases Handled

- **Satire/Parody**: Identified and labeled as humorous content
- **Breaking News**: Flagged as "Developing Story" if very recent
- **Opinion Pieces**: Distinguished from factual reporting
- **Outdated News**: Flagged if old information presented as current

## 📈 Future Enhancements

- [ ] Machine learning for better source classification
- [ ] Database for storing verification history
- [ ] User accounts and saved verifications
- [ ] Social media source verification
- [ ] Multi-language support
- [ ] Browser extension
- [ ] Mobile app

## 🐛 Troubleshooting

### API Errors
- Check internet connection
- Verify API keys are correct
- Check API rate limits
- Review API documentation for each service

### Verification Timeouts
- Increase timeout values in `config/api_keys.py`
- Check network connectivity
- Verify API keys are active

### No Results Found
- Try different keywords
- Check if news is very recent or very old
- Verify claim is factual and not opinion

## 📝 License

This project is provided as-is for educational and verification purposes.

## 📞 Support

For issues or questions:
1. Check the troubleshooting section
2. Review API documentation
3. Check internet connectivity
4. Verify all dependencies are installed

## 🎓 Learning Resources

- [NewsAPI Documentation](https://newsapi.org/docs)
- [SERAPI Documentation](https://serpapi.com/docs)
- [Flask Documentation](https://flask.palletsprojects.com/)
- [Async Python Guide](https://docs.python.org/3/library/asyncio.html)

---

**Created**: February 2, 2026
**Version**: 1.0
**Status**: Production Ready
