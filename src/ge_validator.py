"""
Great Expectations Integration Module
Generates and runs data quality validation suites using Great Expectations
"""

import pandas as pd
try:
    from great_expectations.core import ExpectationSuite
    from great_expectations.dataset import PandasDataset
    HAS_GE = True
except ImportError:
    HAS_GE = False
    ExpectationSuite = None
    PandasDataset = None
from typing import Dict, Any, Optional
import json
import os


class GEValidator:
    """
    A wrapper class for Great Expectations validation.
    
    This class generates expectation suites and validates data against them,
    providing structured data quality tests.
    """
    
    def __init__(self, df: pd.DataFrame):
        """
        Initialize the GEValidator with a DataFrame.
        
        Args:
            df: Pandas DataFrame to validate
        """
        if not HAS_GE:
            raise ImportError("Great Expectations is not installed. Install it with: pip install great-expectations")
        self.df = df.copy()
        self.dataset = PandasDataset(df)
        self.expectations: list = []
        self.validation_results: Optional[Dict[str, Any]] = None
        
    def generate_expectation_suite(self, suite_name: str = "data_quality_suite") -> ExpectationSuite:
        """
        Automatically generate a comprehensive expectation suite.
        
        Args:
            suite_name: Name for the expectation suite
            
        Returns:
            ExpectationSuite object
        """
        print("📋 Generating Great Expectations validation suite...")
        
        # Basic expectations for all columns
        self.expectations.append({
            'expectation': 'expect_table_row_count_to_be_between',
            'kwargs': {'min_value': 1, 'max_value': None},
            'description': 'Table should have at least one row'
        })
        
        # Column-level expectations
        for col in self.df.columns:
            col_type = str(self.df[col].dtype)
            
            # Expect column to exist
            self.expectations.append({
                'expectation': 'expect_column_to_exist',
                'kwargs': {'column': col},
                'description': f'Column {col} should exist'
            })
            
            # Missing values expectation
            missing_pct = (self.df[col].isnull().sum() / len(self.df)) * 100
            if missing_pct < 50:  # Only expect non-null if less than 50% missing
                self.expectations.append({
                    'expectation': 'expect_column_values_to_not_be_null',
                    'kwargs': {'column': col, 'mostly': 0.9},
                    'description': f'Column {col} should have at least 90% non-null values'
                })
            
            # Type-specific expectations
            if 'int' in col_type or 'float' in col_type:
                # Numeric column expectations
                self.expectations.append({
                    'expectation': 'expect_column_values_to_be_of_type',
                    'kwargs': {'column': col, 'type_': 'float64'},
                    'description': f'Column {col} should be numeric'
                })
                
                # Range expectations (using actual data ranges)
                if len(self.df[col].dropna()) > 0:
                    min_val = float(self.df[col].min())
                    max_val = float(self.df[col].max())
                    self.expectations.append({
                        'expectation': 'expect_column_values_to_be_between',
                        'kwargs': {
                            'column': col,
                            'min_value': min_val * 0.9,  # Allow 10% buffer
                            'max_value': max_val * 1.1
                        },
                        'description': f'Column {col} values should be within expected range'
                    })
            
            elif col_type == 'object':
                # String/object column expectations
                unique_count = self.df[col].nunique()
                if unique_count < len(self.df) * 0.5:  # If less than 50% unique, might be categorical
                    self.expectations.append({
                        'expectation': 'expect_column_values_to_be_in_set',
                        'kwargs': {
                            'column': col,
                            'value_set': self.df[col].dropna().unique().tolist()[:100]  # Limit to 100 values
                        },
                        'description': f'Column {col} values should be in expected set'
                    })
        
        print(f"  ✓ Generated {len(self.expectations)} expectations")
        return self._build_suite()
    
    def _build_suite(self) -> ExpectationSuite:
        """
        Build the expectation suite from the expectations list.
        
        Returns:
            ExpectationSuite object
        """
        suite = ExpectationSuite(expectation_suite_name="data_quality_suite")
        
        for exp in self.expectations:
            try:
                expectation_type = exp['expectation']
                kwargs = exp['kwargs']
                
                # Map expectation types to actual GE methods
                if expectation_type == 'expect_table_row_count_to_be_between':
                    self.dataset.expect_table_row_count_to_be_between(**kwargs)
                elif expectation_type == 'expect_column_to_exist':
                    self.dataset.expect_column_to_exist(**kwargs)
                elif expectation_type == 'expect_column_values_to_not_be_null':
                    self.dataset.expect_column_values_to_not_be_null(**kwargs)
                elif expectation_type == 'expect_column_values_to_be_of_type':
                    self.dataset.expect_column_values_to_be_of_type(**kwargs)
                elif expectation_type == 'expect_column_values_to_be_between':
                    self.dataset.expect_column_values_to_be_between(**kwargs)
                elif expectation_type == 'expect_column_values_to_be_in_set':
                    self.dataset.expect_column_values_to_be_in_set(**kwargs)
            except Exception as e:
                print(f"  ⚠ Warning: Could not add expectation {exp['expectation']}: {str(e)}")
                continue
        
        return suite
    
    def validate(self) -> Dict[str, Any]:
        """
        Validate the dataset against the generated expectations.
        
        Returns:
            Dictionary containing validation results
        """
        if not self.expectations:
            self.generate_expectation_suite()
        
        print("🔬 Running Great Expectations validation...")
        
        results = {
            'total_expectations': len(self.expectations),
            'passed': 0,
            'failed': 0,
            'expectation_results': []
        }
        
        for exp in self.expectations:
            try:
                expectation_type = exp['expectation']
                kwargs = exp['kwargs']
                
                # Execute expectation
                if expectation_type == 'expect_table_row_count_to_be_between':
                    result = self.dataset.expect_table_row_count_to_be_between(**kwargs)
                elif expectation_type == 'expect_column_to_exist':
                    result = self.dataset.expect_column_to_exist(**kwargs)
                elif expectation_type == 'expect_column_values_to_not_be_null':
                    result = self.dataset.expect_column_values_to_not_be_null(**kwargs)
                elif expectation_type == 'expect_column_values_to_be_of_type':
                    result = self.dataset.expect_column_values_to_be_of_type(**kwargs)
                elif expectation_type == 'expect_column_values_to_be_between':
                    result = self.dataset.expect_column_values_to_be_between(**kwargs)
                elif expectation_type == 'expect_column_values_to_be_in_set':
                    result = self.dataset.expect_column_values_to_be_in_set(**kwargs)
                else:
                    continue
                
                # Store result
                passed = result.success
                results['passed' if passed else 'failed'] += 1
                
                results['expectation_results'].append({
                    'expectation': expectation_type,
                    'kwargs': kwargs,
                    'passed': passed,
                    'description': exp.get('description', '')
                })
                
            except Exception as e:
                results['failed'] += 1
                results['expectation_results'].append({
                    'expectation': exp['expectation'],
                    'kwargs': exp['kwargs'],
                    'passed': False,
                    'error': str(e),
                    'description': exp.get('description', '')
                })
        
        self.validation_results = results
        success_rate = (results['passed'] / results['total_expectations'] * 100) if results['total_expectations'] > 0 else 0
        
        print(f"  ✓ Validation complete: {results['passed']}/{results['total_expectations']} passed ({success_rate:.1f}%)")
        
        return results
    
    def get_validation_results(self) -> Optional[Dict[str, Any]]:
        """
        Get the validation results.
        
        Returns:
            Validation results dictionary or None if not validated yet
        """
        return self.validation_results

