"""
Data models for financial accounts
"""
from dataclasses import dataclass, field
from typing import Optional
from enum import Enum


class AccountType(Enum):
    """Account type enumeration"""
    ASSET = "Asset"
    LIABILITY = "Liability"
    EQUITY = "Equity"
    REVENUE = "Revenue"
    EXPENSE = "Expense"


class AccountCategory(Enum):
    """Detailed account category enumeration"""
    CURRENT_ASSETS = "Current Assets"
    NON_CURRENT_ASSETS = "Non-Current Assets"
    CURRENT_LIABILITIES = "Current Liabilities"
    NON_CURRENT_LIABILITIES = "Non-Current Liabilities"
    EQUITY = "Equity"
    REVENUE = "Revenue"
    COST_OF_SALES = "Cost of Sales"
    OPERATING_EXPENSES = "Operating Expenses"
    OTHER_INCOME = "Other Income"
    OTHER_EXPENSES = "Other Expenses"
    TAX = "Tax Expense"


@dataclass
class Account:
    """Represents a single account from the trial balance"""
    name: str
    debit: float = 0.0
    credit: float = 0.0
    opening_balance: float = 0.0
    closing_balance: float = 0.0
    account_type: Optional[AccountType] = None
    category: Optional[AccountCategory] = None
    is_contra: bool = False

    @property
    def balance(self) -> float:
        """Calculate the net balance (debit - credit)"""
        return self.debit - self.credit

    @property
    def net_balance(self) -> float:
        """Get the absolute net balance considering account type"""
        if self.closing_balance != 0:
            return self.closing_balance
        return abs(self.balance)

    def __str__(self):
        return f"{self.name}: Dr {self.debit:.2f} | Cr {self.credit:.2f} | Balance {self.balance:.2f}"


@dataclass
class TrialBalance:
    """Represents a complete trial balance"""
    accounts: list = field(default_factory=list)
    company_name: str = ""
    period: str = ""
    currency: str = "SGD"

    @property
    def total_debits(self) -> float:
        """Calculate total debits"""
        return sum(acc.debit for acc in self.accounts)

    @property
    def total_credits(self) -> float:
        """Calculate total credits"""
        return sum(acc.credit for acc in self.accounts)

    @property
    def is_balanced(self) -> bool:
        """Check if trial balance is balanced"""
        return abs(self.total_debits - self.total_credits) < 0.01

    def get_accounts_by_type(self, account_type: AccountType) -> list:
        """Get all accounts of a specific type"""
        return [acc for acc in self.accounts if acc.account_type == account_type]

    def get_accounts_by_category(self, category: AccountCategory) -> list:
        """Get all accounts of a specific category"""
        return [acc for acc in self.accounts if acc.category == category]


@dataclass
class FinancialStatements:
    """Container for all generated financial statements"""
    balance_sheet: dict = field(default_factory=dict)
    income_statement: dict = field(default_factory=dict)
    cash_flow: dict = field(default_factory=dict)
    equity_statement: dict = field(default_factory=dict)
    summary: dict = field(default_factory=dict)
    validation_results: dict = field(default_factory=dict)
