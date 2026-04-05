#!/usr/bin/env python3
"""
Command-line interface for the News Verification System
Run without Flask web server
"""

import asyncio
import sys
import argparse
from datetime import datetime
from src.news_verification_system import NewsVerificationSystem


def print_section(title):
    """Print a formatted section header"""
    print(f"\n{'='*70}")
    print(f"  {title}")
    print(f"{'='*70}\n")


def print_verdict(verdict):
    """Print formatted verdict"""
    print(f"\n{'*'*70}")
    
    icon = '✅' if verdict['verdict'] == 'REAL' else ('❌' if verdict['verdict'] == 'FAKE' else '⚠️')
    print(f"{icon} VERDICT: {verdict['verdict']}")
    print(f"{'*'*70}\n")
    
    print(f"Confidence: {verdict['confidence_level']} ({verdict['confidence_score']}%)")
    print(f"Status: {verdict['verdict_type']}\n")


def print_claim(claim):
    """Print the claim"""
    print_section("ORIGINAL CLAIM")
    print(f"{claim}\n")


def print_explanation(explanation):
    """Print explanation"""
    print_section("EXPLANATION")
    print(f"{explanation}\n")


def print_statistics(verdict):
    """Print statistics"""
    print_section("STATISTICS")
    print(f"Sources Analyzed:      {verdict['sources_analyzed']}")
    print(f"Matching Articles:     {verdict['matching_articles']}")
    print(f"Trusted Sources Found: {verdict['trusted_sources_found']}\n")


def print_evidence(evidence):
    """Print supporting evidence"""
    print_section("SUPPORTING EVIDENCE")
    
    if evidence['primary_source']:
        print(f"Primary Source: {evidence['primary_source']}")
        print(f"Headline: {evidence['headline']}")
        print(f"Similarity: {evidence['similarity_match']}%")
        print(f"Published: {evidence['publication_date']}")
        print(f"URL: {evidence['source_url']}\n")
        
        if evidence['additional_sources']:
            print("Additional Confirming Sources:")
            for i, source in enumerate(evidence['additional_sources'], 1):
                print(f"\n  {i}. {source['source']}")
                print(f"     {source['title'][:80]}...")
                print(f"     Credibility: {source['credibility']} | Similarity: {source['similarity']}%")
    else:
        print("No matching articles found in trusted sources.\n")


def print_processing_info(info):
    """Print processing information"""
    print_section("VERIFICATION DETAILS")
    print(f"Keywords Used: {', '.join(info['keywords_used'])}")
    print(f"Search Duration: {info['search_duration_seconds']} seconds")
    print(f"Platforms Searched: {info['platforms_searched']}\n")
    
    if info['entities_extracted']:
        print("Entities Extracted:")
        entities = info['entities_extracted']
        if entities.get('dates'):
            print(f"  Dates: {', '.join(entities['dates'])}")
        if entities.get('numbers'):
            print(f"  Numbers: {', '.join(entities['numbers'][:5])}")
        if entities.get('organizations'):
            print(f"  Organizations: {', '.join(entities['organizations'][:5])}")
        print()


def save_report(verdict, format='text'):
    """Save report to file"""
    system = NewsVerificationSystem()
    report = system.generate_report(verdict, format)
    
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    filename = f"verification_report_{timestamp}.{format if format != 'text' else 'txt'}"
    
    with open(filename, 'w', encoding='utf-8') as f:
        f.write(report)
    
    print(f"✓ Report saved to: {filename}\n")


async def main():
    """Main CLI function"""
    parser = argparse.ArgumentParser(
        description='News Verification System - Check if news is real or fake',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python cli.py -t "Government announces free money for everyone"
  python cli.py -u https://example.com/news-article
  python cli.py -t "Breaking news story" --save --format html
        """
    )
    
    parser.add_argument(
        '-t', '--text',
        help='Text claim to verify'
    )
    parser.add_argument(
        '-u', '--url',
        help='URL to verify'
    )
    parser.add_argument(
        '--save',
        action='store_true',
        help='Save report to file'
    )
    parser.add_argument(
        '--format',
        choices=['text', 'html', 'json'],
        default='text',
        help='Report format (default: text)'
    )
    
    args = parser.parse_args()
    
    # Check for input
    if not args.text and not args.url:
        print("\n📰 News Verification System - CLI Mode\n")
        print("Usage: python cli.py -t <claim> OR python cli.py -u <url>")
        print("Use --help for more options\n")
        
        # Interactive mode
        print("Enter news claim (or 'exit' to quit):")
        claim = input("> ").strip()
        
        if claim.lower() == 'exit':
            sys.exit(0)
        
        input_type = 'text'
        user_input = claim
    else:
        if args.text:
            user_input = args.text
            input_type = 'text'
        else:
            user_input = args.url
            input_type = 'url'
    
    # Initialize system
    print("\n🔄 Starting verification process...\n")
    system = NewsVerificationSystem()
    
    try:
        # Run verification
        print(f"📝 Input Type: {input_type.upper()}")
        print(f"🔍 Verifying across 5 platforms...")
        print(f"⏱️  This may take 3-5 minutes...\n")
        
        verdict = await system.verify_claim(user_input, input_type)
        
        # Display results
        print_verdict(verdict)
        print_claim(verdict['claim'])
        print_explanation(verdict['explanation'])
        print_statistics(verdict)
        print_evidence(verdict['supporting_evidence'])
        print_processing_info(verdict['processing_info'])
        
        print_section("CONCLUSION")
        if verdict['verdict'] == 'REAL':
            print("✅ This news appears to be REAL and verifiable through trusted sources.")
        elif verdict['verdict'] == 'FAKE':
            print("❌ This news appears to be FAKE or unverifiable through trusted sources.")
        else:
            print("⚠️  Evidence is INCONCLUSIVE. More research is recommended.")
        print()
        
        # Save report if requested
        if args.save:
            save_report(verdict, args.format)
        
        print(f"Generated: {verdict['timestamp']}\n")
    
    except KeyboardInterrupt:
        print("\n\n⚠️  Verification cancelled by user.\n")
        sys.exit(1)
    
    except Exception as e:
        print(f"\n❌ Error: {str(e)}\n")
        sys.exit(1)


if __name__ == '__main__':
    asyncio.run(main())
