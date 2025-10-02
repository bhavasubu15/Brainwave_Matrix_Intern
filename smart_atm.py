"""
SmartATM Simulator - Unique Version
"""

import json
import os
from datetime import datetime

DATA_FILE = "smart_atm.json"

# --- Data Handling ---
def read_data():
    if not os.path.exists(DATA_FILE):
        return {}
    with open(DATA_FILE, "r") as f:
        return json.load(f)

def write_data(data):
    with open(DATA_FILE, "w") as f:
        json.dump(data, f, indent=2)

# --- Account Management ---
def new_account(bank, acc_no, user_name, pin, balance=0.0):
    if acc_no in bank:
        return False, "Account number exists."
    bank[acc_no] = {
        "user": user_name,
        "pin": str(pin),
        "balance": float(balance),
        "history": []
    }
    add_history(bank, acc_no, "Account Created", 0.0, "New account")
    write_data(bank)
    return True, f"Account {acc_no} created for {user_name}."

def add_history(bank, acc_no, action, amount, remark=""):
    bank[acc_no]["history"].append({
        "date": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "action": action,
        "amount": float(amount),
        "balance": bank[acc_no]["balance"],
        "remark": remark
    })

# --- Authentication ---
def user_login(bank):
    acc_no = input("Enter account number: ").strip()
    if acc_no not in bank:
        print("❌ Account not found!")
        return None
    pin = input("Enter PIN: ").strip()
    if pin != bank[acc_no]["pin"]:
        print("❌ Wrong PIN!")
        return None
    print(f"✅ Welcome {bank[acc_no]['user']}!")
    return acc_no

# --- ATM Operations ---
def check_balance(bank, acc_no):
    print(f"Your balance is ₹{bank[acc_no]['balance']:.2f}")

def deposit_amount(bank, acc_no):
    try:
        amt = float(input("Amount to deposit: ").strip())
    except ValueError:
        print("❌ Invalid input!")
        return
    if amt <= 0:
        print("❌ Deposit must be > 0")
        return
    bank[acc_no]["balance"] += amt
    add_history(bank, acc_no, "Deposit", amt, "Cash deposit")
    write_data(bank)
    print(f"✅ Deposited ₹{amt:.2f}. New balance ₹{bank[acc_no]['balance']:.2f}")

def withdraw_amount(bank, acc_no):
    try:
        amt = float(input("Amount to withdraw: ").strip())
    except ValueError:
        print("❌ Invalid input!")
        return
    if amt <= 0:
        print("❌ Withdraw must be > 0")
        return
    if amt > bank[acc_no]["balance"]:
        print("❌ Not enough balance!")
        return
    bank[acc_no]["balance"] -= amt
    add_history(bank, acc_no, "Withdrawal", amt, "Cash withdrawal")
    write_data(bank)
    print(f"✅ Withdrawn ₹{amt:.2f}. Balance ₹{bank[acc_no]['balance']:.2f}")

def transfer_funds(bank, acc_no):
    target = input("Recipient account number: ").strip()
    if target not in bank:
        print("❌ Recipient does not exist!")
        return
    try:
        amt = float(input("Amount to transfer: ").strip())
    except ValueError:
        print("❌ Invalid amount!")
        return
    if amt <= 0 or amt > bank[acc_no]["balance"]:
        print("❌ Invalid transfer amount!")
        return
    bank[acc_no]["balance"] -= amt
    bank[target]["balance"] += amt
    add_history(bank, acc_no, "Transfer Out", amt, f"To {target}")
    add_history(bank, target, "Transfer In", amt, f"From {acc_no}")
    write_data(bank)
    print(f"✅ Transferred ₹{amt:.2f} to {target}. Balance ₹{bank[acc_no]['balance']:.2f}")

def mini_statement(bank, acc_no, last=5):
    hist = bank[acc_no]["history"][-last:]
    if not hist:
        print("No transactions yet.")
        return
    print(f"--- Last {len(hist)} Transactions ---")
    for tx in hist:
        print(f"{tx['date']} | {tx['action']:12} | ₹{tx['amount']:.2f} | Bal: ₹{tx['balance']:.2f} | {tx['remark']}")

def change_pin(bank, acc_no):
    old = input("Current PIN: ").strip()
    if old != bank[acc_no]["pin"]:
        print("❌ Wrong PIN!")
        return
    new = input("New PIN (min 4 digits): ").strip()
    confirm = input("Confirm new PIN: ").strip()
    if new != confirm:
        print("❌ PIN mismatch!")
        return
    if not new.isdigit() or len(new) < 4:
        print("❌ PIN must be numeric and ≥ 4 digits!")
        return
    bank[acc_no]["pin"] = new
    add_history(bank, acc_no, "PIN Changed", 0.0, "PIN updated")
    write_data(bank)
    print("✅ PIN changed successfully!")

# --- Menu Loop ---
def atm_dashboard(bank, acc_no):
    while True:
        print("\n--- SmartATM Menu ---")
        print("1. Balance")
        print("2. Deposit")
        print("3. Withdraw")
        print("4. Transfer")
        print("5. Mini Statement")
        print("6. Change PIN")
        print("7. Logout")
        choice = input("Select: ").strip()
        if choice == "1": check_balance(bank, acc_no)
        elif choice == "2": deposit_amount(bank, acc_no)
        elif choice == "3": withdraw_amount(bank, acc_no)
        elif choice == "4": transfer_funds(bank, acc_no)
        elif choice == "5": mini_statement(bank, acc_no)
        elif choice == "6": change_pin(bank, acc_no)
        elif choice == "7": break
        else: print("❌ Invalid choice!")

# --- Main ---
def main():
    bank = read_data()
    if not bank:
        print("Creating demo accounts...")
        new_account(bank, "5001", "Alice", "1111", 10000.0)
        new_account(bank, "5002", "Bob", "2222", 5000.0)
        print("✅ Demo accounts created: 5001 / 5002")
    while True:
        print("\n=== Welcome to SmartATM ===")
        print("1. Login")
        print("2. Open Account")
        print("3. Exit")
        opt = input("Choose: ").strip()
        if opt == "1":
            acc = user_login(bank)
            if acc:
                atm_dashboard(bank, acc)
            bank = read_data()
        elif opt == "2":
            acc_no = input("New account number: ").strip()
            name = input("Name: ").strip()
            pin = input("PIN (min 4 digits): ").strip()
            try:
                bal = float(input("Initial deposit: ").strip() or "0")
            except ValueError:
                bal = 0.0
            ok, msg = new_account(bank, acc_no, name, pin, bal)
            print(msg)
        elif opt == "3":
            print("Goodbye!")
            break
        else:
            print("❌ Invalid option!")

if __name__ == "__main__":
    main()
