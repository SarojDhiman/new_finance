"""
Financial Summary Report Generator
Generates a comprehensive summary of all financial statements and analysis
"""
from typing import Dict, List
from datetime import datetime


class SummaryGenerator:
    """
    Generates a comprehensive summary report of all financial analysis.
    """

    def generate(
        self,
        trial_balance_data: Dict,
        balance_sheet: Dict,
        income_statement: Dict,
        cash_flow: Dict,
        equity_statement: Dict,
        validation_results: Dict,
        classification_report: Dict
    ) -> Dict:
        """
        Generate a comprehensive financial summary.

        Args:
            trial_balance_data: Original trial balance information
            balance_sheet: Generated balance sheet
            income_statement: Generated income statement
            cash_flow: Generated cash flow statement
            equity_statement: Generated equity statement
            validation_results: Results from equation validation
            classification_report: Account classification report

        Returns:
            Dictionary containing comprehensive summary
        """
        summary = {
            'title': 'Financial Analysis Summary Report',
            'generated_at': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'company': balance_sheet.get('company', 'Unknown'),
            'period': balance_sheet.get('period', 'Unknown'),
            'executive_summary': self._generate_executive_summary(
                balance_sheet, income_statement, cash_flow
            ),
            'key_financial_indicators': self._calculate_financial_ratios(
                balance_sheet, income_statement
            ),
            'financial_health_assessment': self._assess_financial_health(
                balance_sheet, income_statement, cash_flow
            ),
            'validation_summary': self._summarize_validation(validation_results),
            'classification_summary': self._summarize_classification(classification_report),
            'recommendations': self._generate_recommendations(
                balance_sheet, income_statement, validation_results
            )
        }

        return summary

    def _generate_executive_summary(
        self,
        balance_sheet: Dict,
        income_statement: Dict,
        cash_flow: Dict
    ) -> Dict:
        """Generate executive summary of key metrics."""
        return {
            'total_assets': balance_sheet['totals']['total_assets'],
            'total_liabilities': balance_sheet['totals']['total_liabilities'],
            'total_equity': balance_sheet['totals']['total_equity'],
            'total_revenue': income_statement['revenue']['total'],
            'net_income': income_statement['calculations']['net_income'],
            'net_cash_flow': cash_flow['summary']['net_increase_in_cash'],
            'balance_sheet_balanced': balance_sheet['totals']['is_balanced']
        }

    def _calculate_financial_ratios(
        self,
        balance_sheet: Dict,
        income_statement: Dict
    ) -> Dict:
        """Calculate key financial ratios."""
        total_assets = balance_sheet['totals']['total_assets']
        total_liabilities = balance_sheet['totals']['total_liabilities']
        total_equity = balance_sheet['totals']['total_equity']
        current_assets = balance_sheet['assets']['total_current_assets']
        current_liabilities = balance_sheet['liabilities']['total_current_liabilities']
        revenue = income_statement['revenue']['total']
        net_income = income_statement['calculations']['net_income']

        ratios = {
            'liquidity_ratios': {
                'current_ratio': current_assets / current_liabilities if current_liabilities > 0 else 0,
                'quick_ratio': (current_assets * 0.8) / current_liabilities if current_liabilities > 0 else 0,  # Estimate
            },
            'solvency_ratios': {
                'debt_to_equity': total_liabilities / total_equity if total_equity > 0 else 0,
                'debt_to_assets': total_liabilities / total_assets if total_assets > 0 else 0,
                'equity_ratio': total_equity / total_assets if total_assets > 0 else 0,
            },
            'profitability_ratios': {
                'gross_profit_margin': income_statement['calculations']['gross_profit_margin'],
                'operating_margin': income_statement['calculations']['operating_margin'],
                'net_profit_margin': income_statement['calculations']['net_profit_margin'],
                'return_on_assets': (net_income / total_assets * 100) if total_assets > 0 else 0,
                'return_on_equity': (net_income / total_equity * 100) if total_equity > 0 else 0,
            },
            'efficiency_ratios': {
                'asset_turnover': revenue / total_assets if total_assets > 0 else 0,
            }
        }

        return ratios

    def _assess_financial_health(
        self,
        balance_sheet: Dict,
        income_statement: Dict,
        cash_flow: Dict
    ) -> Dict:
        """Assess overall financial health."""
        assessment = {
            'overall_score': 0,
            'liquidity_status': '',
            'profitability_status': '',
            'solvency_status': '',
            'cash_flow_status': '',
            'concerns': [],
            'strengths': []
        }

        # Liquidity assessment
        current_ratio = balance_sheet['assets']['total_current_assets'] / balance_sheet['liabilities']['total_current_liabilities'] if balance_sheet['liabilities']['total_current_liabilities'] > 0 else 0

        if current_ratio >= 2:
            assessment['liquidity_status'] = 'Excellent'
            assessment['strengths'].append('Strong liquidity position with current ratio above 2.0')
            assessment['overall_score'] += 25
        elif current_ratio >= 1.5:
            assessment['liquidity_status'] = 'Good'
            assessment['strengths'].append('Healthy liquidity with current ratio above 1.5')
            assessment['overall_score'] += 20
        elif current_ratio >= 1:
            assessment['liquidity_status'] = 'Adequate'
            assessment['overall_score'] += 15
        else:
            assessment['liquidity_status'] = 'Concerning'
            assessment['concerns'].append('Current ratio below 1.0 - potential liquidity issues')
            assessment['overall_score'] += 5

        # Profitability assessment
        net_profit_margin = income_statement['calculations']['net_profit_margin']
        if net_profit_margin > 20:
            assessment['profitability_status'] = 'Excellent'
            assessment['strengths'].append(f'High profit margin of {net_profit_margin:.2f}%')
            assessment['overall_score'] += 25
        elif net_profit_margin > 10:
            assessment['profitability_status'] = 'Good'
            assessment['strengths'].append(f'Healthy profit margin of {net_profit_margin:.2f}%')
            assessment['overall_score'] += 20
        elif net_profit_margin > 0:
            assessment['profitability_status'] = 'Adequate'
            assessment['overall_score'] += 15
        else:
            assessment['profitability_status'] = 'Loss-making'
            assessment['concerns'].append(f'Company is operating at a loss ({net_profit_margin:.2f}%)')
            assessment['overall_score'] += 0

        # Solvency assessment
        debt_to_equity = balance_sheet['totals']['total_liabilities'] / balance_sheet['totals']['total_equity'] if balance_sheet['totals']['total_equity'] > 0 else 999

        if debt_to_equity < 0.5:
            assessment['solvency_status'] = 'Excellent'
            assessment['strengths'].append('Low debt levels with D/E ratio below 0.5')
            assessment['overall_score'] += 25
        elif debt_to_equity < 1:
            assessment['solvency_status'] = 'Good'
            assessment['strengths'].append('Manageable debt levels')
            assessment['overall_score'] += 20
        elif debt_to_equity < 2:
            assessment['solvency_status'] = 'Moderate'
            assessment['overall_score'] += 15
        else:
            assessment['solvency_status'] = 'High Risk'
            assessment['concerns'].append(f'High debt to equity ratio of {debt_to_equity:.2f}')
            assessment['overall_score'] += 5

        # Cash flow assessment
        net_cash = cash_flow['summary']['net_increase_in_cash']
        if net_cash > 0:
            assessment['cash_flow_status'] = 'Positive'
            assessment['strengths'].append('Positive net cash flow')
            assessment['overall_score'] += 25
        else:
            assessment['cash_flow_status'] = 'Negative'
            assessment['concerns'].append('Negative net cash flow')
            assessment['overall_score'] += 10

        return assessment

    def _summarize_validation(self, validation_results: Dict) -> Dict:
        """Summarize validation results."""
        return {
            'overall_valid': validation_results.get('is_valid', False),
            'checks_passed': sum(1 for check in validation_results.get('checks', {}).values() if check.get('passed', False)),
            'total_checks': len(validation_results.get('checks', {})),
            'warnings_count': len(validation_results.get('warnings', [])),
            'errors_count': len(validation_results.get('errors', [])),
            'key_warnings': validation_results.get('warnings', [])[:5],
            'key_errors': validation_results.get('errors', [])[:5]
        }

    def _summarize_classification(self, classification_report: Dict) -> Dict:
        """Summarize account classification."""
        return {
            'total_accounts': classification_report.get('total_accounts', 0),
            'accounts_by_type': {
                k: len(v) for k, v in classification_report.get('by_type', {}).items()
            },
            'unclassified_count': len(classification_report.get('unclassified', [])),
            'classification_accuracy': (
                (classification_report.get('total_accounts', 0) - len(classification_report.get('unclassified', []))) /
                classification_report.get('total_accounts', 1) * 100
            )
        }

    def _generate_recommendations(
        self,
        balance_sheet: Dict,
        income_statement: Dict,
        validation_results: Dict
    ) -> List[str]:
        """Generate actionable recommendations."""
        recommendations = []

        # Check for validation issues
        if not validation_results.get('is_valid', False):
            recommendations.append("CRITICAL: Address validation errors before finalizing statements")

        # Liquidity recommendations
        current_ratio = balance_sheet['assets']['total_current_assets'] / balance_sheet['liabilities']['total_current_liabilities'] if balance_sheet['liabilities']['total_current_liabilities'] > 0 else 0

        if current_ratio < 1.2:
            recommendations.append("Consider improving short-term liquidity by increasing current assets or reducing current liabilities")

        # Profitability recommendations
        if income_statement['calculations']['net_income'] < 0:
            recommendations.append("Review and optimize cost structure to improve profitability")
            recommendations.append("Analyze revenue streams for growth opportunities")

        # Expense analysis
        if income_statement['operating_expenses']['total'] > income_statement['revenue']['total'] * 0.5:
            recommendations.append("Operating expenses are high relative to revenue - consider cost optimization")

        # Balance sheet recommendations
        if not balance_sheet['totals']['is_balanced']:
            recommendations.append("IMPORTANT: Balance sheet is not balanced - review account classifications and calculations")

        # Add general best practices
        if len(recommendations) < 3:
            recommendations.append("Maintain regular financial monitoring and analysis")
            recommendations.append("Keep detailed records for audit trail")

        return recommendations

    def format_for_display(self, summary: Dict) -> str:
        """
        Format the summary report for text display.

        Args:
            summary: Generated summary dictionary

        Returns:
            Formatted string representation
        """
        lines = []
        lines.append("=" * 80)
        lines.append("FINANCIAL ANALYSIS SUMMARY REPORT")
        lines.append(f"Company: {summary['company']}")
        lines.append(f"Period: {summary['period']}")
        lines.append(f"Generated: {summary['generated_at']}")
        lines.append("=" * 80)

        # Executive Summary
        lines.append("\nEXECUTIVE SUMMARY")
        lines.append("-" * 80)
        exec_sum = summary['executive_summary']
        lines.append(f"  Total Assets:            {exec_sum['total_assets']:>15,.2f}")
        lines.append(f"  Total Liabilities:       {exec_sum['total_liabilities']:>15,.2f}")
        lines.append(f"  Total Equity:            {exec_sum['total_equity']:>15,.2f}")
        lines.append(f"  Total Revenue:           {exec_sum['total_revenue']:>15,.2f}")
        lines.append(f"  Net Income:              {exec_sum['net_income']:>15,.2f}")
        lines.append(f"  Net Cash Flow:           {exec_sum['net_cash_flow']:>15,.2f}")
        lines.append(f"  Balance Sheet Balanced:  {'Yes' if exec_sum['balance_sheet_balanced'] else 'NO - REVIEW REQUIRED'}")

        # Financial Health
        lines.append("\nFINANCIAL HEALTH ASSESSMENT")
        lines.append("-" * 80)
        health = summary['financial_health_assessment']
        lines.append(f"  Overall Score: {health['overall_score']}/100")
        lines.append(f"  Liquidity Status: {health['liquidity_status']}")
        lines.append(f"  Profitability Status: {health['profitability_status']}")
        lines.append(f"  Solvency Status: {health['solvency_status']}")
        lines.append(f"  Cash Flow Status: {health['cash_flow_status']}")

        if health['strengths']:
            lines.append("\n  Strengths:")
            for strength in health['strengths']:
                lines.append(f"    + {strength}")

        if health['concerns']:
            lines.append("\n  Concerns:")
            for concern in health['concerns']:
                lines.append(f"    ! {concern}")

        # Key Ratios
        lines.append("\nKEY FINANCIAL RATIOS")
        lines.append("-" * 80)
        ratios = summary['key_financial_indicators']

        lines.append("  Liquidity Ratios:")
        lines.append(f"    Current Ratio:              {ratios['liquidity_ratios']['current_ratio']:.2f}")
        lines.append(f"    Quick Ratio (est.):         {ratios['liquidity_ratios']['quick_ratio']:.2f}")

        lines.append("\n  Solvency Ratios:")
        lines.append(f"    Debt to Equity:             {ratios['solvency_ratios']['debt_to_equity']:.2f}")
        lines.append(f"    Debt to Assets:             {ratios['solvency_ratios']['debt_to_assets']:.2f}")
        lines.append(f"    Equity Ratio:               {ratios['solvency_ratios']['equity_ratio']:.2f}")

        lines.append("\n  Profitability Ratios:")
        lines.append(f"    Gross Profit Margin:        {ratios['profitability_ratios']['gross_profit_margin']:.2f}%")
        lines.append(f"    Operating Margin:           {ratios['profitability_ratios']['operating_margin']:.2f}%")
        lines.append(f"    Net Profit Margin:          {ratios['profitability_ratios']['net_profit_margin']:.2f}%")
        lines.append(f"    Return on Assets:           {ratios['profitability_ratios']['return_on_assets']:.2f}%")
        lines.append(f"    Return on Equity:           {ratios['profitability_ratios']['return_on_equity']:.2f}%")

        # Validation Summary
        lines.append("\nVALIDATION SUMMARY")
        lines.append("-" * 80)
        val = summary['validation_summary']
        lines.append(f"  Overall Valid: {'Yes' if val['overall_valid'] else 'NO'}")
        lines.append(f"  Checks Passed: {val['checks_passed']}/{val['total_checks']}")
        lines.append(f"  Warnings: {val['warnings_count']}")
        lines.append(f"  Errors: {val['errors_count']}")

        # Classification Summary
        lines.append("\nCLASSIFICATION SUMMARY")
        lines.append("-" * 80)
        cls = summary['classification_summary']
        lines.append(f"  Total Accounts: {cls['total_accounts']}")
        lines.append(f"  Classification Accuracy: {cls['classification_accuracy']:.1f}%")
        for acc_type, count in cls['accounts_by_type'].items():
            lines.append(f"    {acc_type}: {count}")

        # Recommendations
        lines.append("\nRECOMMENDATIONS")
        lines.append("-" * 80)
        for i, rec in enumerate(summary['recommendations'], 1):
            lines.append(f"  {i}. {rec}")

        lines.append("\n" + "=" * 80)

        return "\n".join(lines)
