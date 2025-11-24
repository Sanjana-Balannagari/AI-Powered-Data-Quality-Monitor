"""
Report Generator Module
Creates comprehensive markdown reports with visualizations
"""

import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from typing import Dict, Any, Optional
import os
from datetime import datetime
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))
import config


class ReportGenerator:
    """
    A class to generate comprehensive data quality reports in markdown format
    with visualizations and insights.
    """
    
    def __init__(self, output_dir: str = None):
        """
        Initialize the ReportGenerator.
        
        Args:
            output_dir: Directory to save reports (default: from config)
        """
        self.output_dir = output_dir or config.REPORT_OUTPUT_DIR
        os.makedirs(self.output_dir, exist_ok=True)
        
        # Set visualization style
        sns.set_style("whitegrid")
        plt.rcParams['figure.figsize'] = config.FIGURE_SIZE
        plt.rcParams['figure.dpi'] = config.DPI
    
    def generate_report(self, 
                       dataset_info: Dict[str, Any],
                       quality_results: Dict[str, Any],
                       ge_results: Optional[Dict[str, Any]],
                       gpt_analysis: Optional[Dict[str, Any]],
                       output_filename: str = None) -> str:
        """
        Generate a comprehensive markdown report.
        
        Args:
            dataset_info: Basic dataset information
            quality_results: Results from QualityDetector
            ge_results: Results from Great Expectations validation
            gpt_analysis: Results from GPT-4 analysis
            output_filename: Output filename (default: from config)
            
        Returns:
            Path to the generated report file
        """
        print("📄 Generating comprehensive data quality report...")
        
        output_filename = output_filename or config.REPORT_FILENAME
        output_path = os.path.join(self.output_dir, output_filename)
        
        # Generate visualizations
        viz_paths = self._generate_visualizations(quality_results, dataset_info)
        
        # Build markdown content
        markdown_content = self._build_markdown(
            dataset_info, quality_results, ge_results, gpt_analysis, viz_paths
        )
        
        # Write to file
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(markdown_content)
        
        print(f"  ✓ Report saved to: {output_path}")
        return output_path
    
    def _build_markdown(self,
                       dataset_info: Dict[str, Any],
                       quality_results: Dict[str, Any],
                       ge_results: Optional[Dict[str, Any]],
                       gpt_analysis: Optional[Dict[str, Any]],
                       viz_paths: Dict[str, str]) -> str:
        """
        Build the markdown content for the report.
        
        Returns:
            Complete markdown string
        """
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        quality_score = quality_results.get('metrics', {}).get('quality_score', 0)
        
        md = f"""# Data Quality Assessment Report

**Generated:** {timestamp}  
**Overall Quality Score:** {quality_score:.1f}/100

---

## Executive Summary

This report provides a comprehensive analysis of data quality for the provided dataset. The assessment combines automated detection algorithms, structured validation tests, and AI-powered insights to identify issues and recommend improvements.

"""
        
        # GPT Analysis Section
        if gpt_analysis:
            md += f"""### AI-Powered Analysis Summary

{gpt_analysis.get('summary', 'Analysis not available')}

**Confidence Score:** {gpt_analysis.get('confidence_score', 0):.2f}

"""
        
        # Dataset Overview
        md += f"""## Dataset Overview

- **Shape:** {dataset_info.get('shape', 'Unknown')}
- **Columns:** {len(dataset_info.get('columns', []))}
- **Memory Usage:** {dataset_info.get('memory_usage_mb', 0):.2f} MB
- **Columns Analyzed:** {quality_results.get('summary', {}).get('columns_analyzed', 'N/A')}

### Column List

"""
        for col in dataset_info.get('columns', []):
            dtype = dataset_info.get('dtypes', {}).get(col, 'unknown')
            md += f"- `{col}` ({dtype})\n"
        
        md += "\n---\n\n"
        
        # Quality Issues Section
        md += "## Data Quality Issues Detected\n\n"
        
        issues = quality_results.get('issues', {})
        
        # Missing Values
        if 'missing_values' in issues:
            missing = issues['missing_values']
            md += f"""### 1. Missing Values

- **Total Missing:** {missing.get('total_missing', 0)}
- **Columns Affected:** {len(missing.get('columns_with_missing', {}))}
- **Severity:** {missing.get('severity', 'unknown').upper()}

**Problematic Columns (>10% missing):**
"""
            for col, pct in missing.get('problematic_columns', {}).items():
                md += f"- `{col}`: {pct:.2f}% missing\n"
            md += "\n"
        
        # Duplicates
        if 'duplicates' in issues:
            dup = issues['duplicates']
            md += f"""### 2. Duplicate Rows

- **Count:** {dup.get('count', 0)}
- **Percentage:** {dup.get('percentage', 0):.2f}%
- **Severity:** {dup.get('severity', 'unknown').upper()}

"""
        
        # Type Inconsistencies
        if 'type_inconsistencies' in issues:
            type_issues = issues['type_inconsistencies']
            md += f"""### 3. Type Inconsistencies

- **Columns with Issues:** {len(type_issues.get('columns_with_issues', {}))}
- **Severity:** {type_issues.get('severity', 'unknown').upper()}

"""
            for col, col_issues in type_issues.get('columns_with_issues', {}).items():
                md += f"- `{col}`:\n"
                for issue in col_issues:
                    md += f"  - {issue.get('description', 'Unknown issue')}\n"
            md += "\n"
        
        # Outliers
        if 'outliers' in issues:
            outliers = issues['outliers']
            md += f"""### 4. Outliers

- **Columns with Outliers:** {len(outliers.get('columns_with_outliers', {}))}
- **Total Outliers:** {outliers.get('total_outliers', 0)}
- **Severity:** {outliers.get('severity', 'unknown').upper()}

**Details:**
"""
            for col, info in outliers.get('columns_with_outliers', {}).items():
                md += f"- `{col}`: {info['count']} outliers ({info['percentage']:.2f}%)\n"
            md += "\n"
        
        # Great Expectations Results
        if ge_results:
            md += f"""## Great Expectations Validation

- **Total Expectations:** {ge_results.get('total_expectations', 0)}
- **Passed:** {ge_results.get('passed', 0)}
- **Failed:** {ge_results.get('failed', 0)}
- **Success Rate:** {(ge_results.get('passed', 0) / ge_results.get('total_expectations', 1) * 100):.1f}%

### Failed Expectations

"""
            for result in ge_results.get('expectation_results', []):
                if not result.get('passed', True):
                    md += f"- ❌ {result.get('description', 'Unknown expectation')}\n"
                    if 'error' in result:
                        md += f"  - Error: {result['error']}\n"
            md += "\n"
        
        # GPT Analysis Details
        if gpt_analysis:
            md += "## AI-Powered Insights & Recommendations\n\n"
            
            # Key Issues
            if gpt_analysis.get('key_issues'):
                md += "### Key Issues Identified\n\n"
                for issue in gpt_analysis['key_issues']:
                    severity_emoji = "🔴" if issue.get('severity') == 'high' else "🟡" if issue.get('severity') == 'medium' else "🟢"
                    md += f"{severity_emoji} **{issue.get('issue', 'Unknown')}** ({issue.get('severity', 'unknown')})\n"
                    md += f"  - {issue.get('description', 'No description')}\n"
                    if issue.get('affected_columns'):
                        md += f"  - Affected columns: {', '.join(issue['affected_columns'])}\n"
                    md += "\n"
            
            # Recommendations
            if gpt_analysis.get('recommendations'):
                md += "### Recommended Actions\n\n"
                for i, rec in enumerate(gpt_analysis['recommendations'], 1):
                    md += f"{i}. {rec}\n"
                md += "\n"
            
            # Business Impact
            if gpt_analysis.get('business_impact'):
                md += f"""### Business Impact

{gpt_analysis['business_impact']}

"""
        
        # Quality Score Breakdown
        md += "## Quality Score Breakdown\n\n"
        metrics = quality_results.get('metrics', {})
        md += f"**Overall Score:** {metrics.get('quality_score', 0):.1f}/100\n\n"
        
        if metrics.get('penalties'):
            md += "**Penalties Applied:**\n"
            for penalty in metrics['penalties']:
                md += f"- {penalty}\n"
            md += "\n"
        
        # Visualizations
        if viz_paths:
            md += "## Visualizations\n\n"
            for viz_name, viz_path in viz_paths.items():
                md += f"### {viz_name.replace('_', ' ').title()}\n\n"
                md += f"![{viz_name}]({viz_path})\n\n"
        
        # Footer
        md += f"""---

## Report Metadata

- **Generated by:** AI-Powered Data Quality Monitor v1.0
- **Analysis Date:** {timestamp}
- **Tools Used:** Pandas, Great Expectations, GPT-4 API

---

*This report was automatically generated. For questions or issues, please review the source data and validation results.*
"""
        
        return md
    
    def _generate_visualizations(self, quality_results: Dict[str, Any], 
                                 dataset_info: Dict[str, Any]) -> Dict[str, str]:
        """
        Generate visualization plots and save them.
        
        Returns:
            Dictionary mapping visualization names to file paths
        """
        viz_paths = {}
        
        try:
            # Missing values visualization
            if 'missing_values' in quality_results.get('issues', {}):
                missing = quality_results['issues']['missing_values']
                missing_pct = missing.get('missing_percentages', {})
                
                if missing_pct:
                    plt.figure(figsize=(10, 6))
                    cols = list(missing_pct.keys())
                    values = list(missing_pct.values())
                    
                    # Only show columns with missing values
                    filtered = [(c, v) for c, v in zip(cols, values) if v > 0]
                    if filtered:
                        cols, values = zip(*filtered)
                        plt.barh(cols, values)
                        plt.xlabel('Missing Percentage (%)')
                        plt.title('Missing Values by Column')
                        plt.tight_layout()
                        
                        viz_path = os.path.join(self.output_dir, 'missing_values.png')
                        plt.savefig(viz_path, dpi=config.DPI, bbox_inches='tight')
                        plt.close()
                        viz_paths['missing_values'] = 'missing_values.png'
            
            # Quality score visualization
            quality_score = quality_results.get('metrics', {}).get('quality_score', 0)
            plt.figure(figsize=(8, 6))
            colors = ['#ff4444' if quality_score < 50 else '#ffaa00' if quality_score < 80 else '#44ff44']
            plt.barh(['Overall Quality'], [quality_score], color=colors)
            plt.xlim(0, 100)
            plt.xlabel('Score')
            plt.title('Overall Data Quality Score')
            plt.axvline(x=80, color='green', linestyle='--', alpha=0.5, label='Good (80+)')
            plt.axvline(x=50, color='orange', linestyle='--', alpha=0.5, label='Fair (50+)')
            plt.legend()
            plt.tight_layout()
            
            viz_path = os.path.join(self.output_dir, 'quality_score.png')
            plt.savefig(viz_path, dpi=config.DPI, bbox_inches='tight')
            plt.close()
            viz_paths['quality_score'] = 'quality_score.png'
            
        except Exception as e:
            print(f"  ⚠ Warning: Could not generate some visualizations: {str(e)}")
        
        return viz_paths

