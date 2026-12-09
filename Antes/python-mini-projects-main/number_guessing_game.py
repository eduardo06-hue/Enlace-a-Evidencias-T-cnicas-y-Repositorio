import random
import os

# ===== Colors =====
RESET  = "\033[0m"
GREEN  = "\033[92m"
RED    = "\033[91m"
CYAN   = "\033[96m"
YELLOW = "\033[93m"
BLUE   = "\033[94m"
PURPLE = "\033[95m"

# ===== Scoreboard =====
SCOREBOARD_FILE = "scoreboard.txt"

def load_best_score():
    """Load best score from file if it exists."""
    if os.path.exists(SCOREBOARD_FILE):
        try:
            with open(SCOREBOARD_FILE, "r") as f:
                return int(f.read().strip())
        except ValueError:
            return None
    return None

def save_best_score(score):
    """Save best score to file."""
    with open(SCOREBOARD_FILE, "w") as f:
        f.write(str(score))

# ===== Game Setup =====
def get_range():
    """Ask user for custom number range, default to 1-100."""
    print(f"{YELLOW}Default range is 1 to 100 (press Enter to use default).{RESET}")
    try:
        min_in = input("Enter minimum number (or press Enter for 1): ").strip()
        max_in = input("Enter maximum number (or press Enter for 100): ").strip()
        min_val = int(min_in) if min_in else 1
        max_val = int(max_in) if max_in else 100
        if min_val >= max_val:
            print(f"{RED}Minimum must be less than maximum. Using default 1-100.{RESET}\n")
            return 1, 100
        return min_val, max_val
    except ValueError:
        print(f"{RED}Invalid input. Using default 1-100.{RESET}\n")
        return 1, 100

def get_attempts():
    """Ask user how many attempts they want."""
    while True:
        try:
            attempts = int(input("How many guesses do you want? "))
            if attempts <= 0:
                print(f"{RED}Please enter a positive number.{RESET}\n")
            else:
                return attempts
        except ValueError:
            print(f"{RED}Please enter a valid number.{RESET}\n")

# ===== Main Game =====
def play_game(best_score):
    """Run one round of the number guessing game."""
    min_val, max_val = get_range()
    max_attempts     = get_attempts()
    hints_enabled    = input("Do you want hints? (yes/no): ").lower().strip() in ('y', 'yes')

    secret_number = random.randint(min_val, max_val)
    attempts      = 0

    print(f"\n{CYAN}I'm thinking of a number between {min_val} and {max_val}.{RESET}")
    print(f"You have {YELLOW}{max_attempts}{RESET} attempts. Good luck!\n")

    if hints_enabled:
        hint = "even" if secret_number % 2 == 0 else "odd"
        print(f"{YELLOW}Hint: The number is {hint}.{RESET}\n")

    won = False
    while attempts < max_attempts:
        print(f"{BLUE}Attempts left: {max_attempts - attempts}{RESET}")
        try:
            guess = int(input("Your guess: "))
        except ValueError:
            print(f"{RED}Please enter a valid number.{RESET}\n")
            continue

        attempts += 1

        if guess < secret_number:
            print(f"{BLUE}Too low!{RESET}\n")
        elif guess > secret_number:
            print(f"{PURPLE}Too high!{RESET}\n")
        else:
            print(f"{GREEN}Correct! You guessed it in {attempts} attempt(s)!{RESET}")
            won = True

            # Update best score
            if best_score is None or attempts < best_score:
                best_score = attempts
                print(f"{CYAN}New best score: {best_score} attempt(s)!{RESET}")
                save_best_score(best_score)
            break

    if not won:
        print(f"{RED}Game over! The number was {secret_number}.{RESET}")

    if best_score is not None:
        print(f"\n{YELLOW}Best score so far: {best_score} attempt(s){RESET}")

    return won, best_score


def main():
    print(f"\n{CYAN}🎯 Welcome to the Number Guessing Game!{RESET}")
    print(f"{GREEN}Designed by Hifsa Iftikhar{RESET}\n")

    best_score  = load_best_score()
    games_played = 0
    games_won    = 0
    games_lost   = 0

    while True:
        games_played += 1
        won, best_score = play_game(best_score)

        if won:
            games_won += 1
        else:
            games_lost += 1

        # Play again prompt
        while True:
            play_again = input("\nPlay again? (yes/no): ").lower().strip()
            if play_again in ('y', 'yes', 'yeah', 'yep'):
                print()
                break
            elif play_again in ('n', 'no', 'nope'):
                print(f"\n{YELLOW}Game Summary{RESET}")
                print(f"Games Played : {games_played}")
                print(f"{GREEN}Wins         : {games_won}{RESET}")
                print(f"{RED}Losses       : {games_lost}{RESET}")
                print(f"\n{CYAN}Thanks for playing! Goodbye!{RESET}")
                return
            else:
                print(f"{RED}Please enter yes or no.{RESET}")


if __name__ == "__main__":
    main()