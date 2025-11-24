# Quick Start Guide

Get up and running with the AI-Powered Data Quality Monitor in 5 minutes!

## Step 1: Install Dependencies

```bash
pip install -r requirements.txt
```

## Step 2: Test Installation

```bash
python test_example.py
```

This will verify that all core modules are working correctly.

## Step 3: Run Your First Analysis

### Option A: Basic Analysis (No GPT-4, No Great Expectations)

```bash
python main.py examples/sample_data.csv --no-gpt --no-ge
```

This will:
- Load the sample dataset
- Detect quality issues
- Generate a report

### Option B: Full Analysis (Requires API Key)

1. Create a `.env` file:
```bash
OPENAI_API_KEY=your_key_here
```

2. Run full analysis:
```bash
python main.py examples/sample_data.csv
```

## Step 4: View Results

Check the `reports/` directory for:
- `data_quality_report.md` - Comprehensive markdown report
- `missing_values.png` - Visualization of missing data
- `quality_score.png` - Quality score visualization

## Step 5: Try the Web UI

```bash
streamlit run streamlit_app.py
```

Then open http://localhost:8501 in your browser.

## Troubleshooting

### "Module not found" errors
- Make sure you're in the project root directory
- Verify virtual environment is activated
- Run `pip install -r requirements.txt` again

### GPT-4 API errors
- Verify your API key is correct in `.env`
- Check you have API credits
- Use `--no-gpt` flag to skip GPT-4 analysis

### Great Expectations errors
- Install with: `pip install great-expectations`
- Or use `--no-ge` flag to skip GE validation

## Next Steps

- Read the full [README.md](README.md) for detailed documentation
- Check [ARCHITECTURE.md](ARCHITECTURE.md) for system design
- Analyze your own datasets!

