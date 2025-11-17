"""
Financial Equation Validator
Validates fundamental accounting equations and financial consistency
"""
from typing import Dict, List, Tuple
from ..models.account import TrialBalance, Account, AccountType, AccountCategory
from ..config import VALIDATION_SETTINGS


class EquationValidator:
    """
    Validates financial equations and ensures data consistency.
    """

    def __init__(self):
        self.tolerance = VALIDATION_SETTINGS['balance_tolerance']
        self.validation_results = {}

    def validate_all(self, trial_balance: TrialBalance) -> Dict:
        """
        Perform all validation checks on the trial balance.

        Args:
            trial_balance: TrialBalance object with classified accounts

        Returns:
            Dictionary containing all validation results
        """
        self.validation_results = {
            'is_valid': True,
            'checks': {},
            'warnings': [],
            'errors': [],
            'summary': {}
        }

        # Run all validation checks
        self._check_trial_balance_equation(trial_balance)
        self._check_accounting_equation(trial_balance)
        self._check_income_statement_equation(trial_balance)
        self._check_debit_credit_rules(trial_balance)
        self._check_missing_classifications(trial_balance)
        self._calculate_summary_metrics(trial_balance)

        # Determine overall validity
        self.validation_results['is_valid'] = len(self.validation_results['errors']) == 0

        return self.validation_results

    def _check_trial_balance_equation(self, trial_balance: TrialBalance) -> None:
        """
        Validate: Total Debits = Total Credits
        """
        total_debits = trial_balance.total_debits
        total_credits = trial_balance.total_credits
        difference = abs(total_debits - total_credits)

        is_balanced = difference <= self.tolerance

        self.validation_results['checks']['trial_balance_equation'] = {
            'name': 'Trial Balance Equation (Debits = Credits)',
            'passed': is_balanced,
            'total_debits': total_debits,
            'total_credits': total_credits,
            'difference': difference,
            'message': f"Total Debits: {total_debits:,.2f} | Total Credits: {total_credits:,.2f} | Difference: {difference:,.2f}"
        }

        if not is_balanced:
            self.validation_results['errors'].append(
                f"Trial balance is not balanced. Difference: {difference:,.2f}"
            )

    def _check_accounting_equation(self, trial_balance: TrialBalance) -> None:
        """
        Validate: Assets = Liabilities + Equity
        """
        # Calculate totals by account type
        assets = 0
        liabilities = 0
        equity = 0

        for account in trial_balance.accounts:
            if account.account_type == AccountType.ASSET:
                if account.is_contra:
                    assets -= abs(account.balance)
                else:
                    assets += account.balance if account.balance > 0 else abs(account.closing_balance)

            elif account.account_type == AccountType.LIABILITY:
                liabilities += abs(account.balance) if account.balance != 0 else abs(account.closing_balance)

            elif account.account_type == AccountType.EQUITY:
                equity += abs(account.balance) if account.balance != 0 else abs(account.closing_balance)

        # Note: In a full system, net income would be added to equity
        difference = abs(assets - (liabilities + equity))
        is_balanced = difference <= self.tolerance * 100  # More lenient for this check

        self.validation_results['checks']['accounting_equation'] = {
            'name': 'Accounting Equation (Assets = Liabilities + Equity)',
            'passed': is_balanced,
            'assets': assets,
            'liabilities': liabilities,
            'equity': equity,
            'difference': difference,
            'message': f"Assets: {assets:,.2f} | Liabilities: {liabilities:,.2f} | Equity: {equity:,.2f} | Difference: {difference:,.2f}",
            'note': 'Difference may be due to unclassified accounts or net income not yet transferred to equity'
        }

        if not is_balanced and difference > 1000:
            self.validation_results['warnings'].append(
                f"Accounting equation imbalance detected. Consider reviewing account classifications."
            )

    def _check_income_statement_equation(self, trial_balance: TrialBalance) -> None:
        """
        Validate Income Statement: Net Income = Revenue - Expenses
        """
        revenue = 0
        expenses = 0

        for account in trial_balance.accounts:
            if account.account_type == AccountType.REVENUE:
                revenue += abs(account.balance) if account.balance != 0 else abs(account.closing_balance)

            elif account.account_type == AccountType.EXPENSE:
                expenses += abs(account.balance) if account.balance != 0 else abs(account.closing_balance)

        net_income = revenue - expenses

        self.validation_results['checks']['income_statement_equation'] = {
            'name': 'Income Statement Equation',
            'passed': True,  # This is always "valid" as it's a calculation
            'revenue': revenue,
            'expenses': expenses,
            'net_income': net_income,
            'message': f"Revenue: {revenue:,.2f} | Expenses: {expenses:,.2f} | Net Income: {net_income:,.2f}"
        }

        if net_income < 0:
            self.validation_results['warnings'].append(
                f"Net Loss detected: {abs(net_income):,.2f}"
            )

    def _check_debit_credit_rules(self, trial_balance: TrialBalance) -> None:
        """
        Check if accounts follow normal debit/credit conventions.
        """
        violations = []

        for account in trial_balance.accounts:
            if account.account_type == AccountType.ASSET:
                # Assets normally have debit balances
                if account.credit > 0 and account.debit == 0 and not account.is_contra:
                    violations.append(f"{account.name} (Asset with credit balance)")

            elif account.account_type == AccountType.LIABILITY:
                # Liabilities normally have credit balances
                if account.debit > 0 and account.credit == 0:
                    violations.append(f"{account.name} (Liability with debit balance)")

            elif account.account_type == AccountType.REVENUE:
                # Revenue normally has credit balances
                if account.debit > 0 and account.credit == 0:
                    violations.append(f"{account.name} (Revenue with debit balance)")

            elif account.account_type == AccountType.EXPENSE:
                # Expenses normally have debit balances
                if account.credit > 0 and account.debit == 0:
                    violations.append(f"{account.name} (Expense with credit balance)")

        self.validation_results['checks']['debit_credit_rules'] = {
            'name': 'Debit/Credit Convention Rules',
            'passed': len(violations) == 0,
            'violations': violations,
            'message': f"Found {len(violations)} potential violations of normal debit/credit rules"
        }

        if violations:
            self.validation_results['warnings'].append(
                f"Some accounts may have unusual debit/credit patterns: {', '.join(violations[:5])}"
            )

    def _check_missing_classifications(self, trial_balance: TrialBalance) -> None:
        """
        Check for accounts that could not be classified.
        """
        unclassified = []

        for account in trial_balance.accounts:
            if account.account_type is None or account.category is None:
                unclassified.append(account.name)

        self.validation_results['checks']['classification_completeness'] = {
            'name': 'Account Classification Completeness',
            'passed': len(unclassified) == 0,
            'unclassified_count': len(unclassified),
            'unclassified_accounts': unclassified,
            'message': f"{len(unclassified)} accounts could not be automatically classified"
        }

        if unclassified:
            self.validation_results['warnings'].append(
                f"Some accounts may need manual classification review: {', '.join(unclassified[:5])}"
            )

    def _calculate_summary_metrics(self, trial_balance: TrialBalance) -> None:
        """
        Calculate key financial metrics.
        """
        # Initialize totals
        totals = {
            'current_assets': 0,
            'non_current_assets': 0,
            'current_liabilities': 0,
            'non_current_liabilities': 0,
            'equity': 0,
            'revenue': 0,
            'expenses': 0
        }

        for account in trial_balance.accounts:
            balance = abs(account.balance) if account.balance != 0 else abs(account.closing_balance)

            if account.category == AccountCategory.CURRENT_ASSETS:
                if account.is_contra:
                    totals['current_assets'] -= balance
                else:
                    totals['current_assets'] += balance

            elif account.category == AccountCategory.NON_CURRENT_ASSETS:
                if account.is_contra:
                    totals['non_current_assets'] -= balance
                else:
                    totals['non_current_assets'] += balance

            elif account.category == AccountCategory.CURRENT_LIABILITIES:
                totals['current_liabilities'] += balance

            elif account.category == AccountCategory.NON_CURRENT_LIABILITIES:
                totals['non_current_liabilities'] += balance

            elif account.category == AccountCategory.EQUITY:
                totals['equity'] += balance

            elif account.account_type == AccountType.REVENUE:
                totals['revenue'] += balance

            elif account.account_type == AccountType.EXPENSE:
                totals['expenses'] += balance

        # Calculate ratios
        total_assets = totals['current_assets'] + totals['non_current_assets']
        total_liabilities = totals['current_liabilities'] + totals['non_current_liabilities']

        metrics = {
            'total_assets': total_assets,
            'total_liabilities': total_liabilities,
            'total_equity': totals['equity'],
            'net_income': totals['revenue'] - totals['expenses'],
            'current_ratio': totals['current_assets'] / totals['current_liabilities'] if totals['current_liabilities'] > 0 else 0,
            'debt_to_equity': total_liabilities / totals['equity'] if totals['equity'] > 0 else 0,
            'gross_profit_margin': ((totals['revenue'] - totals['expenses']) / totals['revenue'] * 100) if totals['revenue'] > 0 else 0
        }

        self.validation_results['summary'] = metrics
