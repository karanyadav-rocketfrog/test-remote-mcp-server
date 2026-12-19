from fastmcp import FastMCP
import os
import sqlite3

DB_PATH = os.path.join(os.path.dirname(__file__), 'expense.db')
CATEGORY_PATH = os.path.join(os.path.dirname(__file__), 'categories.json')

mcp = FastMCP("ExpenseTracker")

def init_db():
    with sqlite3.connect(DB_PATH) as c:
        c.execute('''
            CREATE TABLE IF NOT EXISTS expenses (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                amount REAL NOT NULL,
                date TEXT NOT NULL,
                category TEXT NOT NULL,
                subcategory TEXT DEFAULT '',
                note TEXT DEFAULT ''
            )
        ''')

init_db()

@mcp.tool()
def add_expense(amount: float, date: str, category: str, subcategory: str = '', note: str = ''):
    """Add a new expense to the database."""
    with sqlite3.connect(DB_PATH) as c:
        curr = c.execute('''
            INSERT INTO expenses (amount, date, category, subcategory, note)
            VALUES (?, ?, ?, ?, ?)
        ''', (amount, date, category, subcategory, note))
    return {"status": "ok", "id": curr.lastrowid}

@mcp.tool()
def list_expenses(start_date: str = None, end_date: str = None):
    """List expenses within a date range"""
    with sqlite3.connect(DB_PATH) as c:
        curr = c.execute((""" SELECT * FROM expenses where date between ? and ? ORDER BY id ASC"""),(start_date, end_date))
        cols = [column[0] for column in curr.description]
        return [dict(zip(cols, row)) for row in curr.fetchall()]

@mcp.tool()
def summarize_expenses(start_date: str = None, end_date: str = None, category: str = None):
    """Summarize expenses by category within a date range"""
    with sqlite3.connect(DB_PATH) as c:
        if category:
            curr = c.execute((""" SELECT category, SUM(amount) as total FROM expenses where date between ? and ? and category = ? GROUP BY category"""),(start_date, end_date, category))
        else:
            curr = c.execute((""" SELECT category, SUM(amount) as total FROM expenses where date between ? and ? GROUP BY category"""),(start_date, end_date))
        cols = [column[0] for column in curr.description]
        return [dict(zip(cols, row)) for row in curr.fetchall()]

@mcp.resource("expnse://categories",mime_type="application/json")
def categories():
    """Return the categories from the JSON file."""
    with open(CATEGORY_PATH, 'r', encoding='utf-8') as f:
        return f.read()

if __name__ == "__main__":
    mcp.run(transport="http", host="0.0.0.0", port=8000)