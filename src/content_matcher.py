"""
STEP 3: Content Matching Analysis
Compares user claim with search results and calculates similarity
"""

from typing import Dict, List, Any
from difflib import SequenceMatcher
import re

class ContentMatcher:
    """Match and compare user claims with search results"""
    
    def __init__(self):
        self.similarity_threshold = 0.30 
    
    def match_claim_with_results(self, claim: str, search_results: Dict) -> Dict[str, Any]:
        """
        MATCH USER CLAIM WITH SOURCE ARTICLES
        
        Logic:
        1. Extract all articles from 5 news platforms
        2. For each article, calculate similarity score (0-100%)
        3. If similarity >= 30% → Add to matches (REAL)
        4. If similarity < 30% → Discard (not similar enough)
        
        Result: List of matches showing user text matches source text
        """
        matches = []
        
        all_articles = self._extract_all_articles(search_results)
        
        unique_articles = self._remove_duplicates(all_articles)
        
        claim_keywords = self._extract_keywords_from_text(claim)
        
        for article in unique_articles:
            similarity = self._calculate_similarity(claim, article)
            
            final_score = similarity['score']
            
            if final_score >= self.similarity_threshold:
                match = {
                    'article': article,
                    'similarity_score': final_score,
                    'similarity_percentage': round(final_score * 100, 2),
                    'match_type': self._categorize_match(final_score),
                    'matched_text': similarity['matched_text'],
                    'platform': article.get('platform', 'unknown')
                }
                matches.append(match)
        
        matches = sorted(matches, key=lambda x: x['similarity_score'], reverse=True)
        
        return {
            'claim': claim,
            'total_articles_analyzed': len(unique_articles),
            'matching_articles': len(matches),
            'matches': matches,
            'match_breakdown': self._get_match_breakdown(matches)
        }
    
    def _extract_all_articles(self, search_results: Dict) -> List[Dict]:
        """Extract articles from all platforms"""
        all_articles = []
        
        if 'search_results' in search_results:
            for platform, data in search_results['search_results'].items():
                if isinstance(data, dict) and 'articles' in data:
                    all_articles.extend(data['articles'])
        
        return all_articles
    
    def _remove_duplicates(self, articles: List[Dict]) -> List[Dict]:
        """
        Remove duplicate articles based on title similarity
        Keep first occurrence
        """
        unique = []
        seen_titles = set()
        
        for article in articles:
            title = article.get('title', '').lower().strip()
            
            is_duplicate = False
            for seen_title in seen_titles:
                similarity = SequenceMatcher(None, title, seen_title).ratio()
                if similarity > 0.85:  # Very similar titles
                    is_duplicate = True
                    break
            
            if not is_duplicate:
                unique.append(article)
                seen_titles.add(title)
        
        return unique
    
    def _calculate_similarity(self, claim: str, article: Dict) -> Dict[str, Any]:
        """
        Calculate similarity between claim and article
        Uses keyword matching + substring matching for better accuracy
        """
        claim_cleaned = self._normalize_text(claim)
        
        title = self._normalize_text(article.get('title', ''))
        description = self._normalize_text(article.get('description', ''))
        content = self._normalize_text(article.get('content', ''))
        
        claim_keywords = set(word for word in claim_cleaned.split() if len(word) > 2)
        
        title_sim = self._calculate_field_similarity(claim_cleaned, claim_keywords, title)
        
        desc_sim = self._calculate_field_similarity(claim_cleaned, claim_keywords, description)
        

        total_score = (title_sim * 0.6) + (desc_sim * 0.4)
        
        matched_text = self._find_matched_text(claim_cleaned, title, description, content)
        
        return {
            'score': total_score,
            'title_similarity': title_sim,
            'description_similarity': desc_sim,
            'content_similarity': 0,  # Not using this field
            'matched_text': matched_text
        }
    
    def _calculate_field_similarity(self, claim: str, claim_keywords: set, field: str) -> float:
        """
        Calculate similarity for a single field using multiple methods
        Combines substring matching and keyword overlap
        Optimized for news articles with limited text (title + description only)
        """
        if not field:
            return 0.0
        
        if claim in field:
            return 1.0
        
        field_words = set(field.split())
        
        if not claim_keywords:
            return 0.0
        
        keyword_matches = claim_keywords.intersection(field_words)
        keyword_overlap = len(keyword_matches) / len(claim_keywords)
        
        sequence_sim = SequenceMatcher(None, claim, field).ratio()
        
        min_substring_length = max(3, len(claim) // 4)
        substring_match = self._has_significant_substring_match(claim, field, min_substring_length)
        
        
        if keyword_overlap >= 0.75:  # 3 out of 4 keywords
            base_score = 0.75 + (keyword_overlap * 0.15)
        elif keyword_overlap >= 0.5:  # At least 2 out of 4 keywords
            base_score = 0.50 + (keyword_overlap * 0.2)
        elif keyword_overlap >= 0.25:  # At least 1 keyword present
            base_score = (keyword_overlap * 0.5) + (sequence_sim * 0.40)
        else:  # No keywords at all, but may still be related
            base_score = sequence_sim * 0.7
        
        if substring_match:
            base_score = min(1.0, base_score + 0.30)  # Increased bonus from 0.25 to 0.30
        
        return min(base_score, 1.0)
    
    def _has_significant_substring_match(self, claim: str, field: str, min_length: int) -> bool:
        """Check if claim has a significant substring match in field"""
        # Check various substrings of the claim
        words = claim.split()
        
        # Try sequences of 2-4 consecutive words
        for length in range(min(4, len(words)), 1, -1):
            for i in range(len(words) - length + 1):
                substring = ' '.join(words[i:i+length])
                if substring in field and len(substring) >= min_length:
                    return True
        
        return False
    
    def _normalize_text(self, text: str) -> str:
        """Normalize text for comparison"""
        # Handle None or empty strings
        if not text:
            return ''
        
        # Convert to lowercase
        text = str(text).lower()
        # Remove special characters but keep spaces
        text = re.sub(r'[^\w\s]', '', text)
        # Remove extra spaces
        text = re.sub(r'\s+', ' ', text).strip()
        return text
    
    def _find_matched_text(self, claim: str, title: str, description: str, content: str) -> str:
        """Find actual matched text from article"""
        for article_text in [title, description, content]:
            if article_text and len(article_text) > 0:
                # Get first 100 characters of the best matching field
                if SequenceMatcher(None, claim, article_text).ratio() > 0.5:
                    return article_text[:150] + '...' if len(article_text) > 150 else article_text
        return ''
    
    def _categorize_match(self, similarity_score: float) -> str:
        """
        Categorize match based on similarity score
        Strong: 80-100%
        Partial: 60-79%
        Weak: Below 60%
        """
        if similarity_score >= 0.8:
            return 'Strong Match'
        elif similarity_score >= 0.6:
            return 'Partial Match'
        else:
            return 'Weak Match'
    
    def _get_match_breakdown(self, matches: List[Dict]) -> Dict[str, int]:
        """Count matches by type"""
        breakdown = {
            'strong_match': 0,
            'partial_match': 0,
            'weak_match': 0,
            'total': len(matches)
        }
        
        for match in matches:
            if match['match_type'] == 'Strong Match':
                breakdown['strong_match'] += 1
            elif match['match_type'] == 'Partial Match':
                breakdown['partial_match'] += 1
            else:
                breakdown['weak_match'] += 1
        
        return breakdown
    
    def _extract_keywords_from_text(self, text: str) -> List[str]:
        """Extract important keywords from text"""
        # Remove common stop words
        stop_words = {'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for', 'of', 'is', 'are', 'was', 'were'}
        
        text_lower = text.lower()
        # Remove special characters
        text_clean = re.sub(r'[^\w\s]', '', text_lower)
        
        words = [w for w in text_clean.split() if w not in stop_words and len(w) > 2]
        
        # Remove duplicates while preserving order
        seen = set()
        unique = []
        for w in words:
            if w not in seen:
                unique.append(w)
                seen.add(w)
        
        return unique[:8]  # Return top 8 keywords
    
    def _calculate_keyword_match(self, claim_keywords: List[str], article: Dict) -> float:
        """
        Calculate how many keywords from claim appear in article
        Returns a score based on keyword overlap
        """
        if not claim_keywords:
            return 0.0
        
        article_text = (
            (article.get('title', '') + ' ' + 
             article.get('description', '') + ' ' + 
             article.get('content', ''))
        ).lower()
        
        # Count how many keywords appear in article
        keyword_matches = sum(1 for kw in claim_keywords if kw in article_text)
        
        # Score: proportion of keywords found
        score = keyword_matches / len(claim_keywords)
        
        return score
