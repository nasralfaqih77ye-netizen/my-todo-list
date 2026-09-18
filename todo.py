from datetime import datetime
from database import (
    create_table,
    add_task as db_add_task,
    get_tasks,
    update_task as db_update_task,
    delete_task as db_delete_task,
    mark_task_completed as db_mark_task_completed,
    task_exists,
    search_tasks as db_search_tasks
)

PRIORITIES = ["Low", "Medium", "High"]

CATEGORIES = ["Programming", "University", "AI", "Personal", "Other"]


# Create database table
create_table()


# Add a task
def add_task():
    task = input("Enter a task: ").strip()

    due_date = input(
        "Enter due date (YYYY-MM-DD) or press Enter to skip: "
    ).strip()

    if due_date == "":
        due_date = None
    else:
        try:
            due_date_obj = datetime.strptime(due_date, "%Y-%m-%d")

            if due_date_obj.date() < datetime.now().date():
                print("Due date cannot be in the past.")
                return

        except ValueError:
            print("Invalid date format. Please use YYYY-MM-DD.")
            return

    priority = input("Enter priority (Low, Medium, High): ").strip()
    category = input("Enter category: ").strip()

    if priority not in PRIORITIES:
        print("Invalid priority. Please enter Low, Medium, or High.")
        return

    if category not in CATEGORIES:
        print(
            "Invalid category. Please enter "
            "Programming, University, AI, Personal, or Other."
        )
        return

    db_add_task(task, due_date, priority, category)

    print("Task added successfully.")


# Display one task
def display_task(task):
    if task[2] == 1:
        status = "Completed"
    else:
        status = "Pending"

    print(
        f"{task[0]}. {task[1]} [{status}] "
        f"[{task[4]}] [Category: {task[5]}] - Due: {task[3]}"
    )


# View tasks
def view_tasks():
    tasks = get_tasks()

    print("\nYour Tasks:")

    if not tasks:
        print("No tasks yet.")
    else:
        for task in tasks:
            display_task(task)


# Update a task
def update_task():
    try:
        number = int(input("Enter task number to update: "))
    except ValueError:
        print("Please enter a number.")
        return

    if not task_exists(number):
        print("Task not found.")
        return

    new_task = input("Enter the new task: ").strip()
    priority = input("Enter new priority (Low, Medium, High): ").strip()
    category = input("Enter new category: ").strip()

    if priority not in PRIORITIES:
        print("Invalid priority. Please enter Low, Medium, or High.")
        return

    if category not in CATEGORIES:
        print(
            "Invalid category. Please enter "
            "Programming, University, AI, Personal, or Other."
        )
        return

    db_update_task(number, new_task, priority, category)

    print("Task updated successfully.")


# Mark a task as completed
def mark_completed():
    try:
        number = int(input("Enter task number to mark as completed: "))
    except ValueError:
        print("Please enter a number.")
        return

    if not task_exists(number):
        print("Task not found.")
        return

    db_mark_task_completed(number)

    print("Task marked as completed.")


# Delete a task
def delete_task():
    try:
        number = int(input("Enter task number to delete: "))
    except ValueError:
        print("Please enter a number.")
        return

    if not task_exists(number):
        print("Task not found.")
        return

    db_delete_task(number)

    print("Task deleted successfully.")


# Search tasks
def search_task():
    keyword = input("Enter search keyword: ")

    tasks = db_search_tasks(keyword)

    print("\nSearch Results:")

    if not tasks:
        print("No tasks found.")
    else:
        for task in tasks:
            display_task(task)


# Sort tasks
def sort_tasks():
    tasks = get_tasks()

    print("\nSort by:")
    print("1. Priority")
    print("2. Due Date")

    choice = input("Choice: ")

    if choice == "1":
        priority_order = {
            priority: len(PRIORITIES) - index
            for index, priority in enumerate(PRIORITIES)
        }

        tasks = sorted(
            tasks,
            key=lambda task: priority_order.get(task[4], 4)
        )

    elif choice == "2":
        tasks = sorted(
            tasks,
            key=lambda task: task[3]
            if task[3] is not None
            else "9999-12-31"
        )

    else:
        print("Invalid choice.")
        return

    print("\nSorted Tasks:")

    if not tasks:
        print("No tasks yet.")
        return

    for task in tasks:
        display_task(task)


# Filter tasks
def filter_tasks():
    tasks = get_tasks()

    print("\nFilter by:")
    print("1. Status")
    print("2. Category")

    choice = input("Choice: ")

    if choice == "1":
        print("\nFilter by Status:")
        print("1. Completed")
        print("2. Pending")

        status_choice = input("Choice: ")

        if status_choice == "1":
            filtered_tasks = [task for task in tasks if task[2] == 1]

        elif status_choice == "2":
            filtered_tasks = [task for task in tasks if task[2] == 0]

        else:
            print("Invalid choice.")
            return

    elif choice == "2":
        category = input(
            f"Enter category ({', '.join(CATEGORIES)}): "
        ).strip()

        if category not in CATEGORIES:
            print(
                "Invalid category. Please enter "
                "Programming, University, AI, Personal, or Other."
            )
            return

        filtered_tasks = [
            task for task in tasks if task[5] == category
        ]

    else:
        print("Invalid choice.")
        return

    print("\nFiltered Tasks:")

    if not filtered_tasks:
        print("No tasks found.")
        return

    for task in filtered_tasks:
        display_task(task)


# Main menu
while True:
    print("\n==== To-Do List ====")
    print("1. Add a task")
    print("2. View tasks")
    print("3. Update a task")
    print("4. Delete a task")
    print("5. Mark task as completed")
    print("6. Search tasks")
    print("7. Sort tasks")
    print("8. Filter tasks")
    print("9. Exit")

    choice = input("Choice: ")

    if choice == "1":
        add_task()

    elif choice == "2":
        view_tasks()

    elif choice == "3":
        update_task()

    elif choice == "4":
        delete_task()

    elif choice == "5":
        mark_completed()

    elif choice == "6":
        search_task()

    elif choice == "7":
        sort_tasks()

    elif choice == "8":
        filter_tasks()

    elif choice == "9":
        print("Goodbye!")
        break

    else:
        print("Invalid choice.")
