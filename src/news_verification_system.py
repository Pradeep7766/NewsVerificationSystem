"""
Main Application Orchestrator
Coordinates all steps of the news verification workflow
"""

import asyncio
from typing import Dict, Any
from src.input_processor import InputProcessor
from src.multi_platform_search import MultiPlatformSearch
from src.content_matcher import ContentMatcher
from src.source_credibility import SourceCredibilityAssessor
from src.verdict_engine import VerdictEngine
from src.results_presenter import ResultsPresenter

class NewsVerificationSystem:
    """Main orchestrator for the complete news verification workflow"""
    
    def __init__(self):
        self.input_processor = InputProcessor()
        self.search_engine = MultiPlatformSearch()
        self.content_matcher = ContentMatcher()
        self.credibility_assessor = SourceCredibilityAssessor()
        self.verdict_engine = VerdictEngine()
        self.results_presenter = ResultsPresenter()
    
    async def verify_claim(self, user_input: str, input_type: str = 'text') -> Dict[str, Any]:
        """
        Complete workflow: process input → search → match → assess → decide → present
        
        Args:
            user_input: Text or URL to verify
            input_type: 'text' or 'url'
        
        Returns:
            Complete verification result with verdict
        """
        
        # STEP 1: Process input
        if input_type == 'url':
            step1_result = self.input_processor.process_url_input(user_input)
        else:
            step1_result = self.input_processor.process_text_input(user_input)
        
        if 'error' in step1_result:
            return {'error': step1_result['error']}
        
        # STEP 2: Multi-platform search
        step2_result = await self.search_engine.search_all_platforms(
            step1_result['keywords'],
            step1_result['cleaned_claim']
        )
        
        # STEP 3: Content matching
        step3_result = self.content_matcher.match_claim_with_results(
            step1_result['cleaned_claim'],
            step2_result
        )
        
        # STEP 4: Source credibility assessment
        step4_result = self.credibility_assessor.assess_source_credibility(
            step3_result['matches']
        )
        credibility_summary = self.credibility_assessor.get_credibility_summary(step4_result)
        
        # STEP 5: Verdict decision
        step5_result = self.verdict_engine.generate_verdict(
            step1_result['cleaned_claim'],
            step2_result,
            step4_result,
            credibility_summary
        )
        
        # Add original claim and processing info
        step5_result['original_input'] = user_input
        step5_result['processing_info'] = {
            'keywords_used': step1_result['keywords'],
            'entities_extracted': step1_result['entities'],
            'search_duration_seconds': step2_result['search_duration'],
            'platforms_searched': 5
        }
        
        return step5_result
    
    def generate_report(self, verdict: Dict, format: str = 'html') -> str:
        """
        Generate report in specified format
        
        Args:
            verdict: Verdict dictionary from verify_claim
            format: 'html', 'text', or 'json'
        
        Returns:
            Formatted report string
        """
        
        if format == 'html':
            return self.results_presenter.generate_html_report(verdict)
        elif format == 'text':
            return self.results_presenter.generate_text_report(verdict)
        elif format == 'json':
            return self.results_presenter.generate_json_report(verdict)
        else:
            return self.results_presenter.generate_html_report(verdict)


# Convenience function for async execution
def verify_news(user_input: str, input_type: str = 'text') -> Dict[str, Any]:
    """
    Sync wrapper for async verification
    Use this for simple single-threaded execution
    """
    system = NewsVerificationSystem()
    return asyncio.run(system.verify_claim(user_input, input_type))
