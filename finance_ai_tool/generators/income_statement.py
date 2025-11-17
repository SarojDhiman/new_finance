"""
Income Statement Generator
Generates a formatted Income Statement (Profit & Loss) from trial balance data
"""
from typing import Dict, List
from ..models.account import TrialBalance, Account, AccountType, AccountCategory


class IncomeStatementGenerator:
    """
    Generates an Income Statement from trial balance data.
    """

    def generate(self, trial_balance: TrialBalance) -> Dict:
        """
        Generate a complete Income Statement.

        Args:
            trial_balance: TrialBalance with classified accounts

        Returns:
            Dictionary containing Income Statement structure
        """
        income_statement = {
            'title': 'Income Statement (Profit & Loss)',
            'company': trial_balance.company_name,
            'period': trial_balance.period,
            'revenue': self._generate_revenue_section(trial_balance),
            'cost_of_sales': self._generate_cost_of_sales_section(trial_balance),
            'operating_expenses': self._generate_operating_expenses_section(trial_balance),
            'other_income': self._generate_other_income_section(trial_balance),
            'other_expenses': self._generate_other_expenses_section(trial_balance),
            'tax': self._generate_tax_section(trial_balance),
            'calculations': {}
        }

        # Calculate key metrics
        gross_profit = (
            income_statement['revenue']['total'] -
            income_statement['cost_of_sales']['total']
        )

        operating_income = (
            gross_profit -
            income_statement['operating_expenses']['total']
        )

        income_before_tax = (
            operating_income +
            income_statement['other_income']['total'] -
            income_statement['other_expenses']['total']
        )

        net_income = income_before_tax - income_statement['tax']['total']

        income_statement['calculations'] = {
            'gross_profit': gross_profit,
            'operating_income': operating_income,
            'income_before_tax': income_before_tax,
            'net_income': net_income,
            'gross_profit_margin': (gross_profit / income_statement['revenue']['total'] * 100) if income_statement['revenue']['total'] > 0 else 0,
            'operating_margin': (operating_income / income_statement['revenue']['total'] * 100) if income_statement['revenue']['total'] > 0 else 0,
            'net_profit_margin': (net_income / income_statement['revenue']['total'] * 100) if income_statement['revenue']['total'] > 0 else 0
        }

        return income_statement

    def _generate_revenue_section(self, trial_balance: TrialBalance) -> Dict:
        """Generate the Revenue section."""
        revenue_items = []

        for account in trial_balance.accounts:
            if account.category == AccountCategory.REVENUE:
                balance = self._get_account_balance(account)
                revenue_items.append({
                    'name': account.name,
                    'balance': balance
                })

        total = sum(item['balance'] for item in revenue_items)

        return {
            'items': revenue_items,
            'total': total
        }

    def _generate_cost_of_sales_section(self, trial_balance: TrialBalance) -> Dict:
        """Generate the Cost of Sales section."""
        cos_items = []

        for account in trial_balance.accounts:
            if account.category == AccountCategory.COST_OF_SALES:
                balance = self._get_account_balance(account)
                cos_items.append({
                    'name': account.name,
                    'balance': balance
                })

        total = sum(item['balance'] for item in cos_items)

        return {
            'items': cos_items,
            'total': total
        }

    def _generate_operating_expenses_section(self, trial_balance: TrialBalance) -> Dict:
        """Generate the Operating Expenses section."""
        expense_items = []

        for account in trial_balance.accounts:
            if account.category == AccountCategory.OPERATING_EXPENSES:
                balance = self._get_account_balance(account)
                expense_items.append({
                    'name': account.name,
                    'balance': balance
                })

        total = sum(item['balance'] for item in expense_items)

        return {
            'items': expense_items,
            'total': total
        }

    def _generate_other_income_section(self, trial_balance: TrialBalance) -> Dict:
        """Generate the Other Income section."""
        other_income_items = []

        for account in trial_balance.accounts:
            if account.category == AccountCategory.OTHER_INCOME:
                balance = self._get_account_balance(account)
                other_income_items.append({
                    'name': account.name,
                    'balance': balance
                })

        total = sum(item['balance'] for item in other_income_items)

        return {
            'items': other_income_items,
            'total': total
        }

    def _generate_other_expenses_section(self, trial_balance: TrialBalance) -> Dict:
        """Generate the Other Expenses section."""
        other_expense_items = []

        for account in trial_balance.accounts:
            if account.category == AccountCategory.OTHER_EXPENSES:
                balance = self._get_account_balance(account)
                other_expense_items.append({
                    'name': account.name,
                    'balance': balance
                })

        total = sum(item['balance'] for item in other_expense_items)

        return {
            'items': other_expense_items,
            'total': total
        }

    def _generate_tax_section(self, trial_balance: TrialBalance) -> Dict:
        """Generate the Tax Expense section."""
        tax_items = []

        for account in trial_balance.accounts:
            if account.category == AccountCategory.TAX:
                balance = self._get_account_balance(account)
                tax_items.append({
                    'name': account.name,
                    'balance': balance
                })

        total = sum(item['balance'] for item in tax_items)

        return {
            'items': tax_items,
            'total': total
        }

    def _get_account_balance(self, account: Account) -> float:
        """Get the appropriate balance for an account."""
        if account.closing_balance != 0:
            return abs(account.closing_balance)
        elif account.balance != 0:
            return abs(account.balance)
        else:
            return abs(account.debit - account.credit)

    def format_for_display(self, income_statement: Dict) -> str:
        """
        Format the Income Statement for text display.

        Args:
            income_statement: Generated income statement dictionary

        Returns:
            Formatted string representation
        """
        lines = []
        lines.append("=" * 60)
        lines.append("INCOME STATEMENT (PROFIT & LOSS)")
        lines.append(f"Company: {income_statement['company']}")
        lines.append(f"Period: {income_statement['period']}")
        lines.append("=" * 60)

        # Revenue
        lines.append("\nREVENUE")
        lines.append("-" * 60)
        for item in income_statement['revenue']['items']:
            lines.append(f"  {item['name']:<45} {item['balance']:>12,.2f}")
        lines.append(f"{'Total Revenue':<47} {income_statement['revenue']['total']:>12,.2f}")

        # Cost of Sales
        if income_statement['cost_of_sales']['total'] > 0:
            lines.append("\nCOST OF SALES")
            lines.append("-" * 60)
            for item in income_statement['cost_of_sales']['items']:
                lines.append(f"  {item['name']:<45} {item['balance']:>12,.2f}")
            lines.append(f"{'Total Cost of Sales':<47} ({income_statement['cost_of_sales']['total']:>11,.2f})")

        # Gross Profit
        lines.append(f"\n{'GROSS PROFIT':<47} {income_statement['calculations']['gross_profit']:>12,.2f}")

        # Operating Expenses
        lines.append("\nOPERATING EXPENSES")
        lines.append("-" * 60)
        for item in income_statement['operating_expenses']['items']:
            lines.append(f"  {item['name']:<45} {item['balance']:>12,.2f}")
        lines.append(f"{'Total Operating Expenses':<47} ({income_statement['operating_expenses']['total']:>11,.2f})")

        # Operating Income
        lines.append(f"\n{'OPERATING INCOME':<47} {income_statement['calculations']['operating_income']:>12,.2f}")

        # Other Income
        if income_statement['other_income']['total'] > 0:
            lines.append("\nOTHER INCOME")
            for item in income_statement['other_income']['items']:
                lines.append(f"  {item['name']:<45} {item['balance']:>12,.2f}")

        # Other Expenses
        if income_statement['other_expenses']['total'] > 0:
            lines.append("\nOTHER EXPENSES")
            for item in income_statement['other_expenses']['items']:
                lines.append(f"  {item['name']:<45} ({item['balance']:>11,.2f})")

        # Income Before Tax
        lines.append(f"\n{'INCOME BEFORE TAX':<47} {income_statement['calculations']['income_before_tax']:>12,.2f}")

        # Tax
        if income_statement['tax']['total'] > 0:
            lines.append(f"{'Less: Income Tax Expense':<47} ({income_statement['tax']['total']:>11,.2f})")

        # Net Income
        lines.append("=" * 60)
        lines.append(f"{'NET INCOME':<47} {income_statement['calculations']['net_income']:>12,.2f}")
        lines.append("=" * 60)

        # Margins
        lines.append("\nKEY RATIOS")
        lines.append(f"  Gross Profit Margin: {income_statement['calculations']['gross_profit_margin']:.2f}%")
        lines.append(f"  Operating Margin: {income_statement['calculations']['operating_margin']:.2f}%")
        lines.append(f"  Net Profit Margin: {income_statement['calculations']['net_profit_margin']:.2f}%")

        return "\n".join(lines)
