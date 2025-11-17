"""
Cash Flow Statement Generator
Generates a Cash Flow Statement using the indirect method
"""
from typing import Dict, List
from ..models.account import TrialBalance, Account, AccountType, AccountCategory


class CashFlowGenerator:
    """
    Generates a Cash Flow Statement from trial balance data.
    Uses the indirect method starting from net income.
    """

    def generate(self, trial_balance: TrialBalance, income_statement: Dict, balance_sheet: Dict) -> Dict:
        """
        Generate a Cash Flow Statement.

        Args:
            trial_balance: TrialBalance with classified accounts
            income_statement: Generated income statement
            balance_sheet: Generated balance sheet

        Returns:
            Dictionary containing Cash Flow Statement structure
        """
        cash_flow = {
            'title': 'Statement of Cash Flows',
            'company': trial_balance.company_name,
            'period': trial_balance.period,
            'operating_activities': self._generate_operating_section(trial_balance, income_statement),
            'investing_activities': self._generate_investing_section(trial_balance, balance_sheet),
            'financing_activities': self._generate_financing_section(trial_balance, balance_sheet),
            'summary': {}
        }

        # Calculate totals
        net_cash_operating = cash_flow['operating_activities']['total']
        net_cash_investing = cash_flow['investing_activities']['total']
        net_cash_financing = cash_flow['financing_activities']['total']
        net_increase = net_cash_operating + net_cash_investing + net_cash_financing

        # Get beginning and ending cash
        beginning_cash = self._get_beginning_cash(trial_balance)
        ending_cash = self._get_ending_cash(trial_balance)

        cash_flow['summary'] = {
            'net_cash_from_operating': net_cash_operating,
            'net_cash_from_investing': net_cash_investing,
            'net_cash_from_financing': net_cash_financing,
            'net_increase_in_cash': net_increase,
            'beginning_cash': beginning_cash,
            'ending_cash': ending_cash,
            'calculated_ending_cash': beginning_cash + net_increase
        }

        return cash_flow

    def _generate_operating_section(self, trial_balance: TrialBalance, income_statement: Dict) -> Dict:
        """
        Generate Cash Flow from Operating Activities section.
        Uses indirect method.
        """
        items = []

        # Start with Net Income
        net_income = income_statement['calculations']['net_income']
        items.append({
            'name': 'Net Income',
            'amount': net_income,
            'type': 'start'
        })

        # Add back non-cash expenses
        items.append({'name': 'Adjustments for non-cash items:', 'amount': None, 'type': 'header'})

        # Depreciation and amortization
        depreciation = self._get_depreciation_expense(trial_balance)
        if depreciation > 0:
            items.append({
                'name': 'Depreciation and Amortization',
                'amount': depreciation,
                'type': 'add'
            })

        # Changes in working capital
        items.append({'name': 'Changes in Working Capital:', 'amount': None, 'type': 'header'})

        # Estimate changes based on closing balances
        receivables_change = self._estimate_receivables_change(trial_balance)
        if receivables_change != 0:
            items.append({
                'name': 'Decrease/(Increase) in Receivables',
                'amount': -receivables_change,
                'type': 'adjustment'
            })

        payables_change = self._estimate_payables_change(trial_balance)
        if payables_change != 0:
            items.append({
                'name': 'Increase/(Decrease) in Payables',
                'amount': payables_change,
                'type': 'adjustment'
            })

        # Calculate total
        total = net_income + depreciation - receivables_change + payables_change

        return {
            'items': items,
            'total': total
        }

    def _generate_investing_section(self, trial_balance: TrialBalance, balance_sheet: Dict) -> Dict:
        """Generate Cash Flow from Investing Activities section."""
        items = []

        # Look for fixed asset purchases
        fixed_assets = balance_sheet['assets']['total_non_current_assets']

        if fixed_assets > 0:
            # Estimate as a portion of non-current assets
            estimated_purchases = fixed_assets * 0.1  # Conservative estimate
            items.append({
                'name': 'Purchase of Property, Plant & Equipment',
                'amount': -estimated_purchases,
                'type': 'outflow'
            })

        total = sum(item['amount'] for item in items if item.get('amount'))

        return {
            'items': items,
            'total': total
        }

    def _generate_financing_section(self, trial_balance: TrialBalance, balance_sheet: Dict) -> Dict:
        """Generate Cash Flow from Financing Activities section."""
        items = []

        # Look for equity changes
        equity_accounts = balance_sheet['equity']['equity_accounts']
        for equity in equity_accounts:
            if 'share application' in equity['name'].lower():
                items.append({
                    'name': f"Share Application Money - {equity['name']}",
                    'amount': equity['balance'],
                    'type': 'inflow'
                })

        # Look for capital contributions
        for account in trial_balance.accounts:
            if account.category == AccountCategory.EQUITY:
                if 'capital' in account.name.lower() and 'account' in account.name.lower():
                    # This might be a capital contribution
                    if account.credit > 0:
                        items.append({
                            'name': 'Capital Contributions',
                            'amount': account.credit,
                            'type': 'inflow'
                        })

        # Look for loan transactions
        for account in trial_balance.accounts:
            if account.category in [AccountCategory.CURRENT_LIABILITIES, AccountCategory.NON_CURRENT_LIABILITIES]:
                if 'loan' in account.name.lower():
                    balance = abs(account.balance) if account.balance != 0 else abs(account.closing_balance)
                    items.append({
                        'name': f"Proceeds from {account.name}",
                        'amount': balance,
                        'type': 'inflow'
                    })

        total = sum(item['amount'] for item in items if item.get('amount'))

        return {
            'items': items,
            'total': total
        }

    def _get_depreciation_expense(self, trial_balance: TrialBalance) -> float:
        """Get total depreciation expense."""
        depreciation = 0

        for account in trial_balance.accounts:
            name_lower = account.name.lower()
            if 'depreciation' in name_lower or 'amortization' in name_lower:
                if 'accumulated' not in name_lower:  # Not the contra account
                    depreciation += abs(account.balance) if account.balance != 0 else abs(account.closing_balance)

        return depreciation

    def _estimate_receivables_change(self, trial_balance: TrialBalance) -> float:
        """Estimate change in receivables (simplified)."""
        for account in trial_balance.accounts:
            if account.category == AccountCategory.CURRENT_ASSETS:
                if 'receivable' in account.name.lower() or 'debtor' in account.name.lower():
                    # Use a small percentage as estimate
                    return abs(account.closing_balance) * 0.1 if account.closing_balance else 0
        return 0

    def _estimate_payables_change(self, trial_balance: TrialBalance) -> float:
        """Estimate change in payables (simplified)."""
        for account in trial_balance.accounts:
            if account.category == AccountCategory.CURRENT_LIABILITIES:
                if 'payable' in account.name.lower() or 'creditor' in account.name.lower():
                    return abs(account.closing_balance) * 0.1 if account.closing_balance else 0
        return 0

    def _get_beginning_cash(self, trial_balance: TrialBalance) -> float:
        """Get beginning cash balance."""
        for account in trial_balance.accounts:
            if 'cash' in account.name.lower() or 'bank' in account.name.lower():
                return account.opening_balance if account.opening_balance else 0
        return 0

    def _get_ending_cash(self, trial_balance: TrialBalance) -> float:
        """Get ending cash balance."""
        total_cash = 0
        for account in trial_balance.accounts:
            if account.category == AccountCategory.CURRENT_ASSETS:
                name_lower = account.name.lower()
                if 'cash' in name_lower or 'bank' in name_lower:
                    total_cash += abs(account.closing_balance) if account.closing_balance else abs(account.balance)
        return total_cash

    def format_for_display(self, cash_flow: Dict) -> str:
        """
        Format the Cash Flow Statement for text display.

        Args:
            cash_flow: Generated cash flow statement dictionary

        Returns:
            Formatted string representation
        """
        lines = []
        lines.append("=" * 60)
        lines.append("STATEMENT OF CASH FLOWS")
        lines.append(f"Company: {cash_flow['company']}")
        lines.append(f"Period: {cash_flow['period']}")
        lines.append("=" * 60)

        # Operating Activities
        lines.append("\nCASH FLOWS FROM OPERATING ACTIVITIES")
        lines.append("-" * 60)
        for item in cash_flow['operating_activities']['items']:
            if item['type'] == 'header':
                lines.append(f"\n{item['name']}")
            elif item['amount'] is not None:
                lines.append(f"  {item['name']:<45} {item['amount']:>12,.2f}")
        lines.append(f"\n{'Net Cash from Operating Activities':<47} {cash_flow['operating_activities']['total']:>12,.2f}")

        # Investing Activities
        lines.append("\nCASH FLOWS FROM INVESTING ACTIVITIES")
        lines.append("-" * 60)
        for item in cash_flow['investing_activities']['items']:
            if item.get('amount') is not None:
                lines.append(f"  {item['name']:<45} {item['amount']:>12,.2f}")
        lines.append(f"{'Net Cash from Investing Activities':<47} {cash_flow['investing_activities']['total']:>12,.2f}")

        # Financing Activities
        lines.append("\nCASH FLOWS FROM FINANCING ACTIVITIES")
        lines.append("-" * 60)
        for item in cash_flow['financing_activities']['items']:
            if item.get('amount') is not None:
                lines.append(f"  {item['name']:<45} {item['amount']:>12,.2f}")
        lines.append(f"{'Net Cash from Financing Activities':<47} {cash_flow['financing_activities']['total']:>12,.2f}")

        # Summary
        lines.append("\n" + "=" * 60)
        lines.append(f"{'Net Increase/(Decrease) in Cash':<47} {cash_flow['summary']['net_increase_in_cash']:>12,.2f}")
        lines.append(f"{'Beginning Cash Balance':<47} {cash_flow['summary']['beginning_cash']:>12,.2f}")
        lines.append(f"{'Ending Cash Balance':<47} {cash_flow['summary']['ending_cash']:>12,.2f}")

        return "\n".join(lines)
