import json
import os

# ===== Colors =====
RESET  = "\033[0m"
GREEN  = "\033[92m"
RED    = "\033[91m"
YELLOW = "\033[93m"
BLUE   = "\033[94m"

FILE_NAME = "todo_list.json"


def load_tasks():
    """Load tasks from JSON file. Returns empty list if file missing or corrupt."""
    if os.path.exists(FILE_NAME):
        try:
            with open(FILE_NAME, 'r') as f:
                return json.load(f)
        except:
            print(f"{RED}Error reading tasks. Starting fresh.{RESET}")
            return []
    return []


def save_tasks(tasks):
    """Save tasks to JSON file."""
    try:
        with open(FILE_NAME, 'w') as f:
            json.dump(tasks, f, indent=2)
    except:
        print(f"{RED}Error saving tasks.{RESET}")


def show_tasks(tasks, show_completed=False, category=None):
    """Display tasks filtered by status and/or category."""
    print(f"\n{BLUE}=== Your Tasks ==={RESET}")

    count = 0
    for idx, task in enumerate(tasks, 1):
        if show_completed != task['completed']:
            continue
        if category and task['category'].lower() != category.lower():
            continue

        count += 1
        status = f"{GREEN}Done{RESET}" if task['completed'] else f"{RED}Pending{RESET}"
        print(f"  {idx}. {task['title']}  [{task['category']}]  —  {status}")

    if count == 0:
        if not tasks:
            print(f"{YELLOW}Your list is empty. Enjoy your day!{RESET}")
        elif category:
            print(f"{YELLOW}No tasks found in category: {category}{RESET}")
        else:
            msg = "No completed tasks yet." if show_completed else "No pending tasks. Great job!"
            print(f"{YELLOW}{msg}{RESET}")


def main():
    print(f"\n{YELLOW}Welcome to Your Personal To-Do Manager{RESET}")
    print(f"{BLUE}Designed by Hifsa Iftikhar{RESET}")

    tasks = load_tasks()

    pending   = sum(1 for t in tasks if not t['completed'])
    completed = sum(1 for t in tasks if t['completed'])
    print(f"\n{GREEN}{completed} completed{RESET} | {RED}{pending} pending{RESET} tasks\n")

    while True:
        print(f"\n{BLUE}--- Main Menu ---{RESET}")
        print("1. Add New Task")
        print("2. Show Pending Tasks")
        print("3. Show Completed Tasks")
        print("4. Mark Task as Complete")
        print("5. Remove Task")
        print("6. Filter by Category")
        print("7. Exit")

        choice = input(f"\n{YELLOW}Choose an option (1-7): {RESET}").strip()

        if choice == '1':
            print(f"\n{BLUE}--- Add New Task ---{RESET}")
            title = input("Task description: ").strip()
            if not title:
                print(f"{YELLOW}Task description cannot be empty.{RESET}")
                continue
            category = input("Category (Work / Personal / Other): ").strip() or "General"
            tasks.append({"title": title, "category": category, "completed": False})
            save_tasks(tasks)
            print(f"{GREEN}Task added: '{title}' [{category}]{RESET}")

        elif choice == '2':
            show_tasks(tasks)

        elif choice == '3':
            show_tasks(tasks, show_completed=True)

        elif choice == '4':
            show_tasks(tasks)
            if not any(not t['completed'] for t in tasks):
                continue
            try:
                task_id = int(input("Enter task number to mark complete: ")) - 1
                if 0 <= task_id < len(tasks) and not tasks[task_id]['completed']:
                    tasks[task_id]['completed'] = True
                    save_tasks(tasks)
                    print(f"{GREEN}Marked as complete: '{tasks[task_id]['title']}'{RESET}")
                else:
                    print(f"{YELLOW}Invalid task number or already completed.{RESET}")
            except ValueError:
                print(f"{RED}Please enter a valid number.{RESET}")

        elif choice == '5':
            show_tasks(tasks)
            if not tasks:
                continue
            try:
                task_id = int(input("Enter task number to remove: ")) - 1
                if 0 <= task_id < len(tasks):
                    confirm = input(f"Remove '{tasks[task_id]['title']}'? (y/n): ").lower()
                    if confirm == 'y':
                        removed = tasks.pop(task_id)
                        save_tasks(tasks)
                        print(f"{GREEN}Removed: '{removed['title']}'{RESET}")
                    else:
                        print(f"{YELLOW}Task kept.{RESET}")
                else:
                    print(f"{RED}Invalid task number.{RESET}")
            except ValueError:
                print(f"{RED}Please enter a valid number.{RESET}")

        elif choice == '6':
            category = input("Enter category to filter by: ").strip()
            if category:
                show_tasks(tasks, show_completed=False, category=category)
            else:
                print(f"{YELLOW}Please enter a category name.{RESET}")

        elif choice == '7':
            pending   = sum(1 for t in tasks if not t['completed'])
            completed = sum(1 for t in tasks if t['completed'])
            print(f"\n{BLUE}--- Summary ---{RESET}")
            print(f"Pending tasks  : {RED}{pending}{RESET}")
            print(f"Completed tasks: {GREEN}{completed}{RESET}")
            print(f"\n{YELLOW}Thanks for using the To-Do Manager. Goodbye!{RESET}")
            break

        else:
            print(f"{RED}Invalid option. Please choose 1-7.{RESET}")


if __name__ == "__main__":
    main()