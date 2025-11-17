"""
Balance Sheet Generator
Generates a formatted Balance Sheet from classified trial balance data
"""
from typing import Dict, List
from ..models.account import TrialBalance, Account, AccountType, AccountCategory


class BalanceSheetGenerator:
    """
    Generates a Balance Sheet from trial balance data.
    """

    def generate(self, trial_balance: TrialBalance) -> Dict:
        """
        Generate a complete Balance Sheet.

        Args:
            trial_balance: TrialBalance with classified accounts

        Returns:
            Dictionary containing Balance Sheet structure
        """
        balance_sheet = {
            'title': 'Balance Sheet',
            'company': trial_balance.company_name,
            'period': trial_balance.period,
            'assets': self._generate_assets_section(trial_balance),
            'liabilities': self._generate_liabilities_section(trial_balance),
            'equity': self._generate_equity_section(trial_balance),
            'totals': {}
        }

        # Calculate totals
        total_assets = (
            balance_sheet['assets']['total_current_assets'] +
            balance_sheet['assets']['total_non_current_assets']
        )

        total_liabilities = (
            balance_sheet['liabilities']['total_current_liabilities'] +
            balance_sheet['liabilities']['total_non_current_liabilities']
        )

        total_equity = balance_sheet['equity']['total_equity']

        balance_sheet['totals'] = {
            'total_assets': total_assets,
            'total_liabilities': total_liabilities,
            'total_equity': total_equity,
            'total_liabilities_and_equity': total_liabilities + total_equity,
            'is_balanced': abs(total_assets - (total_liabilities + total_equity)) < 0.01
        }

        return balance_sheet

    def _generate_assets_section(self, trial_balance: TrialBalance) -> Dict:
        """Generate the Assets section of the Balance Sheet."""
        current_assets = []
        non_current_assets = []

        for account in trial_balance.accounts:
            if account.category == AccountCategory.CURRENT_ASSETS:
                balance = self._get_account_balance(account)
                if account.is_contra:
                    balance = -abs(balance)
                current_assets.append({
                    'name': account.name,
                    'balance': balance,
                    'is_contra': account.is_contra
                })

            elif account.category == AccountCategory.NON_CURRENT_ASSETS:
                balance = self._get_account_balance(account)
                if account.is_contra:
                    balance = -abs(balance)
                non_current_assets.append({
                    'name': account.name,
                    'balance': balance,
                    'is_contra': account.is_contra
                })

        total_current = sum(a['balance'] for a in current_assets)
        total_non_current = sum(a['balance'] for a in non_current_assets)

        return {
            'current_assets': current_assets,
            'total_current_assets': total_current,
            'non_current_assets': non_current_assets,
            'total_non_current_assets': total_non_current
        }

    def _generate_liabilities_section(self, trial_balance: TrialBalance) -> Dict:
        """Generate the Liabilities section of the Balance Sheet."""
        current_liabilities = []
        non_current_liabilities = []

        for account in trial_balance.accounts:
            if account.category == AccountCategory.CURRENT_LIABILITIES:
                balance = abs(self._get_account_balance(account))
                current_liabilities.append({
                    'name': account.name,
                    'balance': balance
                })

            elif account.category == AccountCategory.NON_CURRENT_LIABILITIES:
                balance = abs(self._get_account_balance(account))
                non_current_liabilities.append({
                    'name': account.name,
                    'balance': balance
                })

        total_current = sum(a['balance'] for a in current_liabilities)
        total_non_current = sum(a['balance'] for a in non_current_liabilities)

        return {
            'current_liabilities': current_liabilities,
            'total_current_liabilities': total_current,
            'non_current_liabilities': non_current_liabilities,
            'total_non_current_liabilities': total_non_current
        }

    def _generate_equity_section(self, trial_balance: TrialBalance) -> Dict:
        """Generate the Equity section of the Balance Sheet."""
        equity_accounts = []

        for account in trial_balance.accounts:
            if account.category == AccountCategory.EQUITY:
                balance = abs(self._get_account_balance(account))
                equity_accounts.append({
                    'name': account.name,
                    'balance': balance
                })

        total_equity = sum(a['balance'] for a in equity_accounts)

        return {
            'equity_accounts': equity_accounts,
            'total_equity': total_equity
        }

    def _get_account_balance(self, account: Account) -> float:
        """Get the appropriate balance for an account."""
        if account.closing_balance != 0:
            return abs(account.closing_balance)
        elif account.balance != 0:
            return abs(account.balance)
        else:
            return account.debit - account.credit

    def format_for_display(self, balance_sheet: Dict) -> str:
        """
        Format the Balance Sheet for text display.

        Args:
            balance_sheet: Generated balance sheet dictionary

        Returns:
            Formatted string representation
        """
        lines = []
        lines.append("=" * 60)
        lines.append(f"BALANCE SHEET")
        lines.append(f"Company: {balance_sheet['company']}")
        lines.append(f"Period: {balance_sheet['period']}")
        lines.append("=" * 60)

        # Assets
        lines.append("\nASSETS")
        lines.append("-" * 60)

        lines.append("\nCurrent Assets:")
        for asset in balance_sheet['assets']['current_assets']:
            prefix = "  Less: " if asset['is_contra'] else "  "
            lines.append(f"{prefix}{asset['name']:<45} {asset['balance']:>12,.2f}")
        lines.append(f"  {'Total Current Assets':<45} {balance_sheet['assets']['total_current_assets']:>12,.2f}")

        lines.append("\nNon-Current Assets:")
        for asset in balance_sheet['assets']['non_current_assets']:
            prefix = "  Less: " if asset.get('is_contra') else "  "
            lines.append(f"{prefix}{asset['name']:<45} {asset['balance']:>12,.2f}")
        lines.append(f"  {'Total Non-Current Assets':<45} {balance_sheet['assets']['total_non_current_assets']:>12,.2f}")

        lines.append(f"\n{'TOTAL ASSETS':<47} {balance_sheet['totals']['total_assets']:>12,.2f}")

        # Liabilities
        lines.append("\n" + "=" * 60)
        lines.append("LIABILITIES AND EQUITY")
        lines.append("-" * 60)

        lines.append("\nCurrent Liabilities:")
        for liability in balance_sheet['liabilities']['current_liabilities']:
            lines.append(f"  {liability['name']:<45} {liability['balance']:>12,.2f}")
        lines.append(f"  {'Total Current Liabilities':<45} {balance_sheet['liabilities']['total_current_liabilities']:>12,.2f}")

        lines.append("\nNon-Current Liabilities:")
        for liability in balance_sheet['liabilities']['non_current_liabilities']:
            lines.append(f"  {liability['name']:<45} {liability['balance']:>12,.2f}")
        lines.append(f"  {'Total Non-Current Liabilities':<45} {balance_sheet['liabilities']['total_non_current_liabilities']:>12,.2f}")

        lines.append(f"\n{'TOTAL LIABILITIES':<47} {balance_sheet['totals']['total_liabilities']:>12,.2f}")

        # Equity
        lines.append("\nEquity:")
        for equity in balance_sheet['equity']['equity_accounts']:
            lines.append(f"  {equity['name']:<45} {equity['balance']:>12,.2f}")
        lines.append(f"  {'Total Equity':<45} {balance_sheet['equity']['total_equity']:>12,.2f}")

        lines.append(f"\n{'TOTAL LIABILITIES AND EQUITY':<47} {balance_sheet['totals']['total_liabilities_and_equity']:>12,.2f}")

        # Balance check
        lines.append("\n" + "=" * 60)
        if balance_sheet['totals']['is_balanced']:
            lines.append("Balance Sheet is BALANCED")
        else:
            difference = abs(balance_sheet['totals']['total_assets'] - balance_sheet['totals']['total_liabilities_and_equity'])
            lines.append(f"WARNING: Balance Sheet is NOT BALANCED (Difference: {difference:,.2f})")

        return "\n".join(lines)
