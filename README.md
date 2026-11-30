# My To-Do List

A task-management application built with Python, SQLite, CustomTkinter, and Flask. It includes a command-line interface, a desktop GUI, and a responsive web application.

## Features

- Create, view, update, delete, and complete tasks
- Reopen completed tasks
- Due dates, priority levels, and categories
- Search, filter, and sort in the CLI and desktop app
- Web dashboard and task-management table
- Progress overview and category/priority analytics
- Monthly calendar based on the current month
- Shared SQLite database for local interfaces

## Technology Stack

- Python 3.13
- Flask 3.1
- SQLite
- CustomTkinter
- HTML5 and CSS3
- Gunicorn for production web serving
- Git and GitHub

## Project Structure

```text
nasrrr/
├── todo.py
├── database.py
├── gui.py
├── tasks.db
├── requirements.txt
├── Procfile
├── render.yaml
├── README.md
└── web/
    ├── __init__.py
    ├── app.py
    └── templates/
        ├── index.html
        ├── manage.html
        ├── progress.html
        ├── categories.html
        └── calendar.html
```

## Run Locally

1. Install Python 3.13.
2. Open a terminal in the project folder.
3. Create and activate a virtual environment:

   ```bash
   python -m venv .venv
   ```

4. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

5. Start the web application:

   ```bash
   python -m web.app
   ```

6. Open `http://127.0.0.1:5000` in your browser.

## Web Pages

- `/` — Main Dashboard
- `/manage` — Manage Tasks
- `/progress` — Task Progress Overview
- `/categories` — Task Categories and Priority
- `/calendar` — Current-month task calendar

## Run the Desktop Application

```bash
python gui.py
```

## Run the Command-Line Application

```bash
python todo.py
```

## Deployment

The repository includes a `render.yaml` Blueprint for deploying the Flask web application on Render. Connect the GitHub repository to Render and create the service from the Blueprint.

The SQLite database file is intentionally excluded from Git. A hosted service needs a persistent disk or an external database if task data must survive service restarts and redeployments. Do not commit private environment variables or production secrets.

## Author

Nasr Hussein Alfakih
