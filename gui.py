from datetime import datetime

import customtkinter as ctk

from database import (
    get_tasks,
    add_task as db_add_task,
    task_exists,
    delete_task as db_delete_task,
    update_task as db_update_task,
    mark_task_completed as db_mark_task_completed,
    search_tasks as db_search_tasks
)


# =========================
# Functions
# =========================

def display_task(task):
    task_box.insert(
        "end",
        f"{task[0]}. {task[1]} - "
        f"{'Completed' if task[2] == 1 else 'Pending'} - "
        f"Due: {task[3]} - "
        f"Priority: {task[4]} - "
        f"Category: {task[5]}\n"
    )


def clear_input_fields():
    task_id_entry.delete(0, "end")
    task_entry.delete(0, "end")
    due_date_entry.delete(0, "end")
    priority_entry.set("Medium")
    category_entry.set("Other")


def add_task():
    task = task_entry.get().strip()
    due_date = due_date_entry.get().strip()
    priority = priority_entry.get().strip()
    category = category_entry.get().strip()

    if task == "":
        message_label.configure(
            text="Task cannot be empty."
        )
        return

    if due_date == "":
        due_date = None
    else:
        try:
            due_date_obj = datetime.strptime(
                due_date,
                "%Y-%m-%d"
            )
        except ValueError:
            message_label.configure(
                text="Invalid date. Use YYYY-MM-DD."
            )
            return

        if due_date_obj.date() < datetime.now().date():
            message_label.configure(
                text="Due date cannot be in the past."
            )
            return

    if priority == "":
        priority = "Medium"

    if category == "":
        category = "Other"

    db_add_task(
        task,
        due_date,
        priority,
        category
    )

    message_label.configure(
        text=f"Task added: {task}"
    )

    clear_input_fields()

    display_tasks()


def delete_task():
    task_id = task_id_entry.get().strip()

    if task_id == "":
        message_label.configure(
            text="Enter Task ID to delete."
        )
        return

    try:
        task_id = int(task_id)
    except ValueError:
        message_label.configure(
            text="Task ID must be a number."
        )
        return

    if not task_exists(task_id):
        message_label.configure(
            text=f"No task found with ID {task_id}."
        )
        return

    db_delete_task(task_id)

    message_label.configure(
        text=f"Task {task_id} deleted."
    )

    clear_input_fields()

    display_tasks()


def update_task():
    task_id = task_id_entry.get().strip()

    if task_id == "":
        message_label.configure(
            text="Enter Task ID to update."
        )
        return

    try:
        task_id = int(task_id)
    except ValueError:
        message_label.configure(
            text="Task ID must be a number."
        )
        return

    if not task_exists(task_id):
        message_label.configure(
            text=f"No task found with ID {task_id}."
        )
        return

    new_task = task_entry.get().strip()

    if new_task == "":
        message_label.configure(
            text="Task cannot be empty."
        )
        return

    priority = priority_entry.get().strip()

    if priority == "":
        priority = "Medium"

    category = category_entry.get().strip()

    if category == "":
        category = "Other"

    db_update_task(
        task_id,
        new_task,
        priority,
        category
    )

    message_label.configure(
        text=f"Task {task_id} updated."
    )

    clear_input_fields()

    display_tasks()


def complete_task():
    task_id = task_id_entry.get().strip()

    if task_id == "":
        message_label.configure(
            text="Enter Task ID to mark as completed."
        )
        return

    try:
        task_id = int(task_id)
    except ValueError:
        message_label.configure(
            text="Task ID must be a number."
        )
        return

    if not task_exists(task_id):
        message_label.configure(
            text=f"No task found with ID {task_id}."
        )
        return

    db_mark_task_completed(task_id)

    message_label.configure(
        text=f"Task {task_id} marked as completed."
    )

    clear_input_fields()

    display_tasks()


def search_tasks():
    keyword = search_entry.get().strip()

    tasks = db_search_tasks(keyword)

    task_box.delete("1.0", "end")

    for task in tasks:
        display_task(task)


def filter_by_status(status):
    tasks = get_tasks()

    task_box.delete("1.0", "end")

    for task in tasks:

        if status == "All":
            display_task(task)

        elif status == "Completed" and task[2] == 1:
            display_task(task)

        elif status == "Pending" and task[2] == 0:
            display_task(task)


def sort_by_priority():
    tasks = get_tasks()

    priority_order = {
        "High": 1,
        "Medium": 2,
        "Low": 3
    }

    tasks.sort(
        key=lambda task:
        priority_order.get(task[4], 4)
    )

    task_box.delete("1.0", "end")

    for task in tasks:
        display_task(task)


def sort_by_due_date():
    tasks = get_tasks()

    tasks.sort(
        key=lambda task: (
            task[3] is None,
            task[3]
        )
    )

    task_box.delete("1.0", "end")

    for task in tasks:
        display_task(task)


def display_tasks():
    tasks = get_tasks()

    task_box.delete("1.0", "end")

    for task in tasks:
        display_task(task)


# =========================
# Application
# =========================

app = ctk.CTk()

app.title("My To-Do List")
app.geometry("1200x800")
app.minsize(1000, 700)

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")


# =========================
# Title
# =========================

title_label = ctk.CTkLabel(
    app,
    text="My To-Do List",
    font=("Arial", 32, "bold")
)

title_label.pack(
    pady=(20, 10)
)


# =========================
# Input Frame
# =========================

input_frame = ctk.CTkFrame(
    app,
    corner_radius=15
)

input_frame.pack(
    fill="x",
    padx=40,
    pady=10
)


input_frame.grid_columnconfigure(
    0,
    weight=1
)

input_frame.grid_columnconfigure(
    1,
    weight=1
)


section_label = ctk.CTkLabel(
    input_frame,
    text="Task Information",
    font=("Arial", 20, "bold")
)

section_label.grid(
    row=0,
    column=0,
    columnspan=2,
    pady=(15, 10)
)


task_id_entry = ctk.CTkEntry(
    input_frame,
    placeholder_text="Enter Task ID",
    width=300
)

task_id_entry.grid(
    row=1,
    column=0,
    columnspan=2,
    padx=10,
    pady=5
)


task_entry = ctk.CTkEntry(
    input_frame,
    placeholder_text="Enter Task Description",
    width=500
)

task_entry.grid(
    row=2,
    column=0,
    columnspan=2,
    padx=10,
    pady=5
)


due_date_entry = ctk.CTkEntry(
    input_frame,
    placeholder_text="Due Date (YYYY-MM-DD)",
    width=300
)

due_date_entry.grid(
    row=3,
    column=0,
    padx=10,
    pady=5
)


priority_entry = ctk.CTkComboBox(
    input_frame,
    values=[
        "Low",
        "Medium",
        "High"
    ],
    width=300
)

priority_entry.set("Medium")

priority_entry.grid(
    row=3,
    column=1,
    padx=10,
    pady=5
)


category_entry = ctk.CTkComboBox(
    input_frame,
    values=[
        "Programming",
        "University",
        "AI",
        "Personal",
        "Other"
    ],
    width=300
)

category_entry.set("Other")

category_entry.grid(
    row=4,
    column=0,
    columnspan=2,
    padx=10,
    pady=(5, 15)
)


# =========================
# Action Frame
# =========================

action_frame = ctk.CTkFrame(
    app,
    corner_radius=15
)

action_frame.pack(
    fill="x",
    padx=40,
    pady=5
)


add_button = ctk.CTkButton(
    action_frame,
    text="Add Task",
    width=200,
    height=40,
    corner_radius=10,
    command=add_task
)

add_button.pack(
    side="left",
    expand=True,
    padx=5,
    pady=10
)


update_button = ctk.CTkButton(
    action_frame,
    text="Update Task",
    width=200,
    height=40,
    corner_radius=10,
    command=update_task
)

update_button.pack(
    side="left",
    expand=True,
    padx=5,
    pady=10
)


delete_button = ctk.CTkButton(
    action_frame,
    text="Delete Task",
    width=200,
    height=40,
    corner_radius=10,
    command=delete_task
)

delete_button.pack(
    side="left",
    expand=True,
    padx=5,
    pady=10
)


complete_button = ctk.CTkButton(
    action_frame,
    text="Mark as Completed",
    width=200,
    height=40,
    corner_radius=10,
    command=complete_task
)

complete_button.pack(
    side="left",
    expand=True,
    padx=5,
    pady=10
)


# =========================
# Message
# =========================

message_label = ctk.CTkLabel(
    app,
    text="",
    font=("Arial", 14)
)

message_label.pack(
    pady=5
)


# =========================
# Search & Filter Frame
# =========================

search_frame = ctk.CTkFrame(
    app,
    corner_radius=15
)

search_frame.pack(
    fill="x",
    padx=40,
    pady=5
)


search_entry = ctk.CTkEntry(
    search_frame,
    placeholder_text="Search tasks",
    width=350
)

search_entry.pack(
    side="left",
    expand=True,
    padx=5,
    pady=10
)


search_button = ctk.CTkButton(
    search_frame,
    text="Search",
    width=130,
    height=40,
    corner_radius=10,
    command=search_tasks
)

search_button.pack(
    side="left",
    padx=5,
    pady=10
)


status_filter = ctk.CTkComboBox(
    search_frame,
    values=[
        "All",
        "Pending",
        "Completed"
    ],
    width=170
)

status_filter.set("All")

status_filter.pack(
    side="left",
    padx=5,
    pady=10
)


filter_button = ctk.CTkButton(
    search_frame,
    text="Filter",
    width=120,
    height=40,
    corner_radius=10,
    command=lambda:
    filter_by_status(status_filter.get())
)

filter_button.pack(
    side="left",
    padx=5,
    pady=10
)


priority_sort_button = ctk.CTkButton(
    search_frame,
    text="Sort Priority",
    width=140,
    height=40,
    corner_radius=10,
    command=sort_by_priority
)

priority_sort_button.pack(
    side="left",
    padx=5,
    pady=10
)


due_date_sort_button = ctk.CTkButton(
    search_frame,
    text="Sort by Date",
    width=140,
    height=40,
    corner_radius=10,
    command=sort_by_due_date
)

due_date_sort_button.pack(
    side="left",
    padx=5,
    pady=10
)


# =========================
# Tasks
# =========================

tasks_label = ctk.CTkLabel(
    app,
    text="Your Tasks",
    font=("Arial", 24, "bold")
)

tasks_label.pack(
    pady=(15, 5)
)


task_box = ctk.CTkTextbox(
    app,
    width=900,
    height=300,
    corner_radius=12,
    font=("Arial", 14)
)

task_box.pack(
    fill="both",
    expand=True,
    padx=40,
    pady=(5, 20)
)


# =========================
# Start
# =========================

display_tasks()

app.mainloop()
