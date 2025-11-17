"""
Excel Writer
Generates formatted Excel workbooks with financial statements
"""
import xlsxwriter
from typing import Dict
from ..config import EXCEL_FORMATTING


class ExcelWriter:
    """
    Generates professionally formatted Excel workbooks with financial statements.
    """

    def __init__(self):
        self.formatting = EXCEL_FORMATTING

    def write_all_statements(
        self,
        output_path: str,
        balance_sheet: Dict,
        income_statement: Dict,
        cash_flow: Dict,
        equity_statement: Dict,
        summary: Dict
    ) -> None:
        """
        Write all financial statements to a single Excel workbook.

        Args:
            output_path: Path for the output Excel file
            balance_sheet: Balance sheet data
            income_statement: Income statement data
            cash_flow: Cash flow statement data
            equity_statement: Equity statement data
            summary: Summary report data
        """
        workbook = xlsxwriter.Workbook(output_path)

        # Create formats
        formats = self._create_formats(workbook)

        # Write each statement to its own sheet
        self._write_summary_sheet(workbook, summary, formats)
        self._write_balance_sheet(workbook, balance_sheet, formats)
        self._write_income_statement(workbook, income_statement, formats)
        self._write_cash_flow(workbook, cash_flow, formats)
        self._write_equity_statement(workbook, equity_statement, formats)

        workbook.close()

    def _create_formats(self, workbook) -> Dict:
        """Create Excel formatting styles."""
        formats = {
            'title': workbook.add_format({
                'bold': True,
                'font_size': 16,
                'align': 'center',
                'valign': 'vcenter',
                'bg_color': self.formatting['header_color'],
                'font_color': 'white',
                'border': 1
            }),
            'header': workbook.add_format({
                'bold': True,
                'font_size': 12,
                'bg_color': self.formatting['subheader_color'],
                'font_color': 'white',
                'border': 1
            }),
            'subheader': workbook.add_format({
                'bold': True,
                'font_size': 11,
                'bg_color': '#D9E2F3',
                'border': 1
            }),
            'total': workbook.add_format({
                'bold': True,
                'top': 2,
                'bottom': 2,
                'num_format': self.formatting['currency_format']
            }),
            'grand_total': workbook.add_format({
                'bold': True,
                'bg_color': self.formatting['total_color'],
                'top': 2,
                'bottom': 6,  # Double bottom border
                'num_format': self.formatting['currency_format']
            }),
            'currency': workbook.add_format({
                'num_format': self.formatting['currency_format']
            }),
            'percentage': workbook.add_format({
                'num_format': self.formatting['percentage_format']
            }),
            'text': workbook.add_format({
                'font_size': 11
            }),
            'indent': workbook.add_format({
                'font_size': 11,
                'indent': 1
            }),
            'info': workbook.add_format({
                'italic': True,
                'font_size': 10
            }),
            'warning': workbook.add_format({
                'font_color': 'red',
                'bold': True
            }),
            'success': workbook.add_format({
                'font_color': 'green',
                'bold': True
            })
        }
        return formats

    def _write_summary_sheet(self, workbook, summary: Dict, formats: Dict) -> None:
        """Write the summary report sheet."""
        sheet = workbook.add_worksheet('Summary')
        sheet.set_column('A:A', 45)
        sheet.set_column('B:B', 20)
        sheet.set_column('C:C', 20)

        row = 0

        # Title
        sheet.merge_range(row, 0, row, 2, 'FINANCIAL ANALYSIS SUMMARY REPORT', formats['title'])
        row += 2

        # Company Info
        sheet.write(row, 0, f"Company: {summary['company']}", formats['text'])
        row += 1
        sheet.write(row, 0, f"Period: {summary['period']}", formats['text'])
        row += 1
        sheet.write(row, 0, f"Generated: {summary['generated_at']}", formats['info'])
        row += 2

        # Executive Summary
        sheet.write(row, 0, 'EXECUTIVE SUMMARY', formats['header'])
        row += 1
        exec_sum = summary['executive_summary']
        sheet.write(row, 0, 'Total Assets', formats['indent'])
        sheet.write(row, 1, exec_sum['total_assets'], formats['currency'])
        row += 1
        sheet.write(row, 0, 'Total Liabilities', formats['indent'])
        sheet.write(row, 1, exec_sum['total_liabilities'], formats['currency'])
        row += 1
        sheet.write(row, 0, 'Total Equity', formats['indent'])
        sheet.write(row, 1, exec_sum['total_equity'], formats['currency'])
        row += 1
        sheet.write(row, 0, 'Total Revenue', formats['indent'])
        sheet.write(row, 1, exec_sum['total_revenue'], formats['currency'])
        row += 1
        sheet.write(row, 0, 'Net Income', formats['indent'])
        sheet.write(row, 1, exec_sum['net_income'], formats['currency'])
        row += 1
        sheet.write(row, 0, 'Balance Sheet Balanced', formats['indent'])
        if exec_sum['balance_sheet_balanced']:
            sheet.write(row, 1, 'YES', formats['success'])
        else:
            sheet.write(row, 1, 'NO - REVIEW REQUIRED', formats['warning'])
        row += 2

        # Financial Health
        sheet.write(row, 0, 'FINANCIAL HEALTH ASSESSMENT', formats['header'])
        row += 1
        health = summary['financial_health_assessment']
        sheet.write(row, 0, 'Overall Score', formats['indent'])
        sheet.write(row, 1, f"{health['overall_score']}/100")
        row += 1
        sheet.write(row, 0, 'Liquidity Status', formats['indent'])
        sheet.write(row, 1, health['liquidity_status'])
        row += 1
        sheet.write(row, 0, 'Profitability Status', formats['indent'])
        sheet.write(row, 1, health['profitability_status'])
        row += 1
        sheet.write(row, 0, 'Solvency Status', formats['indent'])
        sheet.write(row, 1, health['solvency_status'])
        row += 2

        # Key Ratios
        sheet.write(row, 0, 'KEY FINANCIAL RATIOS', formats['header'])
        row += 1
        ratios = summary['key_financial_indicators']

        sheet.write(row, 0, 'Current Ratio', formats['indent'])
        sheet.write(row, 1, ratios['liquidity_ratios']['current_ratio'], formats['currency'])
        row += 1
        sheet.write(row, 0, 'Debt to Equity', formats['indent'])
        sheet.write(row, 1, ratios['solvency_ratios']['debt_to_equity'], formats['currency'])
        row += 1
        sheet.write(row, 0, 'Net Profit Margin', formats['indent'])
        sheet.write(row, 1, ratios['profitability_ratios']['net_profit_margin'] / 100, formats['percentage'])
        row += 1
        sheet.write(row, 0, 'Return on Equity', formats['indent'])
        sheet.write(row, 1, ratios['profitability_ratios']['return_on_equity'] / 100, formats['percentage'])
        row += 2

        # Recommendations
        sheet.write(row, 0, 'RECOMMENDATIONS', formats['header'])
        row += 1
        for rec in summary['recommendations']:
            sheet.write(row, 0, f"• {rec}", formats['indent'])
            row += 1

    def _write_balance_sheet(self, workbook, balance_sheet: Dict, formats: Dict) -> None:
        """Write the balance sheet."""
        sheet = workbook.add_worksheet('Balance Sheet')
        sheet.set_column('A:A', 50)
        sheet.set_column('B:B', 15)

        row = 0

        # Title
        sheet.write(row, 0, 'BALANCE SHEET', formats['title'])
        row += 1
        sheet.write(row, 0, f"Company: {balance_sheet['company']}", formats['info'])
        row += 1
        sheet.write(row, 0, f"Period: {balance_sheet['period']}", formats['info'])
        row += 2

        # ASSETS
        sheet.write(row, 0, 'ASSETS', formats['header'])
        row += 1

        # Current Assets
        sheet.write(row, 0, 'Current Assets', formats['subheader'])
        row += 1
        for asset in balance_sheet['assets']['current_assets']:
            prefix = "Less: " if asset.get('is_contra') else ""
            sheet.write(row, 0, f"  {prefix}{asset['name']}", formats['indent'])
            sheet.write(row, 1, asset['balance'], formats['currency'])
            row += 1
        sheet.write(row, 0, 'Total Current Assets', formats['total'])
        sheet.write(row, 1, balance_sheet['assets']['total_current_assets'], formats['total'])
        row += 2

        # Non-Current Assets
        sheet.write(row, 0, 'Non-Current Assets', formats['subheader'])
        row += 1
        for asset in balance_sheet['assets']['non_current_assets']:
            prefix = "Less: " if asset.get('is_contra') else ""
            sheet.write(row, 0, f"  {prefix}{asset['name']}", formats['indent'])
            sheet.write(row, 1, asset['balance'], formats['currency'])
            row += 1
        sheet.write(row, 0, 'Total Non-Current Assets', formats['total'])
        sheet.write(row, 1, balance_sheet['assets']['total_non_current_assets'], formats['total'])
        row += 2

        sheet.write(row, 0, 'TOTAL ASSETS', formats['grand_total'])
        sheet.write(row, 1, balance_sheet['totals']['total_assets'], formats['grand_total'])
        row += 3

        # LIABILITIES AND EQUITY
        sheet.write(row, 0, 'LIABILITIES AND EQUITY', formats['header'])
        row += 1

        # Current Liabilities
        sheet.write(row, 0, 'Current Liabilities', formats['subheader'])
        row += 1
        for liability in balance_sheet['liabilities']['current_liabilities']:
            sheet.write(row, 0, f"  {liability['name']}", formats['indent'])
            sheet.write(row, 1, liability['balance'], formats['currency'])
            row += 1
        sheet.write(row, 0, 'Total Current Liabilities', formats['total'])
        sheet.write(row, 1, balance_sheet['liabilities']['total_current_liabilities'], formats['total'])
        row += 2

        # Non-Current Liabilities
        sheet.write(row, 0, 'Non-Current Liabilities', formats['subheader'])
        row += 1
        for liability in balance_sheet['liabilities']['non_current_liabilities']:
            sheet.write(row, 0, f"  {liability['name']}", formats['indent'])
            sheet.write(row, 1, liability['balance'], formats['currency'])
            row += 1
        sheet.write(row, 0, 'Total Non-Current Liabilities', formats['total'])
        sheet.write(row, 1, balance_sheet['liabilities']['total_non_current_liabilities'], formats['total'])
        row += 2

        sheet.write(row, 0, 'TOTAL LIABILITIES', formats['grand_total'])
        sheet.write(row, 1, balance_sheet['totals']['total_liabilities'], formats['grand_total'])
        row += 2

        # Equity
        sheet.write(row, 0, 'Equity', formats['subheader'])
        row += 1
        for equity in balance_sheet['equity']['equity_accounts']:
            sheet.write(row, 0, f"  {equity['name']}", formats['indent'])
            sheet.write(row, 1, equity['balance'], formats['currency'])
            row += 1
        sheet.write(row, 0, 'Total Equity', formats['total'])
        sheet.write(row, 1, balance_sheet['equity']['total_equity'], formats['total'])
        row += 2

        sheet.write(row, 0, 'TOTAL LIABILITIES AND EQUITY', formats['grand_total'])
        sheet.write(row, 1, balance_sheet['totals']['total_liabilities_and_equity'], formats['grand_total'])

    def _write_income_statement(self, workbook, income_statement: Dict, formats: Dict) -> None:
        """Write the income statement."""
        sheet = workbook.add_worksheet('Income Statement')
        sheet.set_column('A:A', 50)
        sheet.set_column('B:B', 15)

        row = 0

        # Title
        sheet.write(row, 0, 'INCOME STATEMENT', formats['title'])
        row += 1
        sheet.write(row, 0, f"Company: {income_statement['company']}", formats['info'])
        row += 1
        sheet.write(row, 0, f"Period: {income_statement['period']}", formats['info'])
        row += 2

        # Revenue
        sheet.write(row, 0, 'REVENUE', formats['header'])
        row += 1
        for item in income_statement['revenue']['items']:
            sheet.write(row, 0, f"  {item['name']}", formats['indent'])
            sheet.write(row, 1, item['balance'], formats['currency'])
            row += 1
        sheet.write(row, 0, 'Total Revenue', formats['total'])
        sheet.write(row, 1, income_statement['revenue']['total'], formats['total'])
        row += 2

        # Cost of Sales
        if income_statement['cost_of_sales']['total'] > 0:
            sheet.write(row, 0, 'COST OF SALES', formats['header'])
            row += 1
            for item in income_statement['cost_of_sales']['items']:
                sheet.write(row, 0, f"  {item['name']}", formats['indent'])
                sheet.write(row, 1, item['balance'], formats['currency'])
                row += 1
            sheet.write(row, 0, 'Total Cost of Sales', formats['total'])
            sheet.write(row, 1, -income_statement['cost_of_sales']['total'], formats['total'])
            row += 2

        # Gross Profit
        sheet.write(row, 0, 'GROSS PROFIT', formats['grand_total'])
        sheet.write(row, 1, income_statement['calculations']['gross_profit'], formats['grand_total'])
        row += 2

        # Operating Expenses
        sheet.write(row, 0, 'OPERATING EXPENSES', formats['header'])
        row += 1
        for item in income_statement['operating_expenses']['items']:
            sheet.write(row, 0, f"  {item['name']}", formats['indent'])
            sheet.write(row, 1, item['balance'], formats['currency'])
            row += 1
        sheet.write(row, 0, 'Total Operating Expenses', formats['total'])
        sheet.write(row, 1, -income_statement['operating_expenses']['total'], formats['total'])
        row += 2

        # Operating Income
        sheet.write(row, 0, 'OPERATING INCOME', formats['grand_total'])
        sheet.write(row, 1, income_statement['calculations']['operating_income'], formats['grand_total'])
        row += 2

        # Net Income
        sheet.write(row, 0, 'NET INCOME', formats['grand_total'])
        sheet.write(row, 1, income_statement['calculations']['net_income'], formats['grand_total'])
        row += 2

        # Ratios
        sheet.write(row, 0, 'KEY RATIOS', formats['header'])
        row += 1
        sheet.write(row, 0, '  Gross Profit Margin', formats['indent'])
        sheet.write(row, 1, income_statement['calculations']['gross_profit_margin'] / 100, formats['percentage'])
        row += 1
        sheet.write(row, 0, '  Operating Margin', formats['indent'])
        sheet.write(row, 1, income_statement['calculations']['operating_margin'] / 100, formats['percentage'])
        row += 1
        sheet.write(row, 0, '  Net Profit Margin', formats['indent'])
        sheet.write(row, 1, income_statement['calculations']['net_profit_margin'] / 100, formats['percentage'])

    def _write_cash_flow(self, workbook, cash_flow: Dict, formats: Dict) -> None:
        """Write the cash flow statement."""
        sheet = workbook.add_worksheet('Cash Flow')
        sheet.set_column('A:A', 50)
        sheet.set_column('B:B', 15)

        row = 0

        # Title
        sheet.write(row, 0, 'STATEMENT OF CASH FLOWS', formats['title'])
        row += 1
        sheet.write(row, 0, f"Company: {cash_flow['company']}", formats['info'])
        row += 1
        sheet.write(row, 0, f"Period: {cash_flow['period']}", formats['info'])
        row += 2

        # Operating Activities
        sheet.write(row, 0, 'CASH FLOWS FROM OPERATING ACTIVITIES', formats['header'])
        row += 1
        for item in cash_flow['operating_activities']['items']:
            if item['type'] == 'header':
                sheet.write(row, 0, item['name'], formats['subheader'])
            elif item['amount'] is not None:
                sheet.write(row, 0, f"  {item['name']}", formats['indent'])
                sheet.write(row, 1, item['amount'], formats['currency'])
            row += 1
        sheet.write(row, 0, 'Net Cash from Operating Activities', formats['total'])
        sheet.write(row, 1, cash_flow['operating_activities']['total'], formats['total'])
        row += 2

        # Investing Activities
        sheet.write(row, 0, 'CASH FLOWS FROM INVESTING ACTIVITIES', formats['header'])
        row += 1
        for item in cash_flow['investing_activities']['items']:
            if item.get('amount') is not None:
                sheet.write(row, 0, f"  {item['name']}", formats['indent'])
                sheet.write(row, 1, item['amount'], formats['currency'])
                row += 1
        sheet.write(row, 0, 'Net Cash from Investing Activities', formats['total'])
        sheet.write(row, 1, cash_flow['investing_activities']['total'], formats['total'])
        row += 2

        # Financing Activities
        sheet.write(row, 0, 'CASH FLOWS FROM FINANCING ACTIVITIES', formats['header'])
        row += 1
        for item in cash_flow['financing_activities']['items']:
            if item.get('amount') is not None:
                sheet.write(row, 0, f"  {item['name']}", formats['indent'])
                sheet.write(row, 1, item['amount'], formats['currency'])
                row += 1
        sheet.write(row, 0, 'Net Cash from Financing Activities', formats['total'])
        sheet.write(row, 1, cash_flow['financing_activities']['total'], formats['total'])
        row += 2

        # Summary
        sheet.write(row, 0, 'Net Increase/(Decrease) in Cash', formats['grand_total'])
        sheet.write(row, 1, cash_flow['summary']['net_increase_in_cash'], formats['grand_total'])
        row += 1
        sheet.write(row, 0, 'Beginning Cash Balance', formats['text'])
        sheet.write(row, 1, cash_flow['summary']['beginning_cash'], formats['currency'])
        row += 1
        sheet.write(row, 0, 'Ending Cash Balance', formats['grand_total'])
        sheet.write(row, 1, cash_flow['summary']['ending_cash'], formats['grand_total'])

    def _write_equity_statement(self, workbook, equity_statement: Dict, formats: Dict) -> None:
        """Write the statement of equity."""
        sheet = workbook.add_worksheet('Equity Statement')
        sheet.set_column('A:A', 50)
        sheet.set_column('B:B', 15)
        sheet.set_column('C:C', 15)
        sheet.set_column('D:D', 15)

        row = 0

        # Title
        sheet.merge_range(row, 0, row, 3, 'STATEMENT OF CHANGES IN EQUITY', formats['title'])
        row += 1
        sheet.write(row, 0, f"Company: {equity_statement['company']}", formats['info'])
        row += 1
        sheet.write(row, 0, f"Period: {equity_statement['period']}", formats['info'])
        row += 2

        # Components
        sheet.write(row, 0, 'Component', formats['header'])
        sheet.write(row, 1, 'Opening', formats['header'])
        sheet.write(row, 2, 'Change', formats['header'])
        sheet.write(row, 3, 'Closing', formats['header'])
        row += 1

        for component in equity_statement['components']:
            sheet.write(row, 0, component['name'], formats['indent'])
            sheet.write(row, 1, component['opening_balance'], formats['currency'])
            sheet.write(row, 2, component['change'], formats['currency'])
            sheet.write(row, 3, component['closing_balance'], formats['currency'])
            row += 1

        row += 1

        # Summary
        sheet.write(row, 0, 'SUMMARY', formats['header'])
        row += 1
        sheet.write(row, 0, 'Beginning Total Equity', formats['indent'])
        sheet.write(row, 1, equity_statement['summary']['beginning_equity'], formats['currency'])
        row += 1
        sheet.write(row, 0, 'Add: Net Income', formats['indent'])
        sheet.write(row, 1, equity_statement['summary']['net_income'], formats['currency'])
        row += 1
        sheet.write(row, 0, 'Ending Total Equity', formats['grand_total'])
        sheet.write(row, 1, equity_statement['summary']['ending_equity'], formats['grand_total'])
