"""
GPT-4 API Integration Module
Uses OpenAI GPT-4 to generate natural language explanations and insights
"""

import json
from typing import Dict, Any, Optional
try:
    from openai import OpenAI
    HAS_OPENAI = True
except ImportError:
    HAS_OPENAI = False
    OpenAI = None
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))
import config


class GPTAnalyzer:
    """
    A class to interact with GPT-4 API for generating natural language
    data quality analysis and recommendations.
    """
    
    def __init__(self, api_key: Optional[str] = None):
        """
        Initialize the GPTAnalyzer with an API key.
        
        Args:
            api_key: OpenAI API key (if None, uses config)
        """
        if not HAS_OPENAI:
            raise ImportError("OpenAI library is not installed. Install it with: pip install openai")
        self.api_key = api_key or config.OPENAI_API_KEY
        if not self.api_key:
            raise ValueError("OpenAI API key is required. Set OPENAI_API_KEY in .env file or pass as argument.")
        
        self.client = OpenAI(api_key=self.api_key)
        self.model = config.OPENAI_MODEL
        
    def analyze_quality_issues(self, quality_results: Dict[str, Any], 
                              dataset_info: Dict[str, Any]) -> Dict[str, Any]:
        """
        Use GPT-4 to analyze data quality issues and generate insights.
        
        Args:
            quality_results: Results from QualityDetector
            dataset_info: Basic dataset information
            
        Returns:
            Dictionary containing GPT-4 analysis
        """
        print("🤖 Generating AI-powered analysis with GPT-4...")
        
        # Prepare prompt
        prompt = self._build_analysis_prompt(quality_results, dataset_info)
        
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": "You are an expert data quality analyst. Provide clear, actionable insights about data quality issues."
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                temperature=0.7,
                max_tokens=2000
            )
            
            analysis_text = response.choices[0].message.content
            
            # Parse the response (expecting JSON)
            try:
                analysis = json.loads(analysis_text)
            except json.JSONDecodeError:
                # If not JSON, create structured response
                analysis = {
                    'summary': analysis_text,
                    'key_issues': self._extract_issues_from_text(analysis_text),
                    'recommendations': [],
                    'business_impact': 'Analysis provided in summary',
                    'confidence_score': 0.85
                }
            
            print("  ✓ GPT-4 analysis complete")
            return analysis
            
        except Exception as e:
            print(f"  ⚠ Warning: GPT-4 analysis failed: {str(e)}")
            return self._generate_fallback_analysis(quality_results)
    
    def _build_analysis_prompt(self, quality_results: Dict[str, Any], 
                               dataset_info: Dict[str, Any]) -> str:
        """
        Build the prompt for GPT-4 analysis.
        
        Args:
            quality_results: Quality detection results
            dataset_info: Dataset information
            
        Returns:
            Formatted prompt string
        """
        prompt = f"""
Analyze the following data quality assessment results and provide a comprehensive analysis.

Dataset Information:
- Shape: {dataset_info.get('shape', 'Unknown')}
- Columns: {len(dataset_info.get('columns', []))}
- Memory Usage: {dataset_info.get('memory_usage_mb', 0):.2f} MB

Quality Issues Detected:
{json.dumps(quality_results.get('issues', {}), indent=2)}

Quality Metrics:
{json.dumps(quality_results.get('metrics', {}), indent=2)}

Please provide a JSON response with the following structure:
{{
    "summary": "A 2-3 sentence executive summary of the data quality status",
    "key_issues": [
        {{
            "issue": "Issue name",
            "severity": "high/medium/low",
            "description": "Detailed description",
            "affected_columns": ["column1", "column2"]
        }}
    ],
    "recommendations": [
        "Specific actionable recommendation 1",
        "Specific actionable recommendation 2"
    ],
    "business_impact": "Explanation of how these issues could impact business decisions or analytics",
    "confidence_score": 0.85
}}

Focus on:
1. Most critical issues first
2. Actionable recommendations
3. Business context and impact
4. Data-driven confidence assessment
"""
        return prompt
    
    def _extract_issues_from_text(self, text: str) -> list:
        """
        Fallback method to extract issues from plain text response.
        
        Args:
            text: Plain text response from GPT-4
            
        Returns:
            List of extracted issues
        """
        # Simple extraction - in production, use more sophisticated NLP
        issues = []
        lines = text.split('\n')
        for line in lines:
            if any(keyword in line.lower() for keyword in ['missing', 'duplicate', 'outlier', 'type']):
                issues.append({
                    'issue': line.strip(),
                    'severity': 'medium',
                    'description': line.strip()
                })
        return issues[:5]  # Limit to 5 issues
    
    def _generate_fallback_analysis(self, quality_results: Dict[str, Any]) -> Dict[str, Any]:
        """
        Generate a fallback analysis if GPT-4 is unavailable.
        
        Args:
            quality_results: Quality detection results
            
        Returns:
            Fallback analysis dictionary
        """
        issues_list = []
        
        # Extract issues from quality results
        if 'missing_values' in quality_results.get('issues', {}):
            missing = quality_results['issues']['missing_values']
            if missing.get('problematic_columns'):
                issues_list.append({
                    'issue': 'Missing Values',
                    'severity': missing.get('severity', 'medium'),
                    'description': f"Found missing values in {len(missing['problematic_columns'])} columns",
                    'affected_columns': list(missing['problematic_columns'].keys())
                })
        
        if 'duplicates' in quality_results.get('issues', {}):
            dup = quality_results['issues']['duplicates']
            if dup.get('count', 0) > 0:
                issues_list.append({
                    'issue': 'Duplicate Rows',
                    'severity': dup.get('severity', 'medium'),
                    'description': f"Found {dup['count']} duplicate rows ({dup['percentage']:.2f}%)",
                    'affected_columns': []
                })
        
        return {
            'summary': f"Data quality analysis completed. Overall score: {quality_results.get('metrics', {}).get('quality_score', 0):.1f}/100",
            'key_issues': issues_list,
            'recommendations': [
                'Review and handle missing values appropriately',
                'Remove or investigate duplicate rows',
                'Validate data types match expected schema'
            ],
            'business_impact': 'Data quality issues may lead to inaccurate analytics and business decisions',
            'confidence_score': 0.75
        }

