"""
STEP 2: Multi-Platform Simultaneous Search
Searches across 5 news platforms simultaneously
"""

import asyncio
import aiohttp
import time
from typing import Dict, List, Any
from datetime import datetime, timedelta
from config.api_keys import API_KEYS, PLATFORMS, SEARCH_CONFIG

class MultiPlatformSearch:
    """Search multiple news platforms simultaneously"""
    
    def __init__(self):
        self.api_keys = API_KEYS
        self.platforms = PLATFORMS
        self.config = SEARCH_CONFIG
        self.search_results = {}
        self.errors = {}
    
    async def search_all_platforms(self, keywords: List[str], claim: str) -> Dict[str, Any]:
        """
        Search all 5 platforms simultaneously
        Returns aggregated results from all platforms
        """
        start_time = time.time()
        
        # Create search query
        search_query = ' '.join(keywords)
        
        # Create tasks for all platforms
        tasks = [
            self._search_newsdata_io(search_query),
            self._search_mediastack(search_query),
            self._search_gnews(search_query),
            self._search_newsapi(search_query),
            self._search_serapi(search_query)
        ]
        
        # Run all searches concurrently
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        # Process results
        aggregated_results = {
            'newsdata_io': results[0] if isinstance(results[0], dict) else {'error': str(results[0])},
            'mediastack': results[1] if isinstance(results[1], dict) else {'error': str(results[1])},
            'gnews': results[2] if isinstance(results[2], dict) else {'error': str(results[2])},
            'newsapi': results[3] if isinstance(results[3], dict) else {'error': str(results[3])},
            'serapi': results[4] if isinstance(results[4], dict) else {'error': str(results[4])}
        }
        
        end_time = time.time()
        
        return {
            'claim': claim,
            'search_query': search_query,
            'search_results': aggregated_results,
            'total_articles': self._count_articles(aggregated_results),
            'search_duration': round(end_time - start_time, 2),
            'timestamp': datetime.now().isoformat()
        }
    
    async def _search_newsdata_io(self, query: str) -> Dict:
        """Search using Newsdata.io API"""
        try:
            async with aiohttp.ClientSession() as session:
                params = {
                    'q': query,
                    'apikey': self.api_keys['newsdata_io'],
                    'language': 'en',
                    'size': self.config['articles_per_platform']
                }
                
                async with session.get(
                    self.platforms['newsdata_io']['url'],
                    params=params,
                    timeout=aiohttp.ClientTimeout(total=self.platforms['newsdata_io']['timeout'])
                ) as response:
                    if response.status == 200:
                        data = await response.json()
                        return self._normalize_newsdata_io(data)
                    else:
                        return {'error': f'Status {response.status}', 'articles': []}
        except Exception as e:
            return {'error': str(e), 'articles': []}
    
    async def _search_mediastack(self, query: str) -> Dict:
        """Search using MediaStack API"""
        try:
            async with aiohttp.ClientSession() as session:
                params = {
                    'access_key': self.api_keys['mediastack'],
                    'keywords': query,
                    'languages': 'en',
                    'limit': self.config['articles_per_platform']
                }
                
                async with session.get(
                    self.platforms['mediastack']['url'],
                    params=params,
                    timeout=aiohttp.ClientTimeout(total=self.platforms['mediastack']['timeout'])
                ) as response:
                    if response.status == 200:
                        data = await response.json()
                        return self._normalize_mediastack(data)
                    else:
                        return {'error': f'Status {response.status}', 'articles': []}
        except Exception as e:
            return {'error': str(e), 'articles': []}
    
    async def _search_gnews(self, query: str) -> Dict:
        """Search using GNews API"""
        try:
            async with aiohttp.ClientSession() as session:
                params = {
                    'q': query,
                    'token': self.api_keys['gnews'],
                    'lang': 'en',
                    'max': self.config['articles_per_platform']
                }
                
                async with session.get(
                    self.platforms['gnews']['url'],
                    params=params,
                    timeout=aiohttp.ClientTimeout(total=self.platforms['gnews']['timeout'])
                ) as response:
                    if response.status == 200:
                        data = await response.json()
                        return self._normalize_gnews(data)
                    else:
                        return {'error': f'Status {response.status}', 'articles': []}
        except Exception as e:
            return {'error': str(e), 'articles': []}
    
    async def _search_newsapi(self, query: str) -> Dict:
        """Search using NewsAPI"""
        try:
            async with aiohttp.ClientSession() as session:
                params = {
                    'q': query,
                    'apiKey': self.api_keys['newsapi'],
                    'language': 'en',
                    'pageSize': self.config['articles_per_platform'],
                    'sortBy': 'relevancy'
                }
                
                async with session.get(
                    self.platforms['newsapi']['url'],
                    params=params,
                    timeout=aiohttp.ClientTimeout(total=self.platforms['newsapi']['timeout'])
                ) as response:
                    if response.status == 200:
                        data = await response.json()
                        return self._normalize_newsapi(data)
                    else:
                        return {'error': f'Status {response.status}', 'articles': []}
        except Exception as e:
            return {'error': str(e), 'articles': []}
    
    async def _search_serapi(self, query: str) -> Dict:
        """Search using SERAPI for Google News results"""
        try:
            async with aiohttp.ClientSession() as session:
                params = {
                    'q': query,
                    'api_key': self.api_keys['serapi'],
                    'engine': 'google_news',
                    'tbm': 'nws',
                    'num': self.config['articles_per_platform']
                }
                
                async with session.get(
                    self.platforms['serapi']['url'],
                    params=params,
                    timeout=aiohttp.ClientTimeout(total=self.platforms['serapi']['timeout'])
                ) as response:
                    if response.status == 200:
                        data = await response.json()
                        return self._normalize_serapi(data)
                    else:
                        return {'error': f'Status {response.status}', 'articles': []}
        except Exception as e:
            return {'error': str(e), 'articles': []}
    
    def _normalize_newsdata_io(self, data: Dict) -> Dict:
        """Normalize Newsdata.io response"""
        articles = []
        if 'results' in data:
            for article in data['results'][:self.config['articles_per_platform']]:
                articles.append({
                    'title': article.get('title', ''),
                    'description': article.get('description', ''),
                    'url': article.get('link', ''),
                    'source': article.get('source_id', ''),
                    'published_at': article.get('pubDate', ''),
                    'content': article.get('content', ''),
                    'platform': 'newsdata_io'
                })
        return {'articles': articles, 'status': 'success' if articles else 'no_results'}
    
    def _normalize_mediastack(self, data: Dict) -> Dict:
        """Normalize MediaStack response"""
        articles = []
        if 'data' in data:
            for article in data['data'][:self.config['articles_per_platform']]:
                articles.append({
                    'title': article.get('title', ''),
                    'description': article.get('description', ''),
                    'url': article.get('url', ''),
                    'source': article.get('source', ''),
                    'published_at': article.get('published_at', ''),
                    'content': article.get('content', ''),
                    'platform': 'mediastack'
                })
        return {'articles': articles, 'status': 'success' if articles else 'no_results'}
    
    def _normalize_gnews(self, data: Dict) -> Dict:
        """Normalize GNews response"""
        articles = []
        if 'articles' in data:
            for article in data['articles'][:self.config['articles_per_platform']]:
                articles.append({
                    'title': article.get('title', ''),
                    'description': article.get('description', ''),
                    'url': article.get('url', ''),
                    'source': article.get('source', {}).get('name', '') if isinstance(article.get('source'), dict) else '',
                    'published_at': article.get('publishedAt', ''),
                    'content': article.get('content', ''),
                    'platform': 'gnews'
                })
        return {'articles': articles, 'status': 'success' if articles else 'no_results'}
    
    def _normalize_newsapi(self, data: Dict) -> Dict:
        """Normalize NewsAPI response"""
        articles = []
        if 'articles' in data:
            for article in data['articles'][:self.config['articles_per_platform']]:
                articles.append({
                    'title': article.get('title', ''),
                    'description': article.get('description', ''),
                    'url': article.get('url', ''),
                    'source': article.get('source', {}).get('name', '') if isinstance(article.get('source'), dict) else '',
                    'published_at': article.get('publishedAt', ''),
                    'content': article.get('content', ''),
                    'platform': 'newsapi'
                })
        return {'articles': articles, 'status': 'success' if articles else 'no_results'}
    
    def _normalize_serapi(self, data: Dict) -> Dict:
        """Normalize SERAPI Google News response"""
        articles = []
        if 'news_results' in data:
            for article in data['news_results'][:self.config['articles_per_platform']]:
                articles.append({
                    'title': article.get('title', ''),
                    'description': article.get('snippet', ''),
                    'url': article.get('link', ''),
                    'source': article.get('source', ''),
                    'published_at': article.get('date', ''),
                    'content': article.get('snippet', ''),
                    'platform': 'serapi'
                })
        return {'articles': articles, 'status': 'success' if articles else 'no_results'}
    
    def _count_articles(self, results: Dict) -> int:
        """Count total articles across all platforms"""
        total = 0
        for platform, data in results.items():
            if isinstance(data, dict) and 'articles' in data:
                total += len(data['articles'])
        return total
