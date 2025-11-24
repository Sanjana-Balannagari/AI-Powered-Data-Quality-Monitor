"""
Data Quality Detection Module
Automatically detects various data quality issues including:
- Missing values
- Inconsistent data types
- Outliers
- Duplicates
- Schema drift
"""

import pandas as pd
import numpy as np
from typing import Dict, List, Any, Optional
try:
    from scipy import stats
    HAS_SCIPY = True
except ImportError:
    HAS_SCIPY = False
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))
import config


class QualityDetector:
    """
    A comprehensive data quality detection class.
    
    This class identifies common data quality issues that can impact
    downstream analysis and machine learning models.
    """
    
    def __init__(self, df: pd.DataFrame):
        """
        Initialize the QualityDetector with a DataFrame.
        
        Args:
            df: Pandas DataFrame to analyze
        """
        self.df = df.copy()
        self.issues: Dict[str, Any] = {}
        self.metrics: Dict[str, Any] = {}
        
    def detect_all_issues(self) -> Dict[str, Any]:
        """
        Run all quality detection methods and return comprehensive results.
        
        Returns:
            Dictionary containing all detected issues and metrics
        """
        print("🔍 Starting comprehensive data quality analysis...")
        
        self.detect_missing_values()
        self.detect_type_inconsistencies()
        self.detect_outliers()
        self.detect_duplicates()
        self.calculate_quality_score()
        
        return {
            'issues': self.issues,
            'metrics': self.metrics,
            'summary': self._generate_summary()
        }
    
    def detect_missing_values(self) -> Dict[str, Any]:
        """
        Detect missing values in the dataset.
        
        Returns:
            Dictionary with missing value statistics
        """
        missing_counts = self.df.isnull().sum()
        missing_percentages = (missing_counts / len(self.df)) * 100
        
        problematic_columns = missing_percentages[missing_percentages > 
                                                  config.MISSING_VALUE_THRESHOLD * 100].to_dict()
        
        self.issues['missing_values'] = {
            'total_missing': int(missing_counts.sum()),
            'columns_with_missing': missing_counts[missing_counts > 0].to_dict(),
            'missing_percentages': missing_percentages.to_dict(),
            'problematic_columns': problematic_columns,
            'severity': 'high' if len(problematic_columns) > 0 else 'low'
        }
        
        print(f"  ✓ Missing values: {int(missing_counts.sum())} total")
        return self.issues['missing_values']
    
    def detect_type_inconsistencies(self) -> Dict[str, Any]:
        """
        Detect inconsistent data types and potential type issues.
        
        Returns:
            Dictionary with type inconsistency information
        """
        type_issues = {}
        
        for col in self.df.columns:
            issues = []
            
            # Check for mixed types in object columns
            if self.df[col].dtype == 'object':
                # Try to detect if column should be numeric
                numeric_count = 0
                for val in self.df[col].dropna():
                    try:
                        float(str(val).replace(',', ''))
                        numeric_count += 1
                    except (ValueError, AttributeError):
                        pass
                
                if numeric_count > len(self.df[col].dropna()) * 0.5:
                    issues.append({
                        'type': 'potentially_numeric',
                        'description': f'Column appears numeric but stored as object'
                    })
            
            # Check for date-like strings in non-datetime columns
            if self.df[col].dtype == 'object':
                date_like = 0
                for val in self.df[col].dropna().head(100):  # Sample first 100
                    val_str = str(val).strip()
                    if '/' in val_str or '-' in val_str:
                        try:
                            pd.to_datetime(val_str)
                            date_like += 1
                        except:
                            pass
                
                if date_like > 10:
                    issues.append({
                        'type': 'potentially_datetime',
                        'description': f'Column may contain date values'
                    })
            
            if issues:
                type_issues[col] = issues
        
        self.issues['type_inconsistencies'] = {
            'columns_with_issues': type_issues,
            'severity': 'medium' if len(type_issues) > 0 else 'low'
        }
        
        print(f"  ✓ Type inconsistencies: {len(type_issues)} columns")
        return self.issues['type_inconsistencies']
    
    def detect_outliers(self) -> Dict[str, Any]:
        """
        Detect outliers using Z-score method for numeric columns.
        
        Returns:
            Dictionary with outlier information
        """
        numeric_cols = self.df.select_dtypes(include=[np.number]).columns
        outlier_info = {}
        
        for col in numeric_cols:
            # Remove missing values for calculation
            values = self.df[col].dropna()
            
            if len(values) < 3:  # Need at least 3 values for z-score
                continue
            
            if HAS_SCIPY:
                z_scores = np.abs(stats.zscore(values))
            else:
                # Fallback: use manual z-score calculation
                mean = values.mean()
                std = values.std()
                if std == 0:
                    continue
                z_scores = np.abs((values - mean) / std)
            outliers = values[z_scores > config.OUTLIER_Z_SCORE]
            
            if len(outliers) > 0:
                outlier_info[col] = {
                    'count': len(outliers),
                    'percentage': (len(outliers) / len(values)) * 100,
                    'outlier_values': outliers.tolist()[:10],  # First 10 outliers
                    'mean': float(values.mean()),
                    'std': float(values.std()),
                    'min': float(values.min()),
                    'max': float(values.max())
                }
        
        self.issues['outliers'] = {
            'columns_with_outliers': outlier_info,
            'total_outliers': sum(info['count'] for info in outlier_info.values()),
            'severity': 'medium' if len(outlier_info) > 0 else 'low'
        }
        
        print(f"  ✓ Outliers detected: {len(outlier_info)} columns")
        return self.issues['outliers']
    
    def detect_duplicates(self) -> Dict[str, Any]:
        """
        Detect duplicate rows in the dataset.
        
        Returns:
            Dictionary with duplicate information
        """
        duplicate_count = self.df.duplicated().sum()
        duplicate_percentage = (duplicate_count / len(self.df)) * 100
        
        self.issues['duplicates'] = {
            'count': int(duplicate_count),
            'percentage': float(duplicate_percentage),
            'severity': 'high' if duplicate_percentage > config.DUPLICATE_THRESHOLD * 100 else 'low',
            'sample_duplicates': self.df[self.df.duplicated(keep=False)].head(5).to_dict('records') 
                                 if duplicate_count > 0 else []
        }
        
        print(f"  ✓ Duplicates: {duplicate_count} rows ({duplicate_percentage:.2f}%)")
        return self.issues['duplicates']
    
    def calculate_quality_score(self) -> float:
        """
        Calculate an overall data quality score (0-100).
        
        Returns:
            Quality score between 0 and 100
        """
        score = 100.0
        penalties = []
        
        # Penalty for missing values
        if 'missing_values' in self.issues:
            missing_pct = sum(self.issues['missing_values']['missing_percentages'].values()) / len(self.df.columns)
            penalty = min(missing_pct * 2, 30)  # Max 30 point penalty
            score -= penalty
            penalties.append(f"Missing values: -{penalty:.1f}")
        
        # Penalty for duplicates
        if 'duplicates' in self.issues:
            dup_pct = self.issues['duplicates']['percentage']
            penalty = min(dup_pct * 2, 20)  # Max 20 point penalty
            score -= penalty
            penalties.append(f"Duplicates: -{penalty:.1f}")
        
        # Penalty for type inconsistencies
        if 'type_inconsistencies' in self.issues:
            type_issues_count = len(self.issues['type_inconsistencies']['columns_with_issues'])
            penalty = min(type_issues_count * 2, 15)  # Max 15 point penalty
            score -= penalty
            penalties.append(f"Type issues: -{penalty:.1f}")
        
        # Penalty for outliers (smaller penalty as outliers may be valid)
        if 'outliers' in self.issues:
            outlier_cols = len(self.issues['outliers']['columns_with_outliers'])
            penalty = min(outlier_cols, 10)  # Max 10 point penalty
            score -= penalty
            penalties.append(f"Outliers: -{penalty:.1f}")
        
        score = max(0, score)  # Ensure score doesn't go below 0
        
        self.metrics['quality_score'] = float(score)
        self.metrics['penalties'] = penalties
        
        print(f"  ✓ Overall quality score: {score:.1f}/100")
        return score
    
    def _generate_summary(self) -> Dict[str, Any]:
        """
        Generate a summary of all detected issues.
        
        Returns:
            Summary dictionary
        """
        total_issues = sum([
            len(self.issues.get('missing_values', {}).get('problematic_columns', {})),
            len(self.issues.get('type_inconsistencies', {}).get('columns_with_issues', {})),
            len(self.issues.get('outliers', {}).get('columns_with_outliers', {})),
            1 if self.issues.get('duplicates', {}).get('count', 0) > 0 else 0
        ])
        
        return {
            'total_issues': total_issues,
            'quality_score': self.metrics.get('quality_score', 0),
            'dataset_shape': self.df.shape,
            'columns_analyzed': len(self.df.columns)
        }

