"""
STEP 6: Results Presentation
Display clear, evidence-based results
"""

from typing import Dict, Any
from datetime import datetime
import json

class ResultsPresenter:
    """Present verification results in clear, user-friendly format"""
    
    def __init__(self):
        self.templates = self._load_templates()
    
    def _load_templates(self) -> Dict:
        """Load presentation templates"""
        return {
            'real': {
                'icon': '✅',
                'badge': 'News Verified by Trusted Sources its Real',
                'color': 'green',
                'message': 'This news appears in trusted sources'
            },
            'fake': {
                'icon': '❌',
                'badge': 'News not Verified and found its Fake',
                'color': 'red',
                'message': 'No trusted sources found'
            },
            'unverified': {
                'icon': '⚠️',
                'badge': 'Mixed Information from Sources',
                'color': 'yellow',
                'message': 'Limited or conflicting evidence'
            }
        }
    
    def generate_html_report(self, verdict: Dict) -> str:
        """Generate HTML report for web display"""
        template = self.templates.get(verdict['verdict'].lower(), self.templates['unverified'])
        
        html = f"""
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>News Verification Report</title>
    <style>
        * {{ margin: 0; padding: 0; box-sizing: border-box; }}
        body {{
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Oxygen, Ubuntu, Cantarell, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            padding: 20px;
        }}
        .container {{
            max-width: 900px;
            margin: 0 auto;
        }}
        .header {{
            background: white;
            border-radius: 10px;
            padding: 40px;
            text-align: center;
            margin-bottom: 30px;
            box-shadow: 0 10px 30px rgba(0,0,0,0.2);
        }}
        .verdict-badge {{
            font-size: 60px;
            margin-bottom: 20px;
        }}
        .verdict-status {{
            font-size: 32px;
            font-weight: bold;
            margin-bottom: 10px;
            color: {self._get_color_code(template['color'])};
        }}
        .verdict-message {{
            font-size: 18px;
            color: #666;
            margin-bottom: 10px;
        }}
        .confidence {{
            font-size: 16px;
            color: #999;
            margin-top: 20px;
        }}
        .claim-section {{
            background: white;
            border-radius: 10px;
            padding: 25px;
            margin-bottom: 25px;
            box-shadow: 0 5px 15px rgba(0,0,0,0.1);
        }}
        .section-title {{
            font-size: 20px;
            font-weight: bold;
            margin-bottom: 15px;
            color: #333;
            border-bottom: 2px solid #667eea;
            padding-bottom: 10px;
        }}
        .claim-text {{
            font-size: 16px;
            line-height: 1.6;
            color: #333;
            background: #f8f9fa;
            padding: 15px;
            border-left: 4px solid #667eea;
            border-radius: 4px;
        }}
        .evidence-section {{
            background: white;
            border-radius: 10px;
            padding: 25px;
            margin-bottom: 25px;
            box-shadow: 0 5px 15px rgba(0,0,0,0.1);
        }}
        .primary-source {{
            background: #f0f4ff;
            padding: 20px;
            border-radius: 8px;
            margin-bottom: 20px;
            border-left: 4px solid #667eea;
        }}
        .source-title {{
            font-weight: bold;
            font-size: 16px;
            color: #333;
            margin-bottom: 8px;
        }}
        .source-info {{
            color: #666;
            font-size: 14px;
            line-height: 1.5;
        }}
        .source-link {{
            color: #667eea;
            text-decoration: none;
            word-break: break-all;
        }}
        .source-link:hover {{
            text-decoration: underline;
        }}
        .additional-sources {{
            margin-top: 20px;
        }}
        .source-item {{
            background: #f8f9fa;
            padding: 12px;
            border-radius: 6px;
            margin-bottom: 10px;
            font-size: 14px;
        }}
        .explanation {{
            background: #f8f9fa;
            padding: 20px;
            border-radius: 8px;
            line-height: 1.6;
            color: #333;
        }}
        .stats {{
            display: grid;
            grid-template-columns: 1fr 1fr 1fr;
            gap: 15px;
            margin-bottom: 25px;
        }}
        .stat-box {{
            background: #f8f9fa;
            padding: 15px;
            border-radius: 8px;
            text-align: center;
        }}
        .stat-number {{
            font-size: 28px;
            font-weight: bold;
            color: #667eea;
        }}
        .stat-label {{
            font-size: 12px;
            color: #999;
            margin-top: 5px;
        }}
        .timestamp {{
            text-align: center;
            color: #999;
            font-size: 12px;
            margin-top: 30px;
        }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <div class="verdict-badge">{template['icon']}</div>
            <div class="verdict-status">{verdict['verdict']}</div>
            <div class="verdict-message">{verdict['explanation'].split('.')[0]}.</div>
            <div class="confidence">
                Confidence: {verdict['confidence_level']} ({verdict['confidence_score']}%)
            </div>
        </div>
        
        <div class="claim-section">
            <div class="section-title">Original Claim</div>
            <div class="claim-text">{verdict['claim']}</div>
        </div>
        
        <div class="stats">
            <div class="stat-box">
                <div class="stat-number">{verdict['sources_analyzed']}</div>
                <div class="stat-label">Sources Analyzed</div>
            </div>
            <div class="stat-box">
                <div class="stat-number">{verdict['matching_articles']}</div>
                <div class="stat-label">Matching Articles</div>
            </div>
            <div class="stat-box">
                <div class="stat-number">{verdict['trusted_sources_found']}</div>
                <div class="stat-label">Trusted Sources</div>
            </div>
        </div>
        
        <div class="evidence-section">
            <div class="section-title">Verification Evidence</div>
"""
        
        # Add primary source if available
        if verdict['supporting_evidence']['primary_source']:
            html += f"""
            <div class="primary-source">
                <div class="source-title">Primary Source: {verdict['supporting_evidence']['primary_source']}</div>
                <div class="source-info">
                    <strong>Headline:</strong> {verdict['supporting_evidence']['headline']}<br>
                    <strong>Similarity:</strong> {verdict['supporting_evidence']['similarity_match']}%<br>
                    <strong>Published:</strong> {verdict['supporting_evidence']['publication_date']}<br>
                    <strong>URL:</strong> <a href="{verdict['supporting_evidence']['source_url']}" class="source-link" target="_blank">{verdict['supporting_evidence']['source_url']}</a>
                </div>
            </div>
"""
        
        # Add additional sources
        if verdict['supporting_evidence']['additional_sources']:
            html += """
            <div class="additional-sources">
                <strong>Additional Confirming Sources:</strong>
                <div style="margin-top: 10px;">
"""
            for source in verdict['supporting_evidence']['additional_sources']:
                html += f"""
                <div class="source-item">
                    <strong>{source['source']}</strong> - {source['title'][:80]}... 
                    <br><small>Similarity: {source['similarity']}% | Credibility: {source['credibility']}</small>
                </div>
"""
            html += """
                </div>
            </div>
"""
        
        html += f"""
        </div>
        
        <div class="claim-section">
            <div class="section-title">Analysis Explanation</div>
            <div class="explanation">{verdict['explanation']}</div>
        </div>
        
        <div class="claim-section">
            <div class="section-title">Verification Process</div>
            <div class="explanation">
                <strong>Our process included:</strong><br>
                ✓ Searched across 5 major news platforms simultaneously<br>
                ✓ Analyzed content matching with similarity scoring<br>
                ✓ Verified source credibility and editorial standards<br>
                ✓ Prioritized established news organizations<br>
                ✓ Results based on current available information
            </div>
        </div>
        
        <div class="timestamp">
            Report generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
        </div>
    </div>
</body>
</html>
"""
        return html
    
    def generate_text_report(self, verdict: Dict) -> str:
        """Generate plain text report"""
        template = self.templates.get(verdict['verdict'].lower(), self.templates['unverified'])
        
        text = f"""
{'='*60}
                    NEWS VERIFICATION REPORT
{'='*60}

{template['icon']} VERDICT: {verdict['verdict']}
Status: {verdict['verdict_type']}

Confidence Level: {verdict['confidence_level']} ({verdict['confidence_score']}%)

{'='*60}
CLAIM:
{'-'*60}
{verdict['claim']}

{'='*60}
EXPLANATION:
{'-'*60}
{verdict['explanation']}

{'='*60}
STATISTICS:
{'-'*60}
Sources Analyzed: {verdict['sources_analyzed']}
Matching Articles Found: {verdict['matching_articles']}
Trusted Sources Found: {verdict['trusted_sources_found']}

{'='*60}
PRIMARY EVIDENCE:
{'-'*60}
"""
        
        if verdict['supporting_evidence']['primary_source']:
            evidence = verdict['supporting_evidence']
            text += f"""
Source: {evidence['primary_source']}
Headline: {evidence['headline']}
Similarity: {evidence['similarity_match']}%
Published: {evidence['publication_date']}
URL: {evidence['source_url']}

"""
        
        if verdict['supporting_evidence']['additional_sources']:
            text += "Additional Confirming Sources:\n"
            for i, source in enumerate(verdict['supporting_evidence']['additional_sources'], 1):
                text += f"  {i}. {source['source']} - {source['title'][:60]}...\n"
                text += f"     Credibility: {source['credibility']} | Similarity: {source['similarity']}%\n"
        
        text += f"""
{'='*60}
VERIFICATION PROCESS:
{'-'*60}
Our analysis included:
✓ Multi-platform simultaneous search
✓ Content matching with similarity scoring
✓ Source credibility verification
✓ Editorial standards assessment
✓ Current information analysis

Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
{'='*60}
"""
        return text
    
    def generate_json_report(self, verdict: Dict) -> str:
        """Generate JSON report for API responses"""
        return json.dumps(verdict, indent=2, default=str)
    
    def _get_color_code(self, color: str) -> str:
        """Get hex color code"""
        colors = {
            'green': '#22c55e',
            'red': '#ef4444',
            'yellow': '#eab308'
        }
        return colors.get(color, '#6366f1')
