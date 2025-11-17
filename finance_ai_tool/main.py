#!/usr/bin/env python3
"""
Finance AI Automation Tool
Main CLI Entry Point

A comprehensive tool for automated financial statement generation from trial balance data.
"""

import argparse
import os
import sys
from datetime import datetime
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from finance_ai_tool.parsers.trial_balance_parser import TrialBalanceParser
from finance_ai_tool.classifiers.account_classifier import AccountClassifier
from finance_ai_tool.validators.equation_validator import EquationValidator
from finance_ai_tool.generators.balance_sheet import BalanceSheetGenerator
from finance_ai_tool.generators.income_statement import IncomeStatementGenerator
from finance_ai_tool.generators.cash_flow import CashFlowGenerator
from finance_ai_tool.generators.equity_statement import EquityStatementGenerator
from finance_ai_tool.generators.summary import SummaryGenerator
from finance_ai_tool.writers.excel_writer import ExcelWriter


def print_banner():
    """Print the application banner."""
    banner = """
╔══════════════════════════════════════════════════════════════════════╗
║                    FINANCE AI AUTOMATION TOOL                        ║
║                         Version 1.0.0                                ║
╠══════════════════════════════════════════════════════════════════════╣
║  Automated Financial Statement Generation from Trial Balance Data    ║
║  - Balance Sheet                  - Cash Flow Statement              ║
║  - Income Statement               - Statement of Equity              ║
║  - Financial Ratios               - AI-Powered Classification        ║
╚══════════════════════════════════════════════════════════════════════╝
    """
    print(banner)


def process_trial_balance(input_file: str, output_file: str = None, verbose: bool = False) -> bool:
    """
    Process a trial balance file and generate financial statements.

    Args:
        input_file: Path to the trial balance Excel file
        output_file: Path for the output Excel file (optional)
        verbose: If True, print detailed progress

    Returns:
        True if successful, False otherwise
    """
    try:
        # Validate input file
        if not os.path.exists(input_file):
            print(f"Error: Input file '{input_file}' not found.")
            return False

        if not input_file.endswith(('.xlsx', '.xls')):
            print("Error: Input file must be an Excel file (.xlsx or .xls)")
            return False

        # Generate output filename if not provided
        if output_file is None:
            input_path = Path(input_file)
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            output_file = str(input_path.parent / f"Financial_Statements_{input_path.stem}_{timestamp}.xlsx")

        print(f"\n📂 Input File: {input_file}")
        print(f"📁 Output File: {output_file}")
        print("\n" + "=" * 70)

        # Step 1: Parse Trial Balance
        print("\n🔄 Step 1: Parsing Trial Balance...")
        parser = TrialBalanceParser()
        trial_balance = parser.parse(input_file)
        print(f"   ✓ Parsed {len(trial_balance.accounts)} accounts")
        print(f"   ✓ Company: {trial_balance.company_name or 'Not specified'}")
        print(f"   ✓ Period: {trial_balance.period or 'Not specified'}")

        if verbose:
            print(f"   ✓ Total Debits: {trial_balance.total_debits:,.2f}")
            print(f"   ✓ Total Credits: {trial_balance.total_credits:,.2f}")

        # Step 2: Classify Accounts
        print("\n🤖 Step 2: AI-Powered Account Classification...")
        classifier = AccountClassifier()
        trial_balance.accounts = classifier.classify_all_accounts(trial_balance.accounts)
        classification_report = classifier.get_classification_report(trial_balance.accounts)

        print(f"   ✓ Classified {classification_report['total_accounts']} accounts")
        for acc_type, accounts in classification_report['by_type'].items():
            print(f"      - {acc_type}: {len(accounts)} accounts")

        if classification_report['unclassified']:
            print(f"   ⚠ {len(classification_report['unclassified'])} accounts could not be classified")

        # Step 3: Validate Financial Equations
        print("\n✅ Step 3: Validating Financial Equations...")
        validator = EquationValidator()
        validation_results = validator.validate_all(trial_balance)

        for check_name, check_result in validation_results['checks'].items():
            status = "✓" if check_result['passed'] else "✗"
            print(f"   {status} {check_result['name']}")
            if verbose:
                print(f"      {check_result['message']}")

        if validation_results['warnings']:
            print(f"\n   ⚠ Warnings ({len(validation_results['warnings'])}):")
            for warning in validation_results['warnings'][:3]:
                print(f"      - {warning}")

        if validation_results['errors']:
            print(f"\n   ❌ Errors ({len(validation_results['errors'])}):")
            for error in validation_results['errors']:
                print(f"      - {error}")

        # Step 4: Generate Financial Statements
        print("\n📊 Step 4: Generating Financial Statements...")

        # Balance Sheet
        print("   🔄 Generating Balance Sheet...")
        bs_generator = BalanceSheetGenerator()
        balance_sheet = bs_generator.generate(trial_balance)
        print(f"      ✓ Total Assets: {balance_sheet['totals']['total_assets']:,.2f}")
        print(f"      ✓ Total Liabilities: {balance_sheet['totals']['total_liabilities']:,.2f}")
        print(f"      ✓ Total Equity: {balance_sheet['totals']['total_equity']:,.2f}")

        # Income Statement
        print("   🔄 Generating Income Statement...")
        is_generator = IncomeStatementGenerator()
        income_statement = is_generator.generate(trial_balance)
        print(f"      ✓ Total Revenue: {income_statement['revenue']['total']:,.2f}")
        print(f"      ✓ Net Income: {income_statement['calculations']['net_income']:,.2f}")
        print(f"      ✓ Net Profit Margin: {income_statement['calculations']['net_profit_margin']:.2f}%")

        # Cash Flow Statement
        print("   🔄 Generating Cash Flow Statement...")
        cf_generator = CashFlowGenerator()
        cash_flow = cf_generator.generate(trial_balance, income_statement, balance_sheet)
        print(f"      ✓ Net Cash from Operations: {cash_flow['operating_activities']['total']:,.2f}")
        print(f"      ✓ Ending Cash Balance: {cash_flow['summary']['ending_cash']:,.2f}")

        # Statement of Equity
        print("   🔄 Generating Statement of Equity...")
        eq_generator = EquityStatementGenerator()
        equity_statement = eq_generator.generate(trial_balance, income_statement)
        print(f"      ✓ Ending Total Equity: {equity_statement['summary']['ending_equity']:,.2f}")

        # Summary Report
        print("   🔄 Generating Summary Report...")
        sum_generator = SummaryGenerator()
        summary = sum_generator.generate(
            trial_balance_data={'accounts': len(trial_balance.accounts)},
            balance_sheet=balance_sheet,
            income_statement=income_statement,
            cash_flow=cash_flow,
            equity_statement=equity_statement,
            validation_results=validation_results,
            classification_report=classification_report
        )
        print(f"      ✓ Financial Health Score: {summary['financial_health_assessment']['overall_score']}/100")

        # Step 5: Export to Excel
        print("\n💾 Step 5: Exporting to Excel...")
        writer = ExcelWriter()
        writer.write_all_statements(
            output_file,
            balance_sheet,
            income_statement,
            cash_flow,
            equity_statement,
            summary
        )
        print(f"   ✓ Successfully exported to: {output_file}")

        # Final Summary
        print("\n" + "=" * 70)
        print("🎉 PROCESSING COMPLETE!")
        print("=" * 70)

        print("\n📋 EXECUTIVE SUMMARY:")
        print(f"   Total Assets:           {balance_sheet['totals']['total_assets']:>15,.2f}")
        print(f"   Total Liabilities:      {balance_sheet['totals']['total_liabilities']:>15,.2f}")
        print(f"   Total Equity:           {balance_sheet['totals']['total_equity']:>15,.2f}")
        print(f"   Total Revenue:          {income_statement['revenue']['total']:>15,.2f}")
        print(f"   Net Income:             {income_statement['calculations']['net_income']:>15,.2f}")
        print(f"   Financial Health Score: {summary['financial_health_assessment']['overall_score']}/100")

        # Balance Sheet Check
        if balance_sheet['totals']['is_balanced']:
            print("\n   ✓ Balance Sheet is BALANCED")
        else:
            print("\n   ⚠ Balance Sheet is NOT BALANCED - Review required")

        # Key Ratios
        print("\n📈 KEY FINANCIAL RATIOS:")
        ratios = summary['key_financial_indicators']
        print(f"   Current Ratio:          {ratios['liquidity_ratios']['current_ratio']:>15.2f}")
        print(f"   Debt to Equity:         {ratios['solvency_ratios']['debt_to_equity']:>15.2f}")
        print(f"   Return on Equity:       {ratios['profitability_ratios']['return_on_equity']:>14.2f}%")
        print(f"   Net Profit Margin:      {ratios['profitability_ratios']['net_profit_margin']:>14.2f}%")

        print(f"\n📁 Output saved to: {output_file}")
        print("\nOpen the Excel file to view detailed financial statements.")

        return True

    except Exception as e:
        print(f"\n❌ Error processing trial balance: {str(e)}")
        if verbose:
            import traceback
            traceback.print_exc()
        return False


def main():
    """Main entry point for the CLI application."""
    print_banner()

    parser = argparse.ArgumentParser(
        description='Finance AI Automation Tool - Generate financial statements from trial balance',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python main.py input.xlsx
  python main.py input.xlsx -o output.xlsx
  python main.py input.xlsx --verbose
  python main.py "Trial Balance.xlsx" -o "Financial_Report.xlsx" -v

The tool will generate:
  - Balance Sheet
  - Income Statement (Profit & Loss)
  - Cash Flow Statement
  - Statement of Changes in Equity
  - Comprehensive Summary Report
        """
    )

    parser.add_argument(
        'input_file',
        help='Path to the trial balance Excel file (.xlsx)'
    )

    parser.add_argument(
        '-o', '--output',
        dest='output_file',
        help='Path for the output Excel file (optional, auto-generated if not specified)'
    )

    parser.add_argument(
        '-v', '--verbose',
        action='store_true',
        help='Enable verbose output with detailed information'
    )

    parser.add_argument(
        '--version',
        action='version',
        version='Finance AI Automation Tool v1.0.0'
    )

    args = parser.parse_args()

    # Process the trial balance
    success = process_trial_balance(
        args.input_file,
        args.output_file,
        args.verbose
    )

    sys.exit(0 if success else 1)


if __name__ == '__main__':
    main()
