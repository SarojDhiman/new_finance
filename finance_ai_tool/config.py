"""
Configuration settings for Finance AI Tool
"""

# Account classification categories
ACCOUNT_CATEGORIES = {
    'CURRENT_ASSETS': 'Current Assets',
    'NON_CURRENT_ASSETS': 'Non-Current Assets',
    'CURRENT_LIABILITIES': 'Current Liabilities',
    'NON_CURRENT_LIABILITIES': 'Non-Current Liabilities',
    'EQUITY': 'Equity',
    'REVENUE': 'Revenue',
    'COST_OF_SALES': 'Cost of Sales',
    'OPERATING_EXPENSES': 'Operating Expenses',
    'OTHER_INCOME': 'Other Income',
    'OTHER_EXPENSES': 'Other Expenses',
    'TAX': 'Tax Expense',
}

# Keywords for account classification (AI-powered classification system)
CLASSIFICATION_RULES = {
    'CURRENT_ASSETS': [
        'cash', 'bank', 'receivable', 'debtor', 'inventory', 'stock', 'prepaid',
        'deposit', 'petty cash', 'advance', 'current asset', 'sundry debtor',
        'trade debtor', 'accounts receivable', 'short-term investment', 'marketable securities'
    ],
    'NON_CURRENT_ASSETS': [
        'equipment', 'furniture', 'vehicle', 'building', 'land', 'property',
        'plant', 'machinery', 'computer', 'fixed asset', 'intangible',
        'goodwill', 'patent', 'trademark', 'right of use', 'rou', 'software',
        'long-term investment', 'accumulated depreciation', 'accumulated dep'
    ],
    'CURRENT_LIABILITIES': [
        'payable', 'creditor', 'accrued', 'current liabilit', 'sundry creditor',
        'trade payable', 'accounts payable', 'short-term loan', 'overdraft',
        'tax payable', 'gst payable', 'vat payable', 'unearned revenue',
        'credit card', 'accrual'
    ],
    'NON_CURRENT_LIABILITIES': [
        'long-term loan', 'mortgage', 'bond', 'debenture', 'lease liability',
        'non-current liabilit', 'long term debt', 'bank loan'
    ],
    'EQUITY': [
        'capital', 'share', 'equity', 'retained earning', 'reserve', 'surplus',
        'drawing', 'dividend', 'owner', 'shareholder', 'common stock',
        'preferred stock', 'share application', 'accumulated profit'
    ],
    'REVENUE': [
        'revenue', 'sales', 'income from operation', 'service income',
        'fee income', 'commission income', 'interest income', 'rental income',
        'consultancy income', 'professional fee', 'advisory fee'
    ],
    'COST_OF_SALES': [
        'cost of sales', 'cost of goods', 'cogs', 'purchase', 'direct cost',
        'manufacturing cost', 'production cost'
    ],
    'OPERATING_EXPENSES': [
        'expense', 'salary', 'wage', 'rent', 'utility', 'insurance',
        'depreciation', 'amortization', 'marketing', 'advertising', 'travel',
        'entertainment', 'office', 'communication', 'telephone', 'internet',
        'maintenance', 'repair', 'professional fee', 'legal fee', 'audit fee',
        'consultancy', 'training', 'subscription', 'license fee', 'permit',
        'bank charge', 'foreign exchange', 'it expense', 'indirect expense'
    ],
    'OTHER_INCOME': [
        'gain on sale', 'interest income', 'dividend income', 'other income',
        'miscellaneous income', 'forex gain', 'foreign exchange gain'
    ],
    'OTHER_EXPENSES': [
        'loss on sale', 'interest expense', 'other expense', 'penalty',
        'fine', 'forex loss', 'foreign exchange loss', 'write-off', 'bad debt'
    ],
    'TAX': [
        'income tax', 'tax expense', 'corporate tax', 'deferred tax'
    ]
}

# Excel formatting settings
EXCEL_FORMATTING = {
    'header_color': '#2F5496',
    'subheader_color': '#5B9BD5',
    'total_color': '#D9E2F3',
    'font_name': 'Calibri',
    'title_font_size': 16,
    'header_font_size': 12,
    'body_font_size': 11,
    'currency_format': '#,##0.00',
    'percentage_format': '0.00%'
}

# Validation tolerances
VALIDATION_SETTINGS = {
    'balance_tolerance': 0.01,  # Allow small rounding differences
    'equation_tolerance': 0.01
}
