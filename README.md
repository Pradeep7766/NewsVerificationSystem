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

- **OCR Support**: Extract text from images
  - Upload image containing news headline or article
  - Automatic text extraction using Tesseract OCR
  - Verification of extracted text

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
2. Choose input method:
   - **Text**: Paste a news claim directly
   - **URL**: Provide a news article link
   - **Image**: Upload an image with news (OCR extraction)
3. Click "Verify News"
4. Review results and download report if needed

### Command Line

```bash
# Verify text claim
python cli.py -t "SpaceX launches new satellite"

# Verify URL
python cli.py -u "https://example.com/article"

# Save as HTML report
python cli.py -t "Your claim" --save --format html

# Save as JSON
python cli.py -t "Your claim" --save --format json
```

### Python Script

```python
from src.news_verification_system import NewsVerificationSystem
import asyncio

system = NewsVerificationSystem()

# Verify a claim
result = asyncio.run(system.verify_claim(
    "Breaking: Major discovery in science",
    "text"
))

print(f"Verdict: {result['verdict']}")
print(f"Confidence: {result['confidence_score']}")
print(f"Explanation: {result['explanation']}")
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

## .gitignore Files

The project includes a comprehensive `.gitignore` that excludes:

- `__pycache__/` - Python cache files
- `*.pyc`, `*.pyo` - Compiled Python files
- `config/api_keys.py` - Sensitive API keys
- `.env` files - Environment variables
- `debug_*.py`, `test_*.py` - Debug and test files
- `static/uploads/` - Temporary OCR uploads
- `.vscode/`, `.idea/` - IDE configuration

**Note**: These files cannot be added to the GitHub repository. Always keep API keys private.

## 📞 Support

For issues or questions:

1. Check the troubleshooting section
2. Review API documentation
3. Check internet connectivity
4. Verify all dependencies are installed

## 🌐 GitHub Repository

This project is hosted on GitHub. To clone and setup locally:

```bash
git clone https://github.com/YOUR_USERNAME/FakeNewsVerification.git
cd FakeNewsVerification
python -m venv venv
venv\Scripts\activate  # On Windows
pip install -r requirements.txt
python app.py
```

### Contributing

Feel free to fork, submit issues, and create pull requests for improvements.

## 🎓 Learning Resources

- [NewsAPI Documentation](https://newsapi.org/docs)
- [SERAPI Documentation](https://serpapi.com/docs)
- [Flask Documentation](https://flask.palletsprojects.com/)
- [Async Python Guide](https://docs.python.org/3/library/asyncio.html)

---

**Created**: February 2, 2026
**Last Updated**: April 5, 2026
**Version**: 2.0
**Status**: Production Ready
**Project Type**: Academic/Educational News Verification System
