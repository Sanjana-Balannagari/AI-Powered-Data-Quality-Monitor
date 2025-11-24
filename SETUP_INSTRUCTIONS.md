# Setup Instructions

## Prerequisites

- Python 3.10 or higher
- pip (Python package manager)
- (Optional) OpenAI API key for GPT-4 analysis

## Installation Steps

### 1. Verify Python Version

```bash
python --version
```

Should show Python 3.10 or higher.

### 2. Create Virtual Environment (Recommended)

**Windows:**
```bash
python -m venv venv
venv\Scripts\activate
```

**macOS/Linux:**
```bash
python -m venv venv
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

This installs:
- pandas (data manipulation)
- great-expectations (validation)
- openai (GPT-4 API)
- streamlit (web UI)
- matplotlib, seaborn (visualizations)
- scipy (statistical functions)
- python-dotenv (environment variables)

### 4. Configure Environment Variables (Optional)

Create a `.env` file in the project root:

```bash
OPENAI_API_KEY=your_openai_api_key_here
OPENAI_MODEL=gpt-4
```

**Note**: You can skip this step and use `--no-gpt` flag to run without GPT-4.

### 5. Verify Installation

```bash
python test_example.py
```

Should show: "✅ All basic tests passed!"

## Running the Application

### Command Line Interface

**Basic usage (no GPT-4, no Great Expectations):**
```bash
python main.py examples/sample_data.csv --no-gpt --no-ge
```

**Full analysis (requires OpenAI API key):**
```bash
python main.py examples/sample_data.csv
```

**With custom output directory:**
```bash
python main.py examples/sample_data.csv --output-dir my_reports
```

### Streamlit Web Interface

```bash
streamlit run streamlit_app.py
```

Then open http://localhost:8501 in your browser.

## Troubleshooting

### Import Errors

**Problem**: `ModuleNotFoundError: No module named 'pandas'`

**Solution**: 
```bash
pip install -r requirements.txt
```

Make sure your virtual environment is activated.

### Great Expectations Errors

**Problem**: `ImportError: cannot import name 'ExpectationSuite'`

**Solution**: 
```bash
pip install great-expectations
```

Or use `--no-ge` flag to skip Great Expectations.

### OpenAI API Errors

**Problem**: `ValueError: OpenAI API key is required`

**Solutions**:
1. Create `.env` file with your API key
2. Use `--no-gpt` flag to skip GPT-4 analysis
3. Pass API key via `--api-key` argument

### File Not Found Errors

**Problem**: `FileNotFoundError: File not found`

**Solution**: 
- Use absolute paths
- Check file exists
- Verify you're in the project root directory

### Encoding Errors

**Problem**: `UnicodeDecodeError`

**Solution**: The data loader automatically tries multiple encodings. If all fail, check your CSV file encoding.

## System Requirements

### Minimum Requirements
- Python 3.10+
- 2GB RAM
- 500MB disk space

### Recommended Requirements
- Python 3.11+
- 4GB RAM
- 1GB disk space
- Internet connection (for GPT-4 API)

## Next Steps

1. Read [QUICKSTART.md](QUICKSTART.md) for a 5-minute guide
2. Review [README.md](README.md) for full documentation
3. Check [ARCHITECTURE.md](ARCHITECTURE.md) for system design
4. Analyze your own datasets!

## Getting Help

1. Check the error message - it usually indicates the issue
2. Review the documentation files
3. Run `python test_example.py` to verify installation
4. Check that all dependencies are installed: `pip list`

