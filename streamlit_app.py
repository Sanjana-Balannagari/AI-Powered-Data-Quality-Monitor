"""
Streamlit UI for AI-Powered Data Quality Monitor
Provides a user-friendly web interface for data quality analysis
"""

import streamlit as st
import pandas as pd
import sys
from pathlib import Path
import os

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / "src"))

from data_loader import DataLoader
from quality_detector import QualityDetector
from ge_validator import GEValidator
from gpt_analyzer import GPTAnalyzer
from report_generator import ReportGenerator
import config


# Page configuration
st.set_page_config(
    page_title="AI-Powered Data Quality Monitor",
    page_icon="📊",
    layout="wide"
)

# Custom CSS
st.markdown("""
    <style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
    }
    .metric-card {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
        margin: 0.5rem 0;
    }
    </style>
""", unsafe_allow_html=True)


def main():
    """
    Main Streamlit application
    """
    st.markdown('<div class="main-header">📊 AI-Powered Data Quality Monitor</div>', 
                unsafe_allow_html=True)
    
    st.markdown("""
    Welcome to the AI-Powered Data Quality Monitor! This tool provides comprehensive 
    data quality assessment using automated detection, Great Expectations validation, 
    and AI-powered insights.
    """)
    
    # Sidebar for configuration
    with st.sidebar:
        st.header("⚙️ Configuration")
        
        # File upload
        uploaded_file = st.file_uploader(
            "Upload CSV File",
            type=['csv'],
            help="Upload a CSV file to analyze"
        )
        
        # API Key input
        use_gpt = st.checkbox("Enable GPT-4 Analysis", value=True)
        if use_gpt:
            api_key = st.text_input(
                "OpenAI API Key",
                type="password",
                help="Enter your OpenAI API key (or set in .env file)",
                value=os.getenv("OPENAI_API_KEY", "")
            )
        else:
            api_key = None
        
        use_ge = st.checkbox("Enable Great Expectations", value=True)
        
        # Run analysis button
        run_analysis = st.button("🚀 Run Analysis", type="primary", use_container_width=True)
    
    # Main content area
    if uploaded_file is None:
        st.info("👆 Please upload a CSV file to begin analysis")
        st.markdown("""
        ### How to Use:
        1. Upload a CSV file using the sidebar
        2. Configure your analysis options
        3. Click "Run Analysis" to start
        4. Review the comprehensive results below
        
        ### Features:
        - **Automated Quality Detection**: Missing values, duplicates, outliers, type inconsistencies
        - **Great Expectations Validation**: Structured data quality tests
        - **AI-Powered Insights**: GPT-4 generated recommendations and business impact analysis
        - **Visual Reports**: Comprehensive markdown reports with visualizations
        """)
        return
    
    if run_analysis:
        # Create temporary file
        temp_file = f"temp_{uploaded_file.name}"
        with open(temp_file, "wb") as f:
            f.write(uploaded_file.getbuffer())
        
        try:
            # Progress tracking
            progress_bar = st.progress(0)
            status_text = st.empty()
            
            # Step 1: Load Data
            status_text.text("Loading dataset...")
            progress_bar.progress(10)
            
            loader = DataLoader(temp_file)
            df = loader.load()
            dataset_info = loader.get_basic_info()
            
            # Display dataset preview
            st.header("📋 Dataset Overview")
            col1, col2, col3, col4 = st.columns(4)
            with col1:
                st.metric("Rows", f"{dataset_info['shape'][0]:,}")
            with col2:
                st.metric("Columns", dataset_info['shape'][1])
            with col3:
                st.metric("Memory Usage", f"{dataset_info['memory_usage_mb']:.2f} MB")
            with col4:
                st.metric("Columns Analyzed", len(dataset_info['columns']))
            
            st.subheader("Data Preview")
            st.dataframe(df.head(10), use_container_width=True)
            
            # Step 2: Quality Detection
            status_text.text("Detecting quality issues...")
            progress_bar.progress(30)
            
            detector = QualityDetector(df)
            quality_results = detector.detect_all_issues()
            
            # Display quality score
            quality_score = quality_results['metrics']['quality_score']
            st.header("📊 Quality Assessment")
            
            score_color = "🟢" if quality_score >= 80 else "🟡" if quality_score >= 50 else "🔴"
            st.markdown(f"### {score_color} Overall Quality Score: {quality_score:.1f}/100")
            
            # Quality issues breakdown
            st.subheader("Issues Detected")
            issues = quality_results['issues']
            
            col1, col2, col3, col4 = st.columns(4)
            with col1:
                missing_count = issues.get('missing_values', {}).get('total_missing', 0)
                st.metric("Missing Values", f"{missing_count:,}")
            with col2:
                dup_count = issues.get('duplicates', {}).get('count', 0)
                st.metric("Duplicates", f"{dup_count:,}")
            with col3:
                outlier_cols = len(issues.get('outliers', {}).get('columns_with_outliers', {}))
                st.metric("Outlier Columns", outlier_cols)
            with col4:
                type_issues = len(issues.get('type_inconsistencies', {}).get('columns_with_issues', {}))
                st.metric("Type Issues", type_issues)
            
            # Detailed issues
            with st.expander("View Detailed Issues"):
                if 'missing_values' in issues:
                    missing = issues['missing_values']
                    if missing.get('problematic_columns'):
                        st.write("**Problematic Columns (Missing Values):**")
                        st.json(missing['problematic_columns'])
                
                if 'duplicates' in issues:
                    dup = issues['duplicates']
                    if dup.get('count', 0) > 0:
                        st.write(f"**Duplicate Rows:** {dup['count']} ({dup['percentage']:.2f}%)")
            
            # Step 3: Great Expectations
            ge_results = None
            if use_ge:
                status_text.text("Running Great Expectations validation...")
                progress_bar.progress(50)
                
                try:
                    validator = GEValidator(df)
                    validator.generate_expectation_suite()
                    ge_results = validator.validate()
                    
                    st.subheader("✅ Great Expectations Validation")
                    if ge_results:
                        success_rate = (ge_results['passed'] / ge_results['total_expectations'] * 100) if ge_results['total_expectations'] > 0 else 0
                        col1, col2, col3 = st.columns(3)
                        with col1:
                            st.metric("Total Expectations", ge_results['total_expectations'])
                        with col2:
                            st.metric("Passed", ge_results['passed'], delta=f"{success_rate:.1f}%")
                        with col3:
                            st.metric("Failed", ge_results['failed'])
                except Exception as e:
                    st.warning(f"Great Expectations validation failed: {str(e)}")
            
            # Step 4: GPT-4 Analysis
            gpt_analysis = None
            if use_gpt and api_key:
                status_text.text("Generating AI-powered analysis...")
                progress_bar.progress(70)
                
                try:
                    analyzer = GPTAnalyzer(api_key=api_key)
                    gpt_analysis = analyzer.analyze_quality_issues(quality_results, dataset_info)
                    
                    st.subheader("🤖 AI-Powered Insights")
                    
                    if gpt_analysis:
                        st.write("**Summary:**")
                        st.info(gpt_analysis.get('summary', 'No summary available'))
                        
                        if gpt_analysis.get('key_issues'):
                            st.write("**Key Issues:**")
                            for issue in gpt_analysis['key_issues']:
                                severity_color = {
                                    'high': '🔴',
                                    'medium': '🟡',
                                    'low': '🟢'
                                }.get(issue.get('severity', 'medium'), '🟡')
                                
                                st.markdown(f"""
                                {severity_color} **{issue.get('issue', 'Unknown')}**
                                - {issue.get('description', 'No description')}
                                """)
                        
                        if gpt_analysis.get('recommendations'):
                            st.write("**Recommendations:**")
                            for i, rec in enumerate(gpt_analysis['recommendations'], 1):
                                st.markdown(f"{i}. {rec}")
                        
                        if gpt_analysis.get('business_impact'):
                            st.write("**Business Impact:**")
                            st.warning(gpt_analysis['business_impact'])
                        
                        st.metric("Confidence Score", f"{gpt_analysis.get('confidence_score', 0):.2f}")
                except Exception as e:
                    st.error(f"GPT-4 analysis failed: {str(e)}")
                    st.info("Make sure your OpenAI API key is valid and you have API credits.")
            
            # Step 5: Generate Report
            status_text.text("Generating report...")
            progress_bar.progress(90)
            
            report_gen = ReportGenerator()
            report_path = report_gen.generate_report(
                dataset_info=dataset_info,
                quality_results=quality_results,
                ge_results=ge_results,
                gpt_analysis=gpt_analysis
            )
            
            progress_bar.progress(100)
            status_text.text("Analysis complete!")
            
            st.success("✅ Analysis completed successfully!")
            st.download_button(
                label="📥 Download Report",
                data=open(report_path, 'rb').read(),
                file_name="data_quality_report.md",
                mime="text/markdown"
            )
            
        except Exception as e:
            st.error(f"Error during analysis: {str(e)}")
            st.exception(e)
        finally:
            # Cleanup
            if os.path.exists(temp_file):
                os.remove(temp_file)


if __name__ == "__main__":
    main()

