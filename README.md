# Konbini (Convenience Store) Management System
Python (frontend) + MySQL/MariaDB (backend).

## Files
- `setup.sql` - creates the database (4 tables) and sample data
- `store.py`  - the whole project (terminal menu). Works on its own.
- `gui.py`    - OPTIONAL Tkinter screen. Independent: delete it and nothing breaks.

## Setup (Codespaces / Linux)
    sudo apt update && sudo apt install -y mariadb-server
    sudo service mariadb start
    sudo mysql < setup.sql
    pip install mysql-connector-python

## Run
    python store.py     # main project
    python gui.py       # optional, needs a screen

## Logins
alex / store123   or   maria / store123
