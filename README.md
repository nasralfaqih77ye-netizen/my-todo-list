# My To-Do List

A task-management application built with Python, SQLite, PostgreSQL, CustomTkinter, and Flask. It includes a command-line interface, a desktop GUI, and a multi-user web application.

## Features

- User registration, sign-in, and sign-out for the web application
- Password hashing using Werkzeug's scrypt password-hashing support
- Per-user task ownership and database-level filtering in web routes
- Create, view, update, delete, complete, and reopen tasks
- Due dates, priority levels, and categories
- Search, filter, and sort in the CLI and desktop app
- Web dashboard and task-management table
- Progress overview and category/priority analytics
- Monthly calendar based on the current month
- CSRF protection, secure session-cookie settings, security headers, and rate limits

## Technology Stack

- Python 3.13
- Flask 3.1 and Flask-Limiter
- SQLite for local CLI and desktop usage
- PostgreSQL (Neon) for hosted web usage
- psycopg 3
- CustomTkinter
- HTML5, CSS3, and Jinja2
- Gunicorn for production web serving
- Git and GitHub

## Project Structure

\`\`\`text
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
        ├── calendar.html
        ├── login.html
        ├── register.html
        └── logout.html
\`\`\`

## Run Locally

1. Install Python 3.13.
2. Open a terminal in the project folder.
3. Create and activate a virtual environment:

   \`\`\`bash
   python -m venv .venv
   \`\`\`

4. Install dependencies:

   \`\`\`bash
   pip install -r requirements.txt
   \`\`\`

5. Set a private development secret key (PowerShell example):

   \`\`\`powershell
   $env:SECRET_KEY = "replace-with-a-long-random-secret"
   \`\`\`

6. Start the web application:

   \`\`\`bash
   python -m web.app
   \`\`\`

7. Open \`http://127.0.0.1:5000/register\` to create an account.

For hosted use, configure \`SECRET_KEY\` and \`DATABASE_URL\` as private environment variables. Never commit production secrets or database connection strings.

## Web Pages

- \`/register\` — Create an account
- \`/login\` — Sign in
- \`/logout\` — Sign out confirmation
- \`/\` — Main Dashboard (sign-in required)
- \`/manage\` — Manage Tasks
- \`/progress\` — Task Progress Overview
- \`/categories\` — Task Categories and Priority
- \`/calendar\` — Current-month task calendar

Each web task is associated with the signed-in user's ID. Task reads and mutations are scoped to that owner. Existing unassigned tasks are assigned to the first account created after the schema migration; later accounts do not inherit another user's tasks.

## Run the Desktop Application

\`\`\`bash
python gui.py
\`\`\`

## Run the Command-Line Application

\`\`\`bash
python todo.py
\`\`\`

The CLI and desktop application continue to use the local SQLite database independently of web account sessions.

## Deployment

The repository includes a \`render.yaml\` Blueprint for deploying the Flask web application on Render. Configure \`SECRET_KEY\` and \`DATABASE_URL\` in the Render service's private environment variables. The web service uses PostgreSQL when \`DATABASE_URL\` is configured and SQLite for local development.

For production, use a strong unique secret key, HTTPS, database backups, and an appropriate persistent rate-limit storage backend if the application is scaled across multiple workers or instances.

## Author

Nasr Hussein Alfakih
