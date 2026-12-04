"""Horizon Bank CLI: interactive menu, or a scripted demo of all paths."""

import argparse
import sys

from .bank import (Bank, InsufficientFundsError, InvalidAmountError,
                   UnknownAccountError, demo)


def _read_int(prompt):
    while True:
        try:
            return int(input(prompt))
        except ValueError:
            print("  Please enter a whole number.")


def _new_user(bank):
    print()
    name = input("Please enter your name: ").strip()
    address = input("Please enter your address: ").strip()
    phone = input("Please enter your phone number: ").strip()
    govt_id = input("Please enter your government id: ").strip()
    amount = _read_int("Enter the amount to be added: ")
    try:
        number = bank.create_account(name, address, phone, govt_id, amount)
    except InvalidAmountError as exc:
        print(f"  {exc}")
        return
    print("\nYour details are added successfully.")
    print(f"Your account number is {number}")
    print("Please don't lose it.")


def _existing_user(bank):
    while True:
        number = _read_int("Please enter your user id: ")
        try:
            account = bank.get_account(number)
            break
        except UnknownAccountError:
            print("Not found. Please enter your correct account number:")
    print(f"Welcome, {account['name']}!")
    while True:
        choice = _read_int(
            "Enter 1 to check your balance.\n"
            "Enter 2 to withdraw an amount.\n"
            "Enter 3 to deposit an amount.\nENTER: ")
        if choice in (1, 2, 3):
            break
        print("Invalid input!")
    if choice == 1:
        print(f"\nBalance: {bank.balance(number)}")
    elif choice == 2:
        print(f"\nBalance: {bank.balance(number)}")
        amount = _read_int("Enter the amount to be withdrawn: ")
        try:
            new_balance = bank.withdraw(number, amount)
        except InvalidAmountError as exc:
            print(f"  {exc}")
            return
        except InsufficientFundsError as exc:
            print(f"Insufficient balance.\nAvailable balance: "
                  f"{bank.balance(number)}")
            return
        print(f"Withdrawal successful!\nAvailable balance: {new_balance}")
    else:
        print(f"\nBalance: {bank.balance(number)}")
        amount = _read_int("Enter the amount to be deposited: ")
        try:
            new_balance = bank.deposit(number, amount)
        except InvalidAmountError as exc:
            print(f"  {exc}")
            return
        print(f"Deposit successful!\nAvailable balance: {new_balance}")


def play():
    bank = Bank()
    while True:
        print("\nWelcome to the Horizon Bank!\n")
        choice = _read_int(
            "Enter 1 if you are a new customer.\n"
            "Enter 2 if you are an existing customer.\n"
            "Enter 3 to terminate the application.\nENTER: ")
        if choice == 1:
            _new_user(bank)
        elif choice == 2:
            _existing_user(bank)
        elif choice == 3:
            break
        else:
            print("Invalid input!")
    print("Thank you for banking with us!")


def main(argv=None):
    parser = argparse.ArgumentParser(
        prog="bank", description="Horizon Bank")
    parser.add_argument("--mode", choices=["play", "demo"], default="play")
    args = parser.parse_args(argv)
    if args.mode == "demo":
        demo()
    else:
        play()
    return 0


if __name__ == "__main__":
    sys.exit(main())
