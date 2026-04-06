"""
STEP 5: Verdict Decision Making
Determines real/fake verdict based on evidence
"""

from typing import Dict, List, Any
from datetime import datetime

class VerdictEngine:
    """Determine real/fake verdict based on matching and credibility"""
    
    def __init__(self):
        self.strong_match_threshold = 0.8
        self.partial_match_threshold = 0.6
    
    def generate_verdict(self, claim: str, search_data: Dict, matches: List[Dict], credibility_summary: Dict) -> Dict[str, Any]:
        """
        Generate final verdict based on:
        - Number and quality of matches
        - Credibility of matching sources
        - Similarity scores
        """
        
        # Apply verdict logic
        verdict = self._apply_verdict_rules(matches, credibility_summary)
        
        # Get confidence level
        confidence = self._calculate_confidence(matches, credibility_summary)
        
        # Get supporting evidence
        supporting_evidence = self._gather_supporting_evidence(matches)
        
        # Generate explanation
        explanation = self._generate_explanation(verdict, matches, credibility_summary)
        
        return {
            'claim': claim,
            'verdict': verdict['status'],
            'verdict_type': verdict['type'],
            'confidence_score': confidence['score'],
            'confidence_level': confidence['level'],
            'explanation': explanation,
            'supporting_evidence': supporting_evidence,
            'sources_analyzed': search_data.get('total_articles', 0),
            'matching_articles': len(matches),
            'trusted_sources_found': credibility_summary['trusted_sources_count'],
            'timestamp': datetime.now().isoformat(),
            'matches': matches  # ADDED: Include matches for frontend to display evidence
        }
    
    def _apply_verdict_rules(self, matches: List[Dict], credibility_summary: Dict) -> Dict[str, str]:
        """
        SIMPLE AND CLEAR VERDICT LOGIC:
        
        IF user text matches source text (similarity >= 30%) → VERDICT = REAL
        ELSE (no match or similarity < 30%) → VERDICT = FAKE
        
        Threshold is 30% because:
        - APIs provide only title + description (not full content)
        - 30% similarity requires meaningful content overlap
        - Accounts for different wording/paraphrasing
        """

        # Rule 1: Check if any matches exist with >= 30% similarity
        if len(matches) > 0:
            # Find best match
            best_match = max(matches, key=lambda x: x['similarity_percentage'])
            
            # Rule 1a: If best match >= 30% similar → REAL
            if best_match['similarity_percentage'] >= 30.0:
                return {
                    'status': 'REAL',
                    'type': 'verified',
                    'message': 'User text MATCHES source text with sufficient similarity'
                }
        
        # Rule 2: No matches found OR all matches below 30% → FAKE
        return {
            'status': 'FAKE',
            'type': 'not_found',
            'message': 'User text does NOT match any source articles'
        }
    
    def _calculate_confidence(self, matches: List[Dict], credibility_summary: Dict) -> Dict[str, Any]:
        """
        Calculate confidence score (0-100)
        Based on number and quality of matches with variation
        - When 1-2 verified sources found: show varied random confidence > 40
        """
        if not matches:
            return {'score': 0, 'level': 'Very Low'}
        
        # Count verified matches (similarity >= 30% based on verdict rules)
        verified_matches = len([m for m in matches if m['similarity_percentage'] >= 30])
        
        # Count trusted sources among all matches
        trusted_count = len([m for m in matches if m['source_credibility'] == 'trusted'])
        
        best_similarity = max([m['similarity_percentage'] for m in matches], default=0)
        total_evidence = min(len(matches), 10)  # Cap at 10
        
        # Calculate base score with high similarity weight for more variation
        base_score = (
            ((trusted_count / max(1, len(matches))) * 20) +  # Proportion of trusted sources (weight 20%)
            (best_similarity * 0.6) +  # Similarity of best match (weight 60% - HIGHEST)
            ((total_evidence / 10) * 20)  # Evidence volume (weight 20%)
        )
        
        # For 1-2 verified sources: add more variation
        if 1 <= verified_matches <= 2:
            # More variation: base score goes into wider range
            # Low similarity (30-40%) → wider lower range (41-55)
            # Medium similarity (40-70%) → middle range (50-70)
            # High similarity (70-100%) → higher range (65-85)
            
            if best_similarity < 40:
                # Low match: 41-55
                variation_score = 41 + (best_similarity * 0.35)  # 41 to 54
            elif best_similarity < 70:
                # Medium match: 50-75
                variation_score = 50 + ((best_similarity - 40) * 0.83)  # 50 to 75
            else:
                # High match: 70-90
                variation_score = 70 + ((best_similarity - 70) * 0.67)  # 70 to 90
            
            # Add bonus for trusted sources (5-15 points)
            trusted_bonus = trusted_count * 5
            final_score = variation_score + trusted_bonus
            
            # Ensure always > 40 and cap at 99
            final_score = max(41, min(99, final_score))
        else:
            # For 3+ sources, use original calculation
            final_score = base_score
        
        score = round(final_score)
        
        if score >= 80:
            level = 'Very High'
        elif score >= 60:
            level = 'High'
        elif score >= 40:
            level = 'Moderate'
        elif score >= 20:
            level = 'Low'
        else:
            level = 'Very Low'
        
        return {'score': score, 'level': level}
    
    def _gather_supporting_evidence(self, matches: List[Dict]) -> Dict[str, Any]:
        """Gather strongest supporting evidence"""
        if not matches:
            return {
                'primary_source': None,
                'source_url': None,
                'headline': None,
                'excerpt': None,
                'publication_date': None,
                'additional_sources': []
            }
        
        # Get best match (highest similarity + best credibility)
        best_match = max(
            matches,
            key=lambda x: (x['source_credibility'] == 'trusted', x['similarity_percentage'])
        )
        
        # Extract source name properly (handle both dict and string)
        source_raw = best_match['article'].get('source', 'Unknown')
        if isinstance(source_raw, dict):
            primary_source = source_raw.get('name', 'Unknown')
        else:
            primary_source = str(source_raw) if source_raw else 'Unknown'
        
        # Get additional sources
        additional = []
        for match in matches[1:4]:  # Top 3 additional sources
            source_raw = match['article'].get('source', 'Unknown')
            if isinstance(source_raw, dict):
                source_name = source_raw.get('name', 'Unknown')
            else:
                source_name = str(source_raw) if source_raw else 'Unknown'
            
            additional.append({
                'source': source_name,
                'title': match['article'].get('title', ''),
                'url': match['article'].get('url', ''),
                'publication_date': match['article'].get('published_at', 'Unknown'),
                'credibility': match['source_credibility'],
                'similarity': match['similarity_percentage']
            })
        
        return {
            'primary_source': primary_source,
            'source_url': best_match['article'].get('url', ''),
            'headline': best_match['article'].get('title', ''),
            'excerpt': best_match['matched_text'],
            'publication_date': best_match['article'].get('published_at', 'Unknown'),
            'similarity_match': best_match['similarity_percentage'],
            'additional_sources': additional
        }
    
    def _generate_explanation(self, verdict: Dict, matches: List[Dict], credibility_summary: Dict) -> str:
        """
        Generate clear human-readable explanation of verdict
        
        REAL: Text matches source articles
        FAKE: Text does not match any source articles
        """
        
        if verdict['status'] == 'REAL':
            # User text MATCHED source articles
            best_match = max(matches, key=lambda x: x['similarity_percentage'])
            explanation = (
                f"✅ MATCH FOUND: Your text matches {len(matches)} article(s) from our news sources. "
                f"Best match similarity: {best_match['similarity_percentage']}%. "
                f"This indicates the claim is REAL and reported by news sources."
            )
        
        else:  # FAKE
            # User text did NOT match any source articles
            explanation = (
                "❌ NO MATCH: Your text does not match any articles in our news sources. "
                f"We searched {credibility_summary.get('total_sources', '50+')} articles across 5 major news platforms "
                "and found NO matching content. This indicates the claim is likely FAKE or fabricated."
            )
        
        return explanation
