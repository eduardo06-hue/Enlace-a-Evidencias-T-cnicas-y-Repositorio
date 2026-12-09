import os
import time

# ===== Colors =====
RESET  = "\033[0m"
GREEN  = "\033[92m"
RED    = "\033[91m"
CYAN   = "\033[96m"
YELLOW = "\033[93m"
BLUE   = "\033[94m"
BOLD   = "\033[1m"
PURPLE = "\033[95m"


# ===== ATM Class =====
class ATM:
    """Handles all banking logic — balance, deposits, withdrawals, history."""

    def __init__(self, balance=1000):
        self.balance = balance
        self.transaction_history = []

    def check_balance(self):
        return self.balance

    def deposit(self, amount):
        if amount <= 0:
            return False, "Deposit amount must be greater than 0."
        self.balance += amount
        self.transaction_history.append(f"Deposited: +${amount:.2f}")
        return True, f"Successfully deposited {GREEN}${amount:.2f}{RESET}."

    def withdraw(self, amount):
        if amount <= 0:
            return False, "Withdrawal amount must be greater than 0."
        if amount > self.balance:
            return False, f"Insufficient balance. Available: {YELLOW}${self.balance:.2f}{RESET}"
        self.balance -= amount
        self.transaction_history.append(f"Withdrew: -${amount:.2f}")
        return True, f"Successfully withdrew {RED}${amount:.2f}{RESET}."

    def get_transaction_history(self):
        return self.transaction_history


# ===== Controller Class =====
class ATMController:
    """Handles all user interaction and display logic."""

    def __init__(self):
        self.atm = ATM(1000)

    def clear_screen(self):
        os.system('cls' if os.name == 'nt' else 'clear')

    def display_intro(self):
        print(f"{CYAN}{BOLD}")
        print("\t\t\t     █████╗ ████████╗███╗   ███╗     ")
        print("\t\t\t    ██╔══██╗╚══██╔══╝████╗ ████║     ")
        print("\t\t\t    ███████║   ██║   ██╔████╔██║     ")
        print("\t\t\t    ██╔══██║   ██║   ██║╚██╔╝██║     ")
        print("\t\t\t    ██║  ██║   ██║   ██║ ╚═╝ ██║     ")
        print("\t\t\t    ╚═╝  ╚═╝   ╚═╝   ╚═╝     ╚═╝     ")
        print(f"{RESET}")
        print(f"{CYAN}{BOLD}╔══════════════════════════════════════════════════════════════╗{RESET}")
        print(f"{CYAN}{BOLD}║                    🏦  ATM SIMULATION  🏦                    ║{RESET}")
        print(f"{CYAN}{BOLD}║                  Designed by Hifsa Iftikhar                  ║{RESET}")
        print(f"{CYAN}{BOLD}║   NOTE: Simulation only — all transactions use virtual funds ║{RESET}")
        print(f"{CYAN}{BOLD}╚══════════════════════════════════════════════════════════════╝{RESET}\n")

    def display_balance(self):
        print(f"\n{BOLD}💰 Current balance: {GREEN}${self.atm.check_balance():.2f}{RESET}\n")

    def menu(self):
        print(f"{BOLD}{PURPLE}Please choose an option:{RESET}")
        print(f"{BLUE}1.  Check Balance{RESET}")
        print(f"{BLUE}2.  Deposit Money{RESET}")
        print(f"{BLUE}3.  Withdraw Money{RESET}")
        print(f"{BLUE}4.  Transaction History{RESET}")
        print(f"{RED}5.  Exit{RESET}")

    def process_deposit(self):
        try:
            amount = float(input("Enter amount to deposit: $"))
            success, message = self.atm.deposit(amount)
            print(message)
            if success:
                self.display_balance()
        except ValueError:
            print(f"{RED}Invalid input. Please enter a valid number.{RESET}")

    def process_withdrawal(self):
        try:
            amount = float(input("Enter amount to withdraw: $"))
            success, message = self.atm.withdraw(amount)
            print(message)
            if success:
                self.display_balance()
        except ValueError:
            print(f"{RED}Invalid input. Please enter a valid number.{RESET}")

    def show_transaction_history(self):
        history = self.atm.get_transaction_history()
        if not history:
            print(f"{YELLOW}No transactions yet.{RESET}")
        else:
            print(f"\n{BOLD}{PURPLE}Transaction History:{RESET}")
            for i, transaction in enumerate(history, 1):
                print(f"  {i}. {transaction}")
            print(f"\n{BOLD}Current Balance: {GREEN}${self.atm.check_balance():.2f}{RESET}")

    def run(self):
        while True:
            self.clear_screen()
            self.display_intro()
            self.menu()

            choice = input(f"\n{BOLD}Enter your choice (1-5): {RESET}").strip()

            if choice == "1":
                self.clear_screen()
                self.display_intro()
                self.display_balance()

            elif choice == "2":
                self.clear_screen()
                self.display_intro()
                self.process_deposit()

            elif choice == "3":
                self.clear_screen()
                self.display_intro()
                self.process_withdrawal()

            elif choice == "4":
                self.clear_screen()
                self.display_intro()
                self.show_transaction_history()

            elif choice == "5":
                print(f"\n{BOLD}{GREEN}Thank you for using the ATM. Goodbye!{RESET}")
                break

            else:
                print(f"{RED}Invalid choice. Please select 1-5.{RESET}")
                time.sleep(1)
                continue

            input(f"\n{BLUE}Press Enter to continue...{RESET}")


# ===== Main =====
if __name__ == "__main__":
    controller = ATMController()
    controller.run()