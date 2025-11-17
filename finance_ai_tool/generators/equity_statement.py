"""
Statement of Changes in Equity Generator
Generates a Statement of Equity showing changes in equity components
"""
from typing import Dict, List
from ..models.account import TrialBalance, Account, AccountCategory


class EquityStatementGenerator:
    """
    Generates a Statement of Changes in Equity from trial balance data.
    """

    def generate(self, trial_balance: TrialBalance, income_statement: Dict) -> Dict:
        """
        Generate a Statement of Changes in Equity.

        Args:
            trial_balance: TrialBalance with classified accounts
            income_statement: Generated income statement

        Returns:
            Dictionary containing Statement of Equity structure
        """
        equity_statement = {
            'title': 'Statement of Changes in Equity',
            'company': trial_balance.company_name,
            'period': trial_balance.period,
            'components': self._generate_equity_components(trial_balance),
            'movements': self._generate_movements(trial_balance, income_statement),
            'summary': {}
        }

        # Calculate totals
        beginning_equity = sum(comp['opening_balance'] for comp in equity_statement['components'])
        net_income = income_statement['calculations']['net_income']
        other_movements = sum(mov['amount'] for mov in equity_statement['movements'])
        ending_equity = beginning_equity + net_income + other_movements

        equity_statement['summary'] = {
            'beginning_equity': beginning_equity,
            'net_income': net_income,
            'other_comprehensive_income': 0,
            'dividends': self._get_dividends(trial_balance),
            'capital_contributions': self._get_capital_contributions(trial_balance),
            'ending_equity': ending_equity
        }

        return equity_statement

    def _generate_equity_components(self, trial_balance: TrialBalance) -> List[Dict]:
        """Generate list of equity components with their balances."""
        components = []

        for account in trial_balance.accounts:
            if account.category == AccountCategory.EQUITY:
                opening = account.opening_balance if account.opening_balance else 0
                closing = abs(account.closing_balance) if account.closing_balance else abs(account.balance)

                components.append({
                    'name': account.name,
                    'opening_balance': opening,
                    'closing_balance': closing,
                    'change': closing - opening
                })

        return components

    def _generate_movements(self, trial_balance: TrialBalance, income_statement: Dict) -> List[Dict]:
        """Generate list of equity movements."""
        movements = []

        # Add net income
        movements.append({
            'type': 'Net Income for the Period',
            'amount': income_statement['calculations']['net_income']
        })

        # Check for dividends
        dividends = self._get_dividends(trial_balance)
        if dividends > 0:
            movements.append({
                'type': 'Dividends Declared',
                'amount': -dividends
            })

        # Check for share issuances
        for account in trial_balance.accounts:
            if account.category == AccountCategory.EQUITY:
                name_lower = account.name.lower()
                if 'share application' in name_lower:
                    # New share applications
                    if account.credit > 0:
                        movements.append({
                            'type': f'Share Application - {account.name}',
                            'amount': account.credit
                        })

        return movements

    def _get_dividends(self, trial_balance: TrialBalance) -> float:
        """Get total dividends declared."""
        for account in trial_balance.accounts:
            if 'dividend' in account.name.lower():
                return abs(account.balance) if account.balance != 0 else abs(account.closing_balance)
        return 0

    def _get_capital_contributions(self, trial_balance: TrialBalance) -> float:
        """Get total capital contributions."""
        contributions = 0

        for account in trial_balance.accounts:
            if account.category == AccountCategory.EQUITY:
                if 'capital' in account.name.lower():
                    if account.credit > 0:
                        contributions += account.credit

        return contributions

    def format_for_display(self, equity_statement: Dict) -> str:
        """
        Format the Statement of Equity for text display.

        Args:
            equity_statement: Generated equity statement dictionary

        Returns:
            Formatted string representation
        """
        lines = []
        lines.append("=" * 80)
        lines.append("STATEMENT OF CHANGES IN EQUITY")
        lines.append(f"Company: {equity_statement['company']}")
        lines.append(f"Period: {equity_statement['period']}")
        lines.append("=" * 80)

        # Equity Components
        lines.append("\nEQUITY COMPONENTS")
        lines.append("-" * 80)
        lines.append(f"{'Component':<40} {'Opening':<15} {'Change':<15} {'Closing':<15}")
        lines.append("-" * 80)

        for component in equity_statement['components']:
            lines.append(
                f"{component['name']:<40} {component['opening_balance']:>12,.2f}   "
                f"{component['change']:>12,.2f}   {component['closing_balance']:>12,.2f}"
            )

        # Movements
        lines.append("\nMOVEMENTS DURING THE PERIOD")
        lines.append("-" * 80)
        for movement in equity_statement['movements']:
            lines.append(f"  {movement['type']:<55} {movement['amount']:>12,.2f}")

        # Summary
        lines.append("\n" + "=" * 80)
        lines.append("SUMMARY OF CHANGES")
        lines.append("-" * 80)
        lines.append(f"{'Beginning Total Equity':<55} {equity_statement['summary']['beginning_equity']:>12,.2f}")
        lines.append(f"{'Add: Net Income':<55} {equity_statement['summary']['net_income']:>12,.2f}")
        if equity_statement['summary']['dividends'] > 0:
            lines.append(f"{'Less: Dividends':<55} ({equity_statement['summary']['dividends']:>11,.2f})")
        if equity_statement['summary']['capital_contributions'] > 0:
            lines.append(f"{'Add: Capital Contributions':<55} {equity_statement['summary']['capital_contributions']:>12,.2f}")
        lines.append("=" * 80)
        lines.append(f"{'Ending Total Equity':<55} {equity_statement['summary']['ending_equity']:>12,.2f}")

        return "\n".join(lines)
