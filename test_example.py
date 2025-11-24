#!/usr/bin/env python3
"""
Quick test script to verify the installation and run example analysis
"""

import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / "src"))

def test_imports():
    """Test that all modules can be imported"""
    print("Testing imports...")
    try:
        from data_loader import DataLoader
        from quality_detector import QualityDetector
        print("  ✓ Core modules imported successfully")
        return True
    except Exception as e:
        print(f"  ✗ Import failed: {e}")
        return False

def test_data_loading():
    """Test data loading functionality"""
    print("\nTesting data loading...")
    try:
        from data_loader import DataLoader
        loader = DataLoader("examples/sample_data.csv")
        df = loader.load()
        info = loader.get_basic_info()
        print(f"  ✓ Data loaded: {info['shape'][0]} rows, {info['shape'][1]} columns")
        return True, df
    except Exception as e:
        print(f"  ✗ Data loading failed: {e}")
        return False, None

def test_quality_detection(df):
    """Test quality detection"""
    print("\nTesting quality detection...")
    try:
        from quality_detector import QualityDetector
        detector = QualityDetector(df)
        results = detector.detect_all_issues()
        score = results['metrics']['quality_score']
        print(f"  ✓ Quality detection complete: Score = {score:.1f}/100")
        return True, results
    except Exception as e:
        print(f"  ✗ Quality detection failed: {e}")
        return False, None

def main():
    """Run all tests"""
    print("=" * 60)
    print("AI-Powered Data Quality Monitor - Installation Test")
    print("=" * 60)
    
    # Test imports
    if not test_imports():
        print("\n❌ Installation test failed at imports")
        return 1
    
    # Test data loading
    success, df = test_data_loading()
    if not success:
        print("\n❌ Installation test failed at data loading")
        return 1
    
    # Test quality detection
    success, results = test_quality_detection(df)
    if not success:
        print("\n❌ Installation test failed at quality detection")
        return 1
    
    print("\n" + "=" * 60)
    print("✅ All basic tests passed!")
    print("=" * 60)
    print("\nYou can now run the full analysis with:")
    print("  python main.py examples/sample_data.csv --no-gpt --no-ge")
    print("\nOr with all features:")
    print("  python main.py examples/sample_data.csv")
    print("=" * 60)
    
    return 0

if __name__ == "__main__":
    sys.exit(main())

