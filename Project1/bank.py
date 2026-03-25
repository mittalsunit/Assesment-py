from __future__ import annotations

import uuid
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Dict, List, Optional


class AccountType(str, Enum):
    CHECKING = "CHECKING"
    SAVINGS = "SAVINGS"


class TransactionType(str, Enum):
    DEPOSIT = "DEPOSIT"
    WITHDRAWAL = "WITHDRAWAL"
    TRANSFER = "TRANSFER"


class TransactionStatus(str, Enum):
    SUCCESS = "SUCCESS"
    FAILED = "FAILED"


@dataclass
class Transaction:
    transaction_id: str
    timestamp: datetime
    type: TransactionType
    amount: float
    balance_before: float
    balance_after: float
    status: TransactionStatus
    reason: Optional[str] = None
    from_account: Optional[str] = None
    to_account: Optional[str] = None


@dataclass
class Account:
    account_number: str
    customer_name: str
    account_type: AccountType
    balance: float = 0.0
    transaction_history: List[Transaction] = field(default_factory=list)
    monthly_transaction_count: int = 0
    monthly_withdrawal_count: int = 0  # used for savings accounts

    CHECKING_FREE_TRANSACTIONS: int = 10
    CHECKING_TRANSACTION_FEE: float = 2.50
    SAVINGS_MIN_BALANCE: float = 100.0
    SAVINGS_MONTHLY_INTEREST_RATE: float = 0.02  # 2% monthly
    SAVINGS_MAX_WITHDRAWALS: int = 5

    def _record_transaction(
        self,
        t_type: TransactionType,
        amount: float,
        status: TransactionStatus,
        balance_before: float,
        balance_after: float,
        reason: Optional[str] = None,
        from_account: Optional[str] = None,
        to_account: Optional[str] = None,
    ) -> Transaction:
        tx = Transaction(
            transaction_id=str(uuid.uuid4()),
            timestamp=datetime.utcnow(),
            type=t_type,
            amount=round(amount, 2),
            balance_before=round(balance_before, 2),
            balance_after=round(balance_after, 2),
            status=status,
            reason=reason,
            from_account=from_account,
            to_account=to_account,
        )
        self.transaction_history.append(tx)
        return tx

    def _can_apply_checking_fee(self) -> bool:
        return self.account_type == AccountType.CHECKING and self.monthly_transaction_count >= self.CHECKING_FREE_TRANSACTIONS

    def _apply_checking_fee_if_needed(self) -> Optional[Transaction]:
        """
        Apply per-transaction fee for checking accounts after free quota.
        Returns the fee transaction if applied, otherwise None.
        """
        fee_tx = None
        if self._can_apply_checking_fee():
            fee_amount = self.CHECKING_TRANSACTION_FEE
            balance_before = self.balance
            # Only apply fee if it will not send balance negative
            if balance_before - fee_amount < 0:
                # Record failed fee attempt
                self._record_transaction(
                    t_type=TransactionType.WITHDRAWAL,
                    amount=fee_amount,
                    status=TransactionStatus.FAILED,
                    balance_before=balance_before,
                    balance_after=balance_before,
                    reason="Insufficient funds for checking transaction fee",
                )
            else:
                self.balance -= fee_amount
                fee_tx = self._record_transaction(
                    t_type=TransactionType.WITHDRAWAL,
                    amount=fee_amount,
                    status=TransactionStatus.SUCCESS,
                    balance_before=balance_before,
                    balance_after=self.balance,
                    reason="Checking account transaction fee",
                )
        return fee_tx

    def deposit(self, amount: float) -> List[Transaction]:
        transactions: List[Transaction] = []
        balance_before = self.balance

        if amount <= 0:
            tx = self._record_transaction(
                t_type=TransactionType.DEPOSIT,
                amount=amount,
                status=TransactionStatus.FAILED,
                balance_before=balance_before,
                balance_after=balance_before,
                reason="Deposit amount must be positive",
            )
            transactions.append(tx)
            return transactions

        self.balance += amount
        self.monthly_transaction_count += 1
        tx = self._record_transaction(
            t_type=TransactionType.DEPOSIT,
            amount=amount,
            status=TransactionStatus.SUCCESS,
            balance_before=balance_before,
            balance_after=self.balance,
        )
        transactions.append(tx)

        fee_tx = self._apply_checking_fee_if_needed()
        if fee_tx:
            transactions.append(fee_tx)

        return transactions

    def can_withdraw(self, amount: float) -> (bool, str):
        if amount <= 0:
            return False, "Withdrawal amount must be positive"

        # Savings rules
        if self.account_type == AccountType.SAVINGS:
            if self.monthly_withdrawal_count >= self.SAVINGS_MAX_WITHDRAWALS:
                return False, "Savings account withdrawal limit reached for this month"
            if self.balance - amount < self.SAVINGS_MIN_BALANCE:
                return False, "Savings account must maintain minimum balance of $100"

        # General rule: no negative balances
        if self.balance - amount < 0:
            return False, "Insufficient funds"

        return True, ""

    def withdraw(self, amount: float) -> List[Transaction]:
        transactions: List[Transaction] = []
        balance_before = self.balance

        can_withdraw, reason = self.can_withdraw(amount)
        if not can_withdraw:
            tx = self._record_transaction(
                t_type=TransactionType.WITHDRAWAL,
                amount=amount,
                status=TransactionStatus.FAILED,
                balance_before=balance_before,
                balance_after=balance_before,
                reason=reason,
            )
            transactions.append(tx)
            return transactions

        # Perform withdrawal
        self.balance -= amount
        self.monthly_transaction_count += 1
        if self.account_type == AccountType.SAVINGS:
            self.monthly_withdrawal_count += 1
        tx = self._record_transaction(
            t_type=TransactionType.WITHDRAWAL,
            amount=amount,
            status=TransactionStatus.SUCCESS,
            balance_before=balance_before,
            balance_after=self.balance,
        )
        transactions.append(tx)

        fee_tx = self._apply_checking_fee_if_needed()
        if fee_tx:
            transactions.append(fee_tx)

        return transactions

    def apply_monthly_interest_and_reset_counters(self) -> Optional[Transaction]:
        """
        Apply monthly interest for savings accounts (if balance >= min),
        then reset monthly counters for a new month.
        """
        interest_tx: Optional[Transaction] = None
        if self.account_type == AccountType.SAVINGS and self.balance >= self.SAVINGS_MIN_BALANCE:
            interest = self.balance * self.SAVINGS_MONTHLY_INTEREST_RATE
            balance_before = self.balance
            self.balance += interest
            interest_tx = self._record_transaction(
                t_type=TransactionType.DEPOSIT,
                amount=interest,
                status=TransactionStatus.SUCCESS,
                balance_before=balance_before,
                balance_after=self.balance,
                reason="Monthly interest",
            )

        # Reset monthly counters
        self.monthly_transaction_count = 0
        self.monthly_withdrawal_count = 0
        return interest_tx


class Bank:
    def __init__(self) -> None:
        self.accounts: Dict[str, Account] = {}

    def _generate_account_number(self) -> str:
        # Simple, deterministic account number generator: 10-digit string
        base = 1000000000 + len(self.accounts) + 1
        return str(base)

    def open_account(self, customer_name: str, account_type: AccountType, initial_deposit: float) -> Account:
        if initial_deposit < 0:
            raise ValueError("Initial deposit cannot be negative")

        if account_type == AccountType.SAVINGS and initial_deposit < Account.SAVINGS_MIN_BALANCE:
            raise ValueError(f"Savings accounts require a minimum initial deposit of ${Account.SAVINGS_MIN_BALANCE}")

        account_number = self._generate_account_number()
        account = Account(
            account_number=account_number,
            customer_name=customer_name,
            account_type=account_type,
            balance=0.0,
        )

        self.accounts[account_number] = account

        # Perform initial deposit through standard flow (so it is recorded)
        account.deposit(initial_deposit)
        return account

    def _get_account(self, account_number: str) -> Account:
        if account_number not in self.accounts:
            raise ValueError(f"Account {account_number} does not exist")
        return self.accounts[account_number]

    def close_account(self, account_number: str) -> None:
        account = self._get_account(account_number)
        if abs(account.balance) > 1e-6:
            raise ValueError("Account can only be closed if balance is zero")
        del self.accounts[account_number]

    def deposit(self, account_number: str, amount: float) -> List[Transaction]:
        account = self._get_account(account_number)
        return account.deposit(amount)

    def withdraw(self, account_number: str, amount: float) -> List[Transaction]:
        account = self._get_account(account_number)
        return account.withdraw(amount)

    def transfer(self, from_account_number: str, to_account_number: str, amount: float) -> List[Transaction]:
        from_account = self._get_account(from_account_number)
        to_account = self._get_account(to_account_number)

        if amount <= 0:
            # Record failed transfer on both accounts
            now = datetime.utcnow()
            results: List[Transaction] = []
            for acc, label in [(from_account, "from"), (to_account, "to")]:
                tx = acc._record_transaction(
                    t_type=TransactionType.TRANSFER,
                    amount=amount,
                    status=TransactionStatus.FAILED,
                    balance_before=acc.balance,
                    balance_after=acc.balance,
                    reason="Transfer amount must be positive",
                    from_account=from_account_number,
                    to_account=to_account_number,
                )
                tx.timestamp = now
                results.append(tx)
            return results

        # Check withdrawal rules on source account
        can_withdraw, reason = from_account.can_withdraw(amount)
        if not can_withdraw:
            # Record failure on both accounts
            now = datetime.utcnow()
            results: List[Transaction] = []
            for acc in (from_account, to_account):
                tx = acc._record_transaction(
                    t_type=TransactionType.TRANSFER,
                    amount=amount,
                    status=TransactionStatus.FAILED,
                    balance_before=acc.balance,
                    balance_after=acc.balance,
                    reason=reason,
                    from_account=from_account_number,
                    to_account=to_account_number,
                )
                tx.timestamp = now
                results.append(tx)
            return results

        # Perform transfer atomically (in memory here)
        transactions: List[Transaction] = []

        # From account withdrawal
        from_balance_before = from_account.balance
        from_account.balance -= amount
        from_account.monthly_transaction_count += 1
        if from_account.account_type == AccountType.SAVINGS:
            from_account.monthly_withdrawal_count += 1
        from_tx = from_account._record_transaction(
            t_type=TransactionType.TRANSFER,
            amount=amount,
            status=TransactionStatus.SUCCESS,
            balance_before=from_balance_before,
            balance_after=from_account.balance,
            from_account=from_account_number,
            to_account=to_account_number,
        )
        transactions.append(from_tx)

        # To account deposit
        to_balance_before = to_account.balance
        to_account.balance += amount
        to_account.monthly_transaction_count += 1
        to_tx = to_account._record_transaction(
            t_type=TransactionType.TRANSFER,
            amount=amount,
            status=TransactionStatus.SUCCESS,
            balance_before=to_balance_before,
            balance_after=to_account.balance,
            from_account=from_account_number,
            to_account=to_account_number,
        )
        transactions.append(to_tx)

        # Apply checking fees if needed (each side separately)
        fee_tx_from = from_account._apply_checking_fee_if_needed()
        fee_tx_to = to_account._apply_checking_fee_if_needed()
        if fee_tx_from:
            transactions.append(fee_tx_from)
        if fee_tx_to:
            transactions.append(fee_tx_to)

        return transactions

    def get_transaction_history(
        self,
        account_number: str,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None,
    ) -> List[Transaction]:
        account = self._get_account(account_number)
        history = []
        for tx in account.transaction_history:
            if start_date and tx.timestamp < start_date:
                continue
            if end_date and tx.timestamp > end_date:
                continue
            history.append(tx)
        return history

    def apply_monthly_interest(self) -> List[Transaction]:
        interest_transactions: List[Transaction] = []
        for account in self.accounts.values():
            tx = account.apply_monthly_interest_and_reset_counters()
            if tx:
                interest_transactions.append(tx)
        return interest_transactions

    def generate_monthly_statement(self, account_number: str) -> str:
        account = self._get_account(account_number)
        lines = []
        lines.append(f"Monthly Statement for {account.customer_name}")
        lines.append(f"Account Number: {account.account_number}")
        lines.append(f"Account Type: {account.account_type.value}")
        lines.append("-" * 60)
        lines.append(
            f"{'Date/Time':19}  {'Type':10} {'Amount':>10} {'Before':>10} {'After':>10} {'Status':>8}  Reason"
        )
        lines.append("-" * 60)
        for tx in account.transaction_history:
            ts = tx.timestamp.strftime("%Y-%m-%d %H:%M:%S")
            reason = tx.reason or ""
            lines.append(
                f"{ts:19}  {tx.type.value:10} {tx.amount:10.2f} {tx.balance_before:10.2f} "
                f"{tx.balance_after:10.2f} {tx.status.value:8}  {reason}"
            )
        lines.append("-" * 60)
        lines.append(f"Ending Balance: ${account.balance:.2f}")
        return "\n".join(lines)

