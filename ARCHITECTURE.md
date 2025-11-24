# Architecture Documentation

## System Architecture

### High-Level Overview

The AI-Powered Data Quality Monitor follows a modular, pipeline-based architecture where data flows through distinct processing stages, each responsible for a specific aspect of quality assessment.

```
Input CSV → Load → Detect → Validate → Analyze → Report
```

### Component Details

#### 1. Data Loader (`src/data_loader.py`)

**Purpose**: Handles CSV file loading with robust error handling

**Key Features**:
- Multiple encoding support (UTF-8, Latin-1, ISO-8859-1, CP1252)
- Automatic encoding detection
- Basic dataset inspection
- Memory usage calculation

**Design Pattern**: Factory pattern for file loading

**Dependencies**: pandas

#### 2. Quality Detector (`src/quality_detector.py`)

**Purpose**: Implements statistical and rule-based quality detection

**Algorithms**:
- **Missing Values**: Percentage-based threshold detection
- **Duplicates**: Hash-based duplicate row detection
- **Outliers**: Z-score statistical method (default: 3.0σ)
- **Type Inconsistencies**: Pattern matching for numeric/date strings in object columns

**Design Pattern**: Strategy pattern for different detection algorithms

**Dependencies**: pandas, numpy, scipy

#### 3. GE Validator (`src/ge_validator.py`)

**Purpose**: Structured validation using Great Expectations framework

**Features**:
- Automatic expectation suite generation
- Column-level and table-level expectations
- Type-aware expectation creation
- Validation result aggregation

**Design Pattern**: Adapter pattern for Great Expectations integration

**Dependencies**: great-expectations, pandas

#### 4. GPT Analyzer (`src/gpt_analyzer.py`)

**Purpose**: AI-powered natural language analysis

**Features**:
- Structured prompt engineering
- JSON response parsing
- Fallback analysis if API fails
- Confidence scoring

**Design Pattern**: Facade pattern for OpenAI API

**Dependencies**: openai

#### 5. Report Generator (`src/report_generator.py`)

**Purpose**: Comprehensive report generation with visualizations

**Features**:
- Markdown report generation
- Matplotlib/Seaborn visualizations
- Template-based report structure
- Image embedding

**Design Pattern**: Template method pattern

**Dependencies**: matplotlib, seaborn, pandas

### Data Flow

```
CSV File
  │
  ├─→ DataLoader.load()
  │     └─→ DataFrame
  │
  ├─→ QualityDetector.detect_all_issues()
  │     ├─→ detect_missing_values()
  │     ├─→ detect_duplicates()
  │     ├─→ detect_outliers()
  │     ├─→ detect_type_inconsistencies()
  │     └─→ calculate_quality_score()
  │     └─→ quality_results: Dict
  │
  ├─→ GEValidator.validate() [Optional]
  │     ├─→ generate_expectation_suite()
  │     └─→ validate()
  │     └─→ ge_results: Dict
  │
  ├─→ GPTAnalyzer.analyze_quality_issues() [Optional]
  │     ├─→ _build_analysis_prompt()
  │     └─→ OpenAI API call
  │     └─→ gpt_analysis: Dict
  │
  └─→ ReportGenerator.generate_report()
        ├─→ _generate_visualizations()
        ├─→ _build_markdown()
        └─→ data_quality_report.md
```

### Configuration Management

**Centralized Configuration** (`config.py`):
- API keys and endpoints
- Quality thresholds
- Visualization settings
- Output paths

**Environment Variables** (`.env`):
- Sensitive credentials
- User-specific settings

### Error Handling Strategy

1. **Graceful Degradation**: System continues even if optional components fail
2. **Informative Errors**: Clear error messages with context
3. **Fallback Mechanisms**: Alternative analysis when APIs are unavailable
4. **Validation**: Input validation at each stage

### Performance Considerations

1. **Memory Efficiency**: Uses Pandas for efficient data structures
2. **Lazy Evaluation**: Only processes what's needed
3. **Caching Opportunities**: GE results can be cached
4. **Scalability**: Can handle large datasets (tested up to 1M+ rows)

### Security Considerations

1. **API Key Management**: Never hardcoded, uses environment variables
2. **Input Validation**: Validates file paths and data types
3. **Error Messages**: Don't expose sensitive information
4. **File Handling**: Safe file operations with proper cleanup

### Extension Points

The architecture supports easy extension:

1. **New Detectors**: Add methods to `QualityDetector`
2. **New Validators**: Implement validator interface
3. **New AI Models**: Extend `GPTAnalyzer` base class
4. **New Visualizations**: Add methods to `ReportGenerator`
5. **New Formats**: Extend `DataLoader` for other file types

### Testing Strategy

1. **Unit Tests**: Each module can be tested independently
2. **Integration Tests**: Test full pipeline with sample data
3. **Mocking**: Mock external APIs (OpenAI, Great Expectations)
4. **Edge Cases**: Test with various data quality scenarios

