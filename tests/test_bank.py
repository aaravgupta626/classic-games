"""Tests for Horizon Bank: create, deposit, withdraw, balance, errors."""

import random

import pytest

from src.bank.bank import (Bank, InsufficientFundsError, InvalidAmountError,
                           UnknownAccountError)


def _bank_with_account(balance=5000, seed=7):
    bank = Bank(rng=random.Random(seed))
    number = bank.create_account("Alex Sharma", "12 Rosewood Lane",
                                 "5550101234", "ID-12345", balance)
    return bank, number


class TestCreateAccount:
    def test_account_number_is_five_digits(self):
        bank, number = _bank_with_account()
        assert 10000 <= number <= 99999

    def test_account_stores_details(self):
        bank, number = _bank_with_account()
        account = bank.get_account(number)
        assert account["name"] == "Alex Sharma"
        assert account["amount"] == 5000

    def test_unknown_account_raises(self):
        bank, _ = _bank_with_account()
        with pytest.raises(UnknownAccountError):
            bank.balance(99999)


class TestTransactions:
    def test_deposit(self):
        bank, number = _bank_with_account()
        assert bank.deposit(number, 2000) == 7000
        assert bank.balance(number) == 7000

    def test_withdraw(self):
        bank, number = _bank_with_account()
        assert bank.withdraw(number, 1500) == 3500

    def test_withdraw_exact_balance(self):
        bank, number = _bank_with_account()
        assert bank.withdraw(number, 5000) == 0

    def test_withdraw_more_than_balance_fails(self):
        bank, number = _bank_with_account()
        with pytest.raises(InsufficientFundsError):
            bank.withdraw(number, 10000)
        assert bank.balance(number) == 5000  # unchanged

    def test_negative_amounts_rejected(self):
        # The original accepted a negative withdrawal, which would have
        # *increased* the balance.
        bank, number = _bank_with_account()
        with pytest.raises(InvalidAmountError):
            bank.withdraw(number, -100)
        with pytest.raises(InvalidAmountError):
            bank.deposit(number, -100)
        with pytest.raises(InvalidAmountError):
            bank.create_account("X", "Y", "Z", "W", -50)
        assert bank.balance(number) == 5000

    def test_full_session_all_three_paths(self):
        # The re-run the original notebook never did: create, deposit,
        # withdraw, then check the balance.
        bank, number = _bank_with_account(balance=5000)
        assert bank.balance(number) == 5000
        bank.deposit(number, 2000)
        bank.withdraw(number, 1500)
        assert bank.balance(number) == 5500
