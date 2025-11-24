"""
Data Loader Module
Handles CSV file loading and basic data inspection using Pandas
"""

import pandas as pd
import os
from typing import Optional, Dict, Any
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))


class DataLoader:
    """
    A class to load and inspect CSV datasets using Pandas.
    
    This module provides functionality to:
    - Load CSV files with various encoding options
    - Perform basic data inspection
    - Handle common data loading errors gracefully
    """
    
    def __init__(self, file_path: str):
        """
        Initialize the DataLoader with a file path.
        
        Args:
            file_path: Path to the CSV file to load
        """
        self.file_path = file_path
        self.df: Optional[pd.DataFrame] = None
        self.load_errors: list = []
        
    def load(self, encoding: str = 'utf-8', **kwargs) -> pd.DataFrame:
        """
        Load a CSV file into a Pandas DataFrame.
        
        Args:
            encoding: File encoding (default: 'utf-8')
            **kwargs: Additional arguments to pass to pd.read_csv()
            
        Returns:
            Loaded DataFrame
            
        Raises:
            FileNotFoundError: If the file doesn't exist
            ValueError: If the file cannot be parsed
        """
        if not os.path.exists(self.file_path):
            raise FileNotFoundError(f"File not found: {self.file_path}")
        
        # Try different encodings if default fails
        encodings = [encoding, 'latin-1', 'iso-8859-1', 'cp1252']
        
        for enc in encodings:
            try:
                self.df = pd.read_csv(self.file_path, encoding=enc, **kwargs)
                print(f"✓ Successfully loaded {self.file_path} with {enc} encoding")
                return self.df
            except UnicodeDecodeError:
                continue
            except Exception as e:
                self.load_errors.append(f"Error with {enc} encoding: {str(e)}")
                continue
        
        raise ValueError(f"Could not load file with any encoding. Errors: {self.load_errors}")
    
    def get_basic_info(self) -> Dict[str, Any]:
        """
        Get basic information about the loaded dataset.
        
        Returns:
            Dictionary containing dataset metadata
        """
        if self.df is None:
            raise ValueError("No data loaded. Call load() first.")
        
        return {
            'shape': self.df.shape,
            'columns': list(self.df.columns),
            'dtypes': self.df.dtypes.to_dict(),
            'memory_usage_mb': self.df.memory_usage(deep=True).sum() / 1024**2,
            'sample_rows': self.df.head(5).to_dict('records')
        }
    
    def get_dataframe(self) -> pd.DataFrame:
        """
        Get the loaded DataFrame.
        
        Returns:
            The loaded DataFrame
        """
        if self.df is None:
            raise ValueError("No data loaded. Call load() first.")
        return self.df

