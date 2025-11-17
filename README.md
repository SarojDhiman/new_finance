# Finance AI Automation Tool

A comprehensive Python-based tool for automated financial statement generation from trial balance data. This tool uses AI-powered account classification to automatically categorize accounts and generate complete financial statements.

## Features

### Core Capabilities
- **AI-Powered Account Classification**: Automatically classifies accounts into assets, liabilities, equity, revenue, and expenses using intelligent keyword matching and pattern recognition
- **Multi-Format Trial Balance Support**: Parses various Excel formats including simple and detailed trial balances
- **Financial Equation Validation**: Validates fundamental accounting equations:
  - Trial Balance Equation (Debits = Credits)
  - Accounting Equation (Assets = Liabilities + Equity)
  - Income Statement consistency

### Generated Financial Statements
1. **Balance Sheet** - Assets, Liabilities, and Equity
2. **Income Statement (Profit & Loss)** - Revenue, Expenses, and Net Income
3. **Cash Flow Statement** - Operating, Investing, and Financing activities
4. **Statement of Changes in Equity** - Equity movements during the period
5. **Comprehensive Summary Report** - Key metrics, ratios, and recommendations

### Financial Analysis
- **Liquidity Ratios**: Current Ratio, Quick Ratio
- **Solvency Ratios**: Debt to Equity, Debt to Assets
- **Profitability Ratios**: Gross Profit Margin, Operating Margin, Net Profit Margin, ROA, ROE
- **Financial Health Assessment**: Overall score with strengths and concerns
- **Actionable Recommendations**: AI-generated suggestions for improvement

## Installation

### Prerequisites
- Python 3.8 or higher
- pip (Python package manager)

### Quick Install

```bash
# Clone the repository
git clone <repository-url>
cd new_finance

# Install dependencies
pip install -r requirements.txt

# Or install as a package
pip install -e .
```

## Usage

### Basic Usage

```bash
# Process a trial balance file
python -m finance_ai_tool.main "Trial Balance - 01.xlsx"

# Specify output file
python -m finance_ai_tool.main "Trial Balance - 01.xlsx" -o "My_Financial_Report.xlsx"

# Enable verbose output
python -m finance_ai_tool.main "Trial Balance - 01.xlsx" --verbose
```

### Command Line Options

```
usage: main.py [-h] [-o OUTPUT_FILE] [-v] [--version] input_file

positional arguments:
  input_file            Path to the trial balance Excel file (.xlsx)

optional arguments:
  -h, --help            show this help message and exit
  -o, --output          Path for the output Excel file
  -v, --verbose         Enable verbose output with detailed information
  --version             show program's version number and exit
```

### Example

```bash
python -m finance_ai_tool.main "Trial Balance - 01.xlsx" -v
```

This will:
1. Parse the trial balance
2. Classify all accounts using AI
3. Validate financial equations
4. Generate all financial statements
5. Export to a formatted Excel workbook
6. Display a comprehensive summary

## Project Structure

```
finance_ai_tool/
├── __init__.py              # Package initialization
├── main.py                  # CLI entry point
├── config.py                # Configuration and classification rules
├── parsers/
│   └── trial_balance_parser.py   # Multi-format trial balance parser
├── classifiers/
│   └── account_classifier.py     # AI-powered account classification
├── validators/
│   └── equation_validator.py     # Financial equation validation
├── generators/
│   ├── balance_sheet.py          # Balance Sheet generator
│   ├── income_statement.py       # Income Statement generator
│   ├── cash_flow.py              # Cash Flow Statement generator
│   ├── equity_statement.py       # Statement of Equity generator
│   └── summary.py                # Summary report generator
├── writers/
│   └── excel_writer.py           # Excel workbook writer
└── models/
    └── account.py                # Data models
```

## Output Excel File Structure

The generated Excel file contains the following sheets:

1. **Summary** - Executive summary with key metrics, health assessment, and recommendations
2. **Balance Sheet** - Formatted balance sheet with assets, liabilities, and equity
3. **Income Statement** - Revenue, expenses, and profitability metrics
4. **Cash Flow** - Cash flows from operating, investing, and financing activities
5. **Equity Statement** - Changes in equity components

## Account Classification

The tool uses intelligent keyword matching to classify accounts. Here's how it works:

### Assets
- **Current Assets**: Cash, Bank, Receivables, Inventory, Prepaid expenses
- **Non-Current Assets**: Equipment, Property, Vehicles, Accumulated Depreciation

### Liabilities
- **Current Liabilities**: Payables, Accruals, Credit Cards, Short-term loans
- **Non-Current Liabilities**: Long-term loans, Mortgages

### Equity
- Capital accounts, Share capital, Retained earnings, Reserves

### Revenue & Expenses
- Revenue: Sales, Service income, Fee income
- Operating Expenses: Salaries, Rent, Utilities, Marketing, etc.
- Tax: Income tax expenses

## Validation Checks

The tool performs the following validations:

1. **Trial Balance Equation**: Total Debits = Total Credits
2. **Accounting Equation**: Assets = Liabilities + Equity
3. **Debit/Credit Rules**: Verifies accounts follow normal conventions
4. **Classification Completeness**: Identifies unclassified accounts
5. **Financial Ratio Consistency**: Checks for anomalies

## Customization

### Adding Classification Rules

Edit `finance_ai_tool/config.py` to add new keywords:

```python
CLASSIFICATION_RULES = {
    'CURRENT_ASSETS': [
        'cash', 'bank', 'receivable', ...
        # Add your custom keywords here
    ],
    ...
}
```

### Modifying Excel Formatting

Edit the `EXCEL_FORMATTING` dictionary in `config.py`:

```python
EXCEL_FORMATTING = {
    'header_color': '#2F5496',
    'currency_format': '#,##0.00',
    ...
}
```

## Sample Files Included

The repository includes sample trial balance files for testing:

- `Trial Balance - 01.xlsx` to `Trial Balance -04.xlsx`
- `Trial Balance_ Complex Company.xlsx`
- Various financial statement templates

## Error Handling

The tool handles common errors:
- Missing or invalid input files
- Unrecognized account formats
- Imbalanced trial balances (with warnings)
- Missing classifications (with suggestions)

## Financial Health Scoring

The tool provides an overall financial health score (0-100) based on:
- **Liquidity** (25 points) - Current ratio assessment
- **Profitability** (25 points) - Net profit margin
- **Solvency** (25 points) - Debt to equity ratio
- **Cash Flow** (25 points) - Net cash flow direction

## Limitations

- Cash flow statement uses simplified indirect method
- Some estimates are based on closing balances only (not comparative periods)
- Manual review recommended for complex scenarios
- Works best with standard account naming conventions

## Contributing

Contributions are welcome! Areas for improvement:
- Support for more trial balance formats
- Enhanced AI classification using machine learning
- Comparative period analysis
- More financial ratios and metrics
- API integration capabilities

## License

MIT License

## Support

For issues and feature requests, please open a GitHub issue.

---

**Finance AI Automation Tool** - Transforming raw trial balance data into insightful financial statements with the power of AI.
