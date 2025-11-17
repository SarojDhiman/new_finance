"""
AI-powered account classification system
Classifies accounts based on keywords, patterns, and financial rules
"""
import re
from typing import Tuple, Optional
from ..models.account import Account, AccountType, AccountCategory
from ..config import CLASSIFICATION_RULES


class AccountClassifier:
    """
    Intelligent account classifier that uses keyword matching,
    pattern recognition, and financial rules to classify accounts.
    """

    def __init__(self):
        self.classification_rules = CLASSIFICATION_RULES
        self.category_to_type = {
            AccountCategory.CURRENT_ASSETS: AccountType.ASSET,
            AccountCategory.NON_CURRENT_ASSETS: AccountType.ASSET,
            AccountCategory.CURRENT_LIABILITIES: AccountType.LIABILITY,
            AccountCategory.NON_CURRENT_LIABILITIES: AccountType.LIABILITY,
            AccountCategory.EQUITY: AccountType.EQUITY,
            AccountCategory.REVENUE: AccountType.REVENUE,
            AccountCategory.COST_OF_SALES: AccountType.EXPENSE,
            AccountCategory.OPERATING_EXPENSES: AccountType.EXPENSE,
            AccountCategory.OTHER_INCOME: AccountType.REVENUE,
            AccountCategory.OTHER_EXPENSES: AccountType.EXPENSE,
            AccountCategory.TAX: AccountType.EXPENSE,
        }

    def classify_account(self, account: Account) -> Account:
        """
        Classify an account based on its name and balance characteristics.

        Args:
            account: Account object to classify

        Returns:
            Account with updated type and category
        """
        account_name = account.name.lower().strip()

        # Check for contra accounts (accumulated depreciation)
        if 'accumulated' in account_name and ('depreciation' in account_name or 'dep' in account_name):
            account.category = AccountCategory.NON_CURRENT_ASSETS
            account.account_type = AccountType.ASSET
            account.is_contra = True
            return account

        # Try to match using classification rules
        category = self._match_category(account_name)

        if category:
            account.category = category
            account.account_type = self.category_to_type.get(category)
        else:
            # Use balance-based heuristics for unclassified accounts
            account.category, account.account_type = self._classify_by_balance(account)

        return account

    def _match_category(self, account_name: str) -> Optional[AccountCategory]:
        """
        Match account name against classification rules.

        Args:
            account_name: Lowercase account name

        Returns:
            AccountCategory or None
        """
        # Priority order for classification (more specific first)
        priority_order = [
            'TAX',
            'COST_OF_SALES',
            'REVENUE',
            'OTHER_INCOME',
            'OTHER_EXPENSES',
            'NON_CURRENT_LIABILITIES',
            'CURRENT_LIABILITIES',
            'NON_CURRENT_ASSETS',
            'CURRENT_ASSETS',
            'EQUITY',
            'OPERATING_EXPENSES',
        ]

        best_match = None
        best_score = 0

        for category_key in priority_order:
            keywords = self.classification_rules.get(category_key, [])
            score = self._calculate_match_score(account_name, keywords)

            if score > best_score:
                best_score = score
                best_match = category_key

        if best_match and best_score > 0:
            return AccountCategory[best_match]

        return None

    def _calculate_match_score(self, account_name: str, keywords: list) -> int:
        """
        Calculate how well an account name matches a set of keywords.

        Args:
            account_name: Account name to check
            keywords: List of keywords to match against

        Returns:
            Match score (higher is better)
        """
        score = 0

        for keyword in keywords:
            if keyword in account_name:
                # Exact phrase match gets higher score
                score += len(keyword) * 2

                # Bonus for matching at the start
                if account_name.startswith(keyword):
                    score += 10

        return score

    def _classify_by_balance(self, account: Account) -> Tuple[AccountCategory, AccountType]:
        """
        Classify account based on its balance characteristics (fallback method).

        Args:
            account: Account with balance information

        Returns:
            Tuple of (AccountCategory, AccountType)
        """
        # If closing balance has Dr suffix, it's likely an asset or expense
        if hasattr(account, 'closing_balance_str'):
            if 'Dr' in str(account.closing_balance_str):
                if account.debit > account.credit:
                    return AccountCategory.OPERATING_EXPENSES, AccountType.EXPENSE
                else:
                    return AccountCategory.CURRENT_ASSETS, AccountType.ASSET
            elif 'Cr' in str(account.closing_balance_str):
                if account.credit > 0:
                    return AccountCategory.CURRENT_LIABILITIES, AccountType.LIABILITY

        # Default based on debit/credit balance
        if account.debit > 0 and account.credit == 0:
            return AccountCategory.CURRENT_ASSETS, AccountType.ASSET
        elif account.credit > 0 and account.debit == 0:
            return AccountCategory.CURRENT_LIABILITIES, AccountType.LIABILITY
        else:
            return AccountCategory.OPERATING_EXPENSES, AccountType.EXPENSE

    def classify_all_accounts(self, accounts: list) -> list:
        """
        Classify a list of accounts.

        Args:
            accounts: List of Account objects

        Returns:
            List of classified Account objects
        """
        classified_accounts = []

        for account in accounts:
            classified_account = self.classify_account(account)
            classified_accounts.append(classified_account)

        return classified_accounts

    def get_classification_report(self, accounts: list) -> dict:
        """
        Generate a report of how accounts were classified.

        Args:
            accounts: List of classified Account objects

        Returns:
            Dictionary with classification statistics
        """
        report = {
            'total_accounts': len(accounts),
            'by_type': {},
            'by_category': {},
            'unclassified': []
        }

        for account in accounts:
            # Count by type
            if account.account_type:
                type_name = account.account_type.value
                if type_name not in report['by_type']:
                    report['by_type'][type_name] = []
                report['by_type'][type_name].append(account.name)
            else:
                report['unclassified'].append(account.name)

            # Count by category
            if account.category:
                cat_name = account.category.value
                if cat_name not in report['by_category']:
                    report['by_category'][cat_name] = []
                report['by_category'][cat_name].append(account.name)

        return report
