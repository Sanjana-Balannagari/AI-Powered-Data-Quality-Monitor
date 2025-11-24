#!/usr/bin/env python3
"""
AI-Powered Data Quality Monitor
Main entry point for the application

Usage:
    python main.py <csv_file_path> [--output-dir OUTPUT_DIR] [--no-gpt] [--no-ge]
"""

import argparse
import sys
import os
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / "src"))

from data_loader import DataLoader
from quality_detector import QualityDetector
from ge_validator import GEValidator
from gpt_analyzer import GPTAnalyzer
from report_generator import ReportGenerator
import config


def main():
    """
    Main function to orchestrate the data quality monitoring pipeline.
    """
    parser = argparse.ArgumentParser(
        description="AI-Powered Data Quality Monitor - Comprehensive data quality assessment tool"
    )
    parser.add_argument(
        'csv_file',
        type=str,
        help='Path to the CSV file to analyze'
    )
    parser.add_argument(
        '--output-dir',
        type=str,
        default=config.REPORT_OUTPUT_DIR,
        help=f'Output directory for reports (default: {config.REPORT_OUTPUT_DIR})'
    )
    parser.add_argument(
        '--no-gpt',
        action='store_true',
        help='Skip GPT-4 analysis (useful if API key is not available)'
    )
    parser.add_argument(
        '--no-ge',
        action='store_true',
        help='Skip Great Expectations validation'
    )
    parser.add_argument(
        '--api-key',
        type=str,
        default=None,
        help='OpenAI API key (overrides .env file)'
    )
    
    args = parser.parse_args()
    
    print("=" * 60)
    print("AI-Powered Data Quality Monitor")
    print("=" * 60)
    print()
    
    # Step 1: Load Data
    print("Step 1: Loading dataset...")
    try:
        loader = DataLoader(args.csv_file)
        df = loader.load()
        dataset_info = loader.get_basic_info()
        print(f"✓ Dataset loaded: {dataset_info['shape'][0]} rows, {dataset_info['shape'][1]} columns\n")
    except Exception as e:
        print(f"❌ Error loading dataset: {str(e)}")
        sys.exit(1)
    
    # Step 2: Detect Quality Issues
    print("Step 2: Detecting data quality issues...")
    detector = QualityDetector(df)
    quality_results = detector.detect_all_issues()
    print()
    
    # Step 3: Great Expectations Validation
    ge_results = None
    if not args.no_ge:
        print("Step 3: Running Great Expectations validation...")
        try:
            validator = GEValidator(df)
            validator.generate_expectation_suite()
            ge_results = validator.validate()
            print()
        except Exception as e:
            print(f"⚠ Warning: Great Expectations validation failed: {str(e)}")
            print("  Continuing without GE results...\n")
    else:
        print("Step 3: Skipping Great Expectations validation (--no-ge flag)\n")
    
    # Step 4: GPT-4 Analysis
    gpt_analysis = None
    if not args.no_gpt:
        print("Step 4: Generating AI-powered analysis...")
        try:
            analyzer = GPTAnalyzer(api_key=args.api_key)
            gpt_analysis = analyzer.analyze_quality_issues(quality_results, dataset_info)
            print()
        except Exception as e:
            print(f"⚠ Warning: GPT-4 analysis failed: {str(e)}")
            print("  Continuing without GPT-4 analysis...\n")
    else:
        print("Step 4: Skipping GPT-4 analysis (--no-gpt flag)\n")
    
    # Step 5: Generate Report
    print("Step 5: Generating comprehensive report...")
    report_gen = ReportGenerator(output_dir=args.output_dir)
    report_path = report_gen.generate_report(
        dataset_info=dataset_info,
        quality_results=quality_results,
        ge_results=ge_results,
        gpt_analysis=gpt_analysis
    )
    
    print()
    print("=" * 60)
    print("Analysis Complete!")
    print("=" * 60)
    print(f"📊 Quality Score: {quality_results['metrics']['quality_score']:.1f}/100")
    print(f"📄 Report saved to: {report_path}")
    print()
    print("Next Steps:")
    print("  1. Review the generated report")
    print("  2. Address critical issues identified")
    print("  3. Re-run analysis after data cleaning")
    print("=" * 60)


if __name__ == "__main__":
    main()

