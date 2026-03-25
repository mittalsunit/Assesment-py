from datetime import datetime, timedelta

from bank import AccountType, Bank


def run_demo() -> None:
    bank = Bank()

    # Open at least 4 accounts
    alice_checking = bank.open_account("Alice", AccountType.CHECKING, initial_deposit=500.0)
    bob_savings = bank.open_account("Bob", AccountType.SAVINGS, initial_deposit=300.0)
    carol_checking = bank.open_account("Carol", AccountType.CHECKING, initial_deposit=50.0)
    dave_savings = bank.open_account("Dave", AccountType.SAVINGS, initial_deposit=150.0)

    print("Opened accounts:")
    for acc in (alice_checking, bob_savings, carol_checking, dave_savings):
        print(f" - {acc.customer_name}: {acc.account_type.value} {acc.account_number}, balance=${acc.balance:.2f}")
    print()

    # Collect a variety of transactions, including failures
    # We won't use the return values here, but they are available if needed.

    # 1-3: Simple deposits
    bank.deposit(alice_checking.account_number, 100.0)
    bank.deposit(bob_savings.account_number, 50.0)
    bank.deposit(carol_checking.account_number, 25.0)

    # 4: Failed deposit (negative)
    bank.deposit(alice_checking.account_number, -20.0)

    # 5-8: Valid withdrawals
    bank.withdraw(alice_checking.account_number, 50.0)
    bank.withdraw(bob_savings.account_number, 40.0)
    bank.withdraw(carol_checking.account_number, 10.0)
    bank.withdraw(dave_savings.account_number, 20.0)

    # 9: Failed withdrawal (overdraft)
    bank.withdraw(carol_checking.account_number, 1000.0)

    # 10: Failed savings withdrawal (below minimum balance)
    bank.withdraw(bob_savings.account_number, 1000.0)

    # 11-15: Savings withdrawals to hit monthly limit (5 max)
    for _ in range(4):
        bank.withdraw(dave_savings.account_number, 5.0)

    # 16: Attempt 6th savings withdrawal (should fail due to limit)
    bank.withdraw(dave_savings.account_number, 5.0)

    # 17-18: Valid transfers
    bank.transfer(alice_checking.account_number, bob_savings.account_number, 50.0)
    bank.transfer(bob_savings.account_number, carol_checking.account_number, 25.0)

    # 19: Failed transfer (negative amount)
    bank.transfer(alice_checking.account_number, carol_checking.account_number, -10.0)

    # 20: Failed transfer (insufficient funds or savings rule)
    bank.transfer(dave_savings.account_number, alice_checking.account_number, 10_000.0)

    # Additional transactions to ensure checking fees kick in for Alice
    # Alice already has several transactions; add more small deposits/withdrawals.
    for _ in range(8):
        bank.deposit(alice_checking.account_number, 1.0)

    # Apply monthly interest (also resets monthly counters)
    interest_transactions = bank.apply_monthly_interest()
    print(f"Applied monthly interest to {len(interest_transactions)} savings accounts.\n")

    # Show a transaction history for Alice's checking for "this month"
    now = datetime.utcnow()
    start_of_month = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
    history = bank.get_transaction_history(alice_checking.account_number, start_date=start_of_month, end_date=now)

    print("Alice's transaction history for this month:")
    for tx in history:
        print(
            f"{tx.timestamp:%Y-%m-%d %H:%M:%S} | {tx.type.value:<9} | "
            f"amt={tx.amount:7.2f} | before={tx.balance_before:7.2f} | "
            f"after={tx.balance_after:7.2f} | {tx.status.value} | {tx.reason or ''}"
        )
    print()

    # Generate and print monthly statements for all accounts
    print("=== Monthly Statements ===")
    for acc in (alice_checking, bob_savings, carol_checking, dave_savings):
        print()
        print(bank.generate_monthly_statement(acc.account_number))


if __name__ == "__main__":
    run_demo()

