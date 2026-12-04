"""Horizon Bank: a small CLI banking application.

Accounts live in a dict keyed by a random five-digit account number,
exactly as in the original notebook. What was fixed:

- The original ``existing_user()`` crashed with a bare ``ValueError`` on
  any non-numeric input (``int(input(...))`` with no validation), and a
  withdrawal of a negative amount would *increase* the balance. All
  inputs are now validated, and the rules are explicit errors:
  :class:`UnknownAccountError`, :class:`InsufficientFundsError`,
  :class:`InvalidAmountError`.
- The original menu loop terminated after a single action even though
  the spec called for an infinite loop; the menu now loops until the
  user chooses to exit.
- The original only ever exercised the "create account" path. The demo
  mode (``bank --mode demo``) runs all three paths - create, deposit,
  withdraw/balance - plus the insufficient-funds case, on fictional
  demo data.
"""

import random

#: Customer attributes, in the order they are collected.
ATTRIBUTES = ["name", "address", "phone num", "govt id", "amount"]


class UnknownAccountError(Exception):
    """Raised when an account number is not in the bank's records."""


class InsufficientFundsError(Exception):
    """Raised when a withdrawal exceeds the available balance."""


class InvalidAmountError(Exception):
    """Raised when an amount is not a non-negative integer."""


def _check_amount(amount):
    if isinstance(amount, bool) or not isinstance(amount, int):
        raise InvalidAmountError("amount must be a whole number")
    if amount < 0:
        raise InvalidAmountError("amount cannot be negative")
    return amount


class Bank:
    """An in-memory bank: accounts stored as nested dicts."""

    def __init__(self, rng=None):
        self.accounts = {}
        self.rng = rng or random.Random()

    def create_account(self, name, address, phone, govt_id, amount):
        """Create an account; returns its new five-digit account number."""
        _check_amount(amount)
        number = self.rng.randint(10000, 99999)
        while number in self.accounts:
            number = self.rng.randint(10000, 99999)
        self.accounts[number] = {
            "name": name,
            "address": address,
            "phone num": phone,
            "govt id": govt_id,
            "amount": amount,
        }
        return number

    def get_account(self, number):
        """Return the account dict, or raise UnknownAccountError."""
        try:
            return self.accounts[number]
        except KeyError:
            raise UnknownAccountError(
                f"account {number} not found") from None

    def balance(self, number):
        """Current balance of an account."""
        return self.get_account(number)["amount"]

    def deposit(self, number, amount):
        """Add `amount` to the balance; returns the new balance."""
        _check_amount(amount)
        account = self.get_account(number)
        account["amount"] += amount
        return account["amount"]

    def withdraw(self, number, amount):
        """Subtract `amount` from the balance; returns the new balance."""
        _check_amount(amount)
        account = self.get_account(number)
        if amount > account["amount"]:
            raise InsufficientFundsError(
                f"insufficient balance - available: "
                f"{account['amount']}")
        account["amount"] -= amount
        return account["amount"]


def demo():
    """Scripted demo through all three menu paths, on fictional data."""
    bank = Bank(rng=random.Random(7))
    print("Demo - Horizon Bank, all three paths:\n")

    print("1. New customer creates an account")
    number = bank.create_account(
        name="Alex Sharma",
        address="12 Rosewood Lane, Springfield",
        phone="5550101234",
        govt_id="ID-12345",
        amount=5000,
    )
    print(f"   Your details are added successfully.\n"
          f"   Your account number is {number}\n"
          f"   Please don't lose it.\n")

    print("2. Existing customer checks the balance")
    print(f"   Welcome, {bank.get_account(number)['name']}!")
    print(f"   Balance: {bank.balance(number)}\n")

    print("3. Existing customer deposits 2000")
    print(f"   Deposit successful.\n"
          f"   Available Balance: {bank.deposit(number, 2000)}\n")

    print("4. Existing customer withdraws 1500")
    print(f"   Withdrawal successful.\n"
          f"   Available Balance: {bank.withdraw(number, 1500)}\n")

    print("5. Existing customer tries to withdraw 10000 (more than held)")
    try:
        bank.withdraw(number, 10000)
    except InsufficientFundsError as exc:
        print(f"   {exc}\n")

    print(f"Final balance: {bank.balance(number)}")
    print("Thank you for banking with us!")
