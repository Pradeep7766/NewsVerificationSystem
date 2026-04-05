"""
STEP 4: Source Credibility Assessment
Evaluates trustworthiness of news sources
"""

from typing import Dict, List

class SourceCredibilityAssessor:
    """Assess credibility of news sources"""
    
    def __init__(self):
        # Define trusted sources
        self.trusted_sources = {
            # International news agencies
            'reuters', 'associated press', 'ap news', 'bbc', 'dw', 'reuters.com',
            # Major US newspapers
            'new york times', 'nytimes', 'washington post', 'wall street journal',
            'wsj', 'usa today', 'npr', 'cnn', 'abc news', 'cbs news', 'nbc news',
            'foxnews', 'msnbc',
            # International newspapers
            'guardian', 'the guardian', 'independent', 'ft.com', 'financial times',
            'the times', 'telegraph', 'independent.co.uk',
            # Specialized & regional reputable outlets
            'politico', 'axios', 'vox', 'bloomberg', 'cnbc', 'fortune', 'forbes',
            'al jazeera', 'vice news', 'propublica', 'investigative reporters',
            'pbs', 'pbs.org', 'public broadcasting',
            # Government & official sources
            'whitehouse.gov', 'congress.gov', 'senate.gov', 'house.gov',
            'state.gov', 'fbi.gov', 'cdc.gov', 'who.int', 'un.org',
            # Educational institutions
            'harvard', 'yale', 'mit', 'stanford', 'cambridge', 'oxford',
            '.edu', 'university', 'college',
            # Fact-checking organizations
            'snopes', 'factcheck.org', 'politifact', 'fullfact',
            'verificado', 'checkyourfact', 'truthorfiction'
        }
        
        # Moderate sources (reviewed carefully)
        self.moderate_sources = {
            'medium', 'substack', 'quartz', 'mashable', 'wired', 'ars technica',
            'theverge', 'engadget', 'techcrunch', 'businessinsider',
            'businessinsider.com', 'insider', 'yahoo', 'huffpost', 'buzzfeed',
            'daily beast', 'slate', 'salon', 'rawstory', 'alternet',
            'newsweek', 'time.com', 'theatlantic', 'theamericanconservative',
            'nationalreview', 'spectator', 'economist', 'economist.com',
            'theguardian', 'bbc.co.uk', 'sky.com', 'rt.com', 'xinhuanet'
        }
        
        # Untrustworthy sources (rejected)
        self.untrustworthy_sources = {
            # Clickbait & sensationalist
            'beforeitsnews', 'beforeitsnewscom', 'naturalnews', 'infowars',
            'davidicke', 'globalresearch', 'zerohedge',
            # Misinformation outlets
            'worldtruth', 'yournewswire', 'truepundit', 'the-real-truth',
            'fake news', 'hoax', 'debunked', 'conspiracy',
            # Unverified blogs
            'blogger.com', 'wordpress.com', 'tumblr.com', 'medium.com',
            'substack.com'  # Some are okay, but many are unverified
        }
    
    def assess_source_credibility(self, matches: List[Dict]) -> List[Dict]:
        """
        Assess credibility of all sources in matches
        Return matches with credibility ratings
        """
        credibility_results = []
        
        for match in matches:
            source_raw = match['article'].get('source', '')
            # Handle source as dict or string
            if isinstance(source_raw, dict):
                source = source_raw.get('name', '').lower().strip()
            else:
                source = str(source_raw).lower().strip()
            
            credibility = self._evaluate_source(source)
            
            match_with_credibility = {
                **match,
                'source_credibility': credibility['level'],
                'source_reputation_score': credibility['score'],
                'source_category': credibility['category'],
                'source_notes': credibility['notes'],
                'should_consider': credibility['level'] in ['trusted', 'moderate']
            }
            
            credibility_results.append(match_with_credibility)
        
        # Sort by credibility level (trusted first)
        credibility_results = sorted(
            credibility_results,
            key=lambda x: self._credibility_order(x['source_credibility']),
            reverse=True
        )
        
        return credibility_results
    
    def _evaluate_source(self, source: str) -> Dict:
        """Evaluate a single source"""
        if not source:
            return {
                'level': 'unknown',
                'score': 0.3,
                'category': 'Unknown',
                'notes': 'Source not identified'
            }
        
        source_lower = source.lower()
        
        # Check trusted sources
        for trusted in self.trusted_sources:
            if trusted in source_lower:
                return {
                    'level': 'trusted',
                    'score': 0.95,
                    'category': 'Trusted News Organization',
                    'notes': 'Major established news organization with editorial standards'
                }
        
        # Check moderate sources
        for moderate in self.moderate_sources:
            if moderate in source_lower:
                return {
                    'level': 'moderate',
                    'score': 0.65,
                    'category': 'Established Digital News',
                    'notes': 'Newer digital outlet with some editorial standards'
                }
        
        # Check untrustworthy sources
        for untrustworthy in self.untrustworthy_sources:
            if untrustworthy in source_lower:
                return {
                    'level': 'untrustworthy',
                    'score': 0.1,
                    'category': 'Unreliable Source',
                    'notes': 'Known for misinformation or lack of editorial standards'
                }
        
        # Unknown source - be cautious
        return {
            'level': 'unknown',
            'score': 0.4,
            'category': 'Unverified Source',
            'notes': 'Unknown or unverified source - requires additional verification'
        }
    
    def _credibility_order(self, level: str) -> int:
        """Order for sorting credibility levels"""
        order = {
            'trusted': 3,
            'moderate': 2,
            'unknown': 1,
            'untrustworthy': 0
        }
        return order.get(level, 0)
    
    def get_credibility_summary(self, assessed_matches: List[Dict]) -> Dict:
        """Get summary of source credibility across all matches"""
        summary = {
            'trusted_sources_count': 0,
            'moderate_sources_count': 0,
            'unknown_sources_count': 0,
            'untrustworthy_sources_count': 0,
            'trusted_sources': [],
            'moderate_sources': [],
            'overall_credibility': 'unknown'
        }
        
        for match in assessed_matches:
            source = match['article'].get('source', 'Unknown')
            credibility = match['source_credibility']
            
            if credibility == 'trusted':
                summary['trusted_sources_count'] += 1
                summary['trusted_sources'].append(source)
            elif credibility == 'moderate':
                summary['moderate_sources_count'] += 1
            elif credibility == 'untrustworthy':
                summary['untrustworthy_sources_count'] += 1
            else:
                summary['unknown_sources_count'] += 1
        
        # Determine overall credibility
        if summary['trusted_sources_count'] > 0:
            summary['overall_credibility'] = 'high'
        elif summary['moderate_sources_count'] > 0:
            summary['overall_credibility'] = 'moderate'
        elif summary['unknown_sources_count'] > 0:
            summary['overall_credibility'] = 'low'
        else:
            summary['overall_credibility'] = 'very_low'
        
        return summary
