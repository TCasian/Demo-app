from flask import Flask, render_template, request, redirect, url_for, jsonify
import sqlite3
import os
from datetime import datetime

app = Flask(__name__)
DB_PATH = os.path.join(os.path.dirname(__file__), 'budget.db')

def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    with get_db() as conn:
        conn.executescript('''
            CREATE TABLE IF NOT EXISTS categories (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                type TEXT NOT NULL CHECK(type IN ('entrata','uscita')),
                color TEXT DEFAULT '#6366f1'
            );
            CREATE TABLE IF NOT EXISTS subcategories (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                category_id INTEGER NOT NULL,
                name TEXT NOT NULL,
                FOREIGN KEY (category_id) REFERENCES categories(id) ON DELETE CASCADE
            );
            CREATE TABLE IF NOT EXISTS transactions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                date TEXT NOT NULL,
                amount REAL NOT NULL,
                description TEXT,
                type TEXT NOT NULL CHECK(type IN ('entrata','uscita')),
                category_id INTEGER,
                subcategory_id INTEGER,
                FOREIGN KEY (category_id) REFERENCES categories(id),
                FOREIGN KEY (subcategory_id) REFERENCES subcategories(id)
            );
        ''')
        # Insert default categories if empty
        cur = conn.execute('SELECT COUNT(*) FROM categories')
        if cur.fetchone()[0] == 0:
            defaults = [
                ('Stipendio', 'entrata', '#10b981'),
                ('Freelance', 'entrata', '#06b6d4'),
                ('Investimenti', 'entrata', '#8b5cf6'),
                ('Altro (entrata)', 'entrata', '#f59e0b'),
                ('Casa', 'uscita', '#ef4444'),
                ('Alimentari', 'uscita', '#f97316'),
                ('Trasporti', 'uscita', '#eab308'),
                ('Salute', 'uscita', '#ec4899'),
                ('Svago', 'uscita', '#6366f1'),
                ('Abbonamenti', 'uscita', '#14b8a6'),
                ('Altro (uscita)', 'uscita', '#94a3b8'),
            ]
            conn.executemany('INSERT INTO categories (name, type, color) VALUES (?,?,?)', defaults)

init_db()

@app.route('/')
def index():
    now = datetime.now()
    return redirect(url_for('dashboard', year=now.year, month=now.month))

@app.route('/dashboard/<int:year>/<int:month>')
def dashboard(year, month):
    with get_db() as conn:
        # Summary for selected month
        transactions = conn.execute('''
            SELECT t.*, c.name as cat_name, c.color, c.type as cat_type,
                   s.name as subcat_name
            FROM transactions t
            LEFT JOIN categories c ON t.category_id = c.id
            LEFT JOIN subcategories s ON t.subcategory_id = s.id
            WHERE strftime('%Y', t.date) = ? AND strftime('%m', t.date) = ?
            ORDER BY t.date DESC
        ''', (str(year), f'{month:02d}')).fetchall()

        totale_entrate = sum(t['amount'] for t in transactions if t['type'] == 'entrata')
        totale_uscite = sum(t['amount'] for t in transactions if t['type'] == 'uscita')

        # Monthly summary for the year (chart data)
        monthly = conn.execute('''
            SELECT strftime('%m', date) as month,
                   SUM(CASE WHEN type='entrata' THEN amount ELSE 0 END) as entrate,
                   SUM(CASE WHEN type='uscita' THEN amount ELSE 0 END) as uscite
            FROM transactions
            WHERE strftime('%Y', date) = ?
            GROUP BY month ORDER BY month
        ''', (str(year),)).fetchall()

        # Category breakdown for uscite
        cat_breakdown = conn.execute('''
            SELECT c.name, c.color, SUM(t.amount) as total
            FROM transactions t
            JOIN categories c ON t.category_id = c.id
            WHERE t.type = 'uscita'
              AND strftime('%Y', t.date) = ?
              AND strftime('%m', t.date) = ?
            GROUP BY c.id ORDER BY total DESC
        ''', (str(year), f'{month:02d}')).fetchall()

        categories = conn.execute('SELECT * FROM categories ORDER BY type, name').fetchall()

    months_it = ['','Gennaio','Febbraio','Marzo','Aprile','Maggio','Giugno',
                 'Luglio','Agosto','Settembre','Ottobre','Novembre','Dicembre']

    return render_template('index.html',
        year=year, month=month, months_it=months_it,
        transactions=transactions, categories=categories,
        totale_entrate=totale_entrate, totale_uscite=totale_uscite,
        saldo=totale_entrate - totale_uscite,
        monthly=monthly, cat_breakdown=cat_breakdown,
        current_month_name=months_it[month]
    )

@app.route('/add_transaction', methods=['POST'])
def add_transaction():
    data = request.form
    year = data.get('year', datetime.now().year)
    month = data.get('month', datetime.now().month)
    with get_db() as conn:
        conn.execute('''
            INSERT INTO transactions (date, amount, description, type, category_id, subcategory_id)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (
            data['date'],
            float(data['amount']),
            data.get('description',''),
            data['type'],
            data.get('category_id') or None,
            data.get('subcategory_id') or None
        ))
    return redirect(url_for('dashboard', year=year, month=month))

@app.route('/delete_transaction/<int:tid>/<int:year>/<int:month>')
def delete_transaction(tid, year, month):
    with get_db() as conn:
        conn.execute('DELETE FROM transactions WHERE id=?', (tid,))
    return redirect(url_for('dashboard', year=year, month=month))

@app.route('/categories')
def categories():
    with get_db() as conn:
        cats = conn.execute('SELECT * FROM categories ORDER BY type, name').fetchall()
        subcats = conn.execute('SELECT s.*, c.name as cat_name FROM subcategories s JOIN categories c ON s.category_id=c.id ORDER BY c.name, s.name').fetchall()
    return render_template('categories.html', categories=cats, subcategories=subcats)

@app.route('/add_category', methods=['POST'])
def add_category():
    data = request.form
    with get_db() as conn:
        conn.execute('INSERT INTO categories (name, type, color) VALUES (?,?,?)',
                     (data['name'], data['type'], data.get('color','#6366f1')))
    return redirect(url_for('categories'))

@app.route('/delete_category/<int:cid>')
def delete_category(cid):
    with get_db() as conn:
        conn.execute('DELETE FROM categories WHERE id=?', (cid,))
    return redirect(url_for('categories'))

@app.route('/add_subcategory', methods=['POST'])
def add_subcategory():
    data = request.form
    with get_db() as conn:
        conn.execute('INSERT INTO subcategories (category_id, name) VALUES (?,?)',
                     (data['category_id'], data['name']))
    return redirect(url_for('categories'))

@app.route('/delete_subcategory/<int:sid>')
def delete_subcategory(sid):
    with get_db() as conn:
        conn.execute('DELETE FROM subcategories WHERE id=?', (sid,))
    return redirect(url_for('categories'))

@app.route('/api/subcategories/<int:cat_id>')
def api_subcategories(cat_id):
    with get_db() as conn:
        subs = conn.execute('SELECT * FROM subcategories WHERE category_id=?', (cat_id,)).fetchall()
    return jsonify([dict(s) for s in subs])

@app.route('/annual/<int:year>')
def annual(year):
    with get_db() as conn:
        monthly = conn.execute('''
            SELECT strftime('%m', date) as month,
                   SUM(CASE WHEN type='entrata' THEN amount ELSE 0 END) as entrate,
                   SUM(CASE WHEN type='uscite' THEN amount ELSE 0 END) as uscite,
                   SUM(CASE WHEN type='entrata' THEN amount ELSE -amount END) as saldo
            FROM transactions
            WHERE strftime('%Y', date) = ?
            GROUP BY month ORDER BY month
        ''', (str(year),)).fetchall()

        annual_totals = conn.execute('''
            SELECT SUM(CASE WHEN type='entrata' THEN amount ELSE 0 END) as tot_entrate,
                   SUM(CASE WHEN type='uscita' THEN amount ELSE 0 END) as tot_uscite
            FROM transactions WHERE strftime('%Y', date) = ?
        ''', (str(year),)).fetchone()

    months_it = ['','Gennaio','Febbraio','Marzo','Aprile','Maggio','Giugno',
                 'Luglio','Agosto','Settembre','Ottobre','Novembre','Dicembre']
    return render_template('annual.html', year=year, monthly=monthly,
                           months_it=months_it, annual_totals=annual_totals)

if __name__ == '__main__':
    app.run(debug=True)
