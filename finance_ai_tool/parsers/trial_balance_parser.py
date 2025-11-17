"""
Trial Balance Parser
Parses various formats of trial balance Excel files
"""
import re
import pandas as pd
import openpyxl
from typing import Optional, List, Tuple
from ..models.account import Account, TrialBalance


class TrialBalanceParser:
    """
    Parser for trial balance Excel files.
    Supports multiple formats and auto-detection.
    """

    def __init__(self):
        self.supported_formats = ['simple', 'detailed', 'auto']

    def parse(self, file_path: str, format_type: str = 'auto') -> TrialBalance:
        """
        Parse a trial balance Excel file.

        Args:
            file_path: Path to the Excel file
            format_type: 'simple', 'detailed', or 'auto'

        Returns:
            TrialBalance object with parsed accounts
        """
        if format_type == 'auto':
            format_type = self._detect_format(file_path)

        if format_type == 'simple':
            return self._parse_simple_format(file_path)
        elif format_type == 'detailed':
            return self._parse_detailed_format(file_path)
        else:
            raise ValueError(f"Unsupported format: {format_type}")

    def _detect_format(self, file_path: str) -> str:
        """
        Auto-detect the format of the trial balance file.

        Args:
            file_path: Path to the Excel file

        Returns:
            Format type string
        """
        try:
            wb = openpyxl.load_workbook(file_path, data_only=True)
            sheet = wb.active

            # Check first few rows for format indicators
            header_row = None
            for i in range(1, min(10, sheet.max_row + 1)):
                row_values = [cell.value for cell in sheet[i]]
                row_text = ' '.join(str(v) for v in row_values if v)

                # Check for opening/closing balance columns (detailed format)
                if 'opening' in row_text.lower() or 'closing' in row_text.lower():
                    return 'detailed'

                # Check for simple debit/credit headers
                if 'debit' in row_text.lower() and 'credit' in row_text.lower():
                    header_row = i
                    # Check if there are additional columns for opening/closing
                    if sheet.max_column > 4:
                        return 'detailed'
                    else:
                        return 'simple'

            return 'simple'  # Default to simple format

        except Exception as e:
            print(f"Warning: Could not auto-detect format: {e}")
            return 'simple'

    def _parse_simple_format(self, file_path: str) -> TrialBalance:
        """
        Parse simple trial balance format with columns: Account, Debit, Credit

        Args:
            file_path: Path to Excel file

        Returns:
            TrialBalance object
        """
        wb = openpyxl.load_workbook(file_path, data_only=True)
        sheet = wb.active

        trial_balance = TrialBalance()
        accounts = []

        # Find header row
        header_row = self._find_header_row(sheet)
        col_mapping = self._get_column_mapping(sheet, header_row)

        # Extract company name and period from top rows
        trial_balance.company_name, trial_balance.period = self._extract_metadata(sheet, header_row)

        # Parse accounts
        for row_num in range(header_row + 1, sheet.max_row + 1):
            row_data = {}
            for col_num in range(1, sheet.max_column + 1):
                cell_value = sheet.cell(row=row_num, column=col_num).value
                row_data[col_num] = cell_value

            # Extract account data
            account_name = row_data.get(col_mapping.get('account', 1))

            if not account_name or str(account_name).strip() == '':
                continue

            # Skip total/summary rows
            if self._is_summary_row(str(account_name)):
                continue

            debit = self._parse_number(row_data.get(col_mapping.get('debit', 2), 0))
            credit = self._parse_number(row_data.get(col_mapping.get('credit', 3), 0))

            account = Account(
                name=str(account_name).strip(),
                debit=debit,
                credit=credit
            )
            accounts.append(account)

        trial_balance.accounts = accounts
        return trial_balance

    def _parse_detailed_format(self, file_path: str) -> TrialBalance:
        """
        Parse detailed trial balance format with opening/closing balances.

        Args:
            file_path: Path to Excel file

        Returns:
            TrialBalance object
        """
        wb = openpyxl.load_workbook(file_path, data_only=True)
        sheet = wb.active

        trial_balance = TrialBalance()
        accounts = []

        # Find header row
        header_row = self._find_header_row(sheet)

        # Extract company name and period from top rows
        trial_balance.company_name, trial_balance.period = self._extract_metadata(sheet, header_row)

        # Get column indices
        col_indices = self._get_detailed_columns(sheet, header_row)

        # Parse accounts
        for row_num in range(header_row + 2, sheet.max_row + 1):  # +2 to skip sub-headers
            account_name = sheet.cell(row=row_num, column=col_indices['account']).value

            if not account_name or str(account_name).strip() == '':
                continue

            # Skip total/summary rows
            if self._is_summary_row(str(account_name)):
                continue

            # Parse values
            debit = self._parse_number(sheet.cell(row=row_num, column=col_indices.get('debit', 3)).value)
            credit = self._parse_number(sheet.cell(row=row_num, column=col_indices.get('credit', 4)).value)
            closing_balance = self._parse_balance_value(
                sheet.cell(row=row_num, column=col_indices.get('closing', 5)).value
            )

            account = Account(
                name=str(account_name).strip().replace('\xa0', ' '),
                debit=debit,
                credit=credit,
                closing_balance=closing_balance[0]
            )
            # Store the balance string for classification hints
            account.closing_balance_str = str(closing_balance[1]) if closing_balance[1] else ''

            accounts.append(account)

        trial_balance.accounts = accounts
        return trial_balance

    def _find_header_row(self, sheet) -> int:
        """Find the row containing column headers."""
        for i in range(1, min(15, sheet.max_row + 1)):
            row_values = [str(cell.value).lower() if cell.value else '' for cell in sheet[i]]
            row_text = ' '.join(row_values)

            if 'debit' in row_text and 'credit' in row_text:
                return i

        return 3  # Default fallback

    def _get_column_mapping(self, sheet, header_row: int) -> dict:
        """Get mapping of column names to column indices."""
        mapping = {}

        for col_num in range(1, sheet.max_column + 1):
            cell_value = sheet.cell(row=header_row, column=col_num).value
            if cell_value:
                cell_text = str(cell_value).lower().strip()
                if 'debit' in cell_text:
                    mapping['debit'] = col_num
                elif 'credit' in cell_text:
                    mapping['credit'] = col_num

        # Account name is usually first column
        mapping['account'] = 1

        return mapping

    def _get_detailed_columns(self, sheet, header_row: int) -> dict:
        """Get column indices for detailed format."""
        col_indices = {'account': 1}

        for col_num in range(1, sheet.max_column + 1):
            # Check header row and possibly sub-header row
            header_value = sheet.cell(row=header_row, column=col_num).value
            sub_header_value = sheet.cell(row=header_row + 1, column=col_num).value

            cell_text = ''
            if header_value:
                cell_text = str(header_value).lower()
            if sub_header_value:
                cell_text += ' ' + str(sub_header_value).lower()

            if 'debit' in cell_text:
                col_indices['debit'] = col_num
            elif 'credit' in cell_text:
                col_indices['credit'] = col_num
            elif 'closing' in cell_text or 'balance' in cell_text:
                col_indices['closing'] = col_num
            elif 'opening' in cell_text:
                col_indices['opening'] = col_num

        # Set defaults if not found
        col_indices.setdefault('debit', 3)
        col_indices.setdefault('credit', 4)
        col_indices.setdefault('closing', 5)

        return col_indices

    def _extract_metadata(self, sheet, header_row: int) -> Tuple[str, str]:
        """Extract company name and period from the top of the sheet."""
        company_name = ""
        period = ""

        for i in range(1, header_row):
            cell_value = sheet.cell(row=i, column=1).value
            if cell_value:
                text = str(cell_value)

                # Check for date/period information
                if any(keyword in text.lower() for keyword in ['trial balance', 'as of', 'to', 'jan', 'feb', 'mar', 'apr', 'may', 'jun', 'jul', 'aug', 'sep', 'oct', 'nov', 'dec']):
                    if 'trial balance' in text.lower():
                        period_match = re.search(r'\d{1,2}[-/]\w+[-/]\d{2,4}.*\d{1,2}[-/]\w+[-/]\d{2,4}', text)
                        if period_match:
                            period = period_match.group()
                        else:
                            period = text
                    else:
                        period = text
                elif not company_name and len(text) > 5:
                    company_name = text.split('\n')[0].strip()

        return company_name, period

    def _parse_number(self, value) -> float:
        """Parse a number from various formats."""
        if value is None:
            return 0.0

        if isinstance(value, (int, float)):
            return float(value)

        # Handle string formats
        text = str(value).strip()

        # Remove currency symbols and spaces
        text = text.replace('\xa0', '').replace(' ', '')

        # Remove 'Dr' or 'Cr' suffixes
        text = re.sub(r'\s*(Dr|Cr)\s*$', '', text, flags=re.IGNORECASE)

        # Remove commas
        text = text.replace(',', '')

        try:
            return float(text)
        except ValueError:
            return 0.0

    def _parse_balance_value(self, value) -> Tuple[float, str]:
        """
        Parse a balance value that may include Dr/Cr suffix.

        Returns:
            Tuple of (numeric_value, original_string)
        """
        if value is None:
            return 0.0, ''

        original = str(value)
        text = original.strip().replace('\xa0', ' ')

        # Determine if debit or credit
        is_credit = 'Cr' in text
        is_debit = 'Dr' in text

        # Extract numeric value
        numeric_value = self._parse_number(text)

        # If credit balance, make it negative for internal consistency
        if is_credit and numeric_value > 0:
            numeric_value = -numeric_value

        return numeric_value, original

    def _is_summary_row(self, text: str) -> bool:
        """Check if a row is a summary/total row."""
        summary_keywords = [
            'total', 'grand total', 'sub total', 'subtotal',
            'balance c/d', 'balance b/d', 'net', 'difference'
        ]

        text_lower = text.lower().strip()
        return any(keyword in text_lower for keyword in summary_keywords)
