"""
STEP 1: Process User Input
Extracts and cleans claims from text or URLs
"""

import re
import json
from urllib.parse import urlparse
import requests
from typing import Dict, List, Tuple

class InputProcessor:
    """Processes user input - text or URL - and extracts clean claims"""
    
    def __init__(self):
        self.stop_words = {
            'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for',
            'of', 'with', 'by', 'from', 'as', 'is', 'was', 'are', 'been', 'be'
        }
        self.emotional_words = {
            'shocking', 'amazing', 'unbelievable', 'incredible', 'outrageous',
            'disgusting', 'horrible', 'terrible', 'wonderful', 'fantastic',
            'must see', 'breaking', 'exclusive', 'viral', 'trending',
            'alert', 'warning', 'urgent', 'crisis', 'scandal'
        }
    
    def process_text_input(self, text: str) -> Dict:
        """
        Process direct text input from user
        Returns: dict with cleaned claim and metadata
        """
        if not text or len(text.strip()) < 10:
            return {'error': 'Text too short. Please provide at least 10 characters.'}
        
        original_text = text.strip()
        
        # Extract main claim (first sentence or 20 words, whichever is shorter)
        claim = self._extract_claim(original_text)
        
        # Clean the claim
        cleaned_claim = self._clean_claim(claim)
        
        # Extract key entities
        entities = self._extract_entities(cleaned_claim)
        
        # Extract keywords for search
        keywords = self._extract_keywords(cleaned_claim)
        
        return {
            'input_type': 'text',
            'original_input': original_text,
            'claim': claim,
            'cleaned_claim': cleaned_claim,
            'entities': entities,
            'keywords': keywords,
            'word_count': len(cleaned_claim.split())
        }
    
    def process_url_input(self, url: str) -> Dict:
        """
        Process URL input - fetch article and extract main claim
        Returns: dict with extracted claim and metadata
        """
        if not self._is_valid_url(url):
            return {'error': 'Invalid URL format'}
        
        try:
            # Fetch article content
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            }
            response = requests.get(url, headers=headers, timeout=10)
            response.raise_for_status()
            
            # Extract title and main text (simplified)
            from bs4 import BeautifulSoup
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Try to get title
            title = None
            if soup.find('h1'):
                title = soup.find('h1').get_text().strip()
            elif soup.find('title'):
                title = soup.find('title').get_text().strip()
            
            if not title:
                return {'error': 'Could not extract title from URL'}
            
            # Clean the title
            cleaned_claim = self._clean_claim(title)
            
            # Extract entities and keywords
            entities = self._extract_entities(cleaned_claim)
            keywords = self._extract_keywords(cleaned_claim)
            
            return {
                'input_type': 'url',
                'original_url': url,
                'claim': title,
                'cleaned_claim': cleaned_claim,
                'entities': entities,
                'keywords': keywords,
                'word_count': len(cleaned_claim.split())
            }
        
        except Exception as e:
            return {'error': f'Could not fetch URL: {str(e)}'}
    
    def _is_valid_url(self, url: str) -> bool:
        """Validate URL format"""
        try:
            result = urlparse(url)
            return all([result.scheme in ['http', 'https'], result.netloc])
        except:
            return False
    
    def _extract_claim(self, text: str) -> str:
        """Extract main claim - first sentence or first 20 words"""
        # Get first sentence
        sentences = re.split(r'[.!?]+', text)
        first_sentence = sentences[0].strip()
        
        # If too short, use first 20 words
        words = first_sentence.split()
        if len(words) < 5:
            words = text.split()[:20]
        
        return ' '.join(words[:20]).strip()
    
    def _clean_claim(self, text: str) -> str:
        """
        Remove emotional language and opinions
        Keep only factual statement
        """
        # Remove URLs
        text = re.sub(r'http\S+|www.\S+', '', text)
        
        # Remove extra spaces
        text = re.sub(r'\s+', ' ', text).strip()
        
        # Remove quotation marks
        text = text.strip('"\'')
        
        # Remove emotional intensifiers
        for word in self.emotional_words:
            text = re.sub(r'\b' + word + r'\b', '', text, flags=re.IGNORECASE)
        
        # Remove extra spaces again
        text = re.sub(r'\s+', ' ', text).strip()
        
        return text
    
    def _extract_entities(self, text: str) -> Dict[str, List[str]]:
        """
        Extract key entities: people, organizations, dates, locations
        Simplified version - looks for patterns
        """
        entities = {
            'people': [],
            'organizations': [],
            'dates': [],
            'numbers': []
        }
        
        # Find dates (DD/MM/YYYY, MM-DD-YYYY, etc.)
        dates = re.findall(
            r'\b\d{1,2}[\/-]\d{1,2}[\/-]\d{4}\b|\b(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]* \d{1,2},? \d{4}\b',
            text,
            re.IGNORECASE
        )
        entities['dates'] = dates
        
        # Find numbers
        numbers = re.findall(r'\b\d+(?:,\d{3})*(?:\.\d+)?\b', text)
        entities['numbers'] = numbers[:5]  # Limit to 5
        
        # Find capitalized words (potential people/organizations)
        words = text.split()
        for word in words:
            if word and word[0].isupper() and len(word) > 2:
                if word not in entities['people'] and word not in entities['organizations']:
                    entities['organizations'].append(word)
        
        return entities
    
    def _extract_keywords(self, text: str) -> List[str]:
        """
        Extract important keywords for search
        Remove stop words, get nouns and verbs
        """
        words = text.lower().split()
        keywords = [
            word.strip('.,!?;:"\'') 
            for word in words 
            if word.strip('.,!?;:"\'') not in self.stop_words 
            and len(word.strip('.,!?;:"\'')) > 2
        ]
        
        # Remove duplicates while preserving order
        seen = set()
        unique_keywords = []
        for keyword in keywords:
            if keyword not in seen:
                unique_keywords.append(keyword)
                seen.add(keyword)
        
        return unique_keywords[:10]  # Return top 10 keywords
