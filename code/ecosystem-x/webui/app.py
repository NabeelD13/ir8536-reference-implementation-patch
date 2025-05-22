from flask import Flask, render_template, request, jsonify
import sqlite3
import os

app = Flask(__name__)
DB_PATH = "scripts.db"

def init_db():
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute('''CREATE TABLE IF NOT EXISTS scripts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            script_body TEXT NOT NULL,
            last_run TEXT
        )''')

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/scripts', methods=['GET', 'POST'])
def manage_scripts():
    with sqlite3.connect(DB_PATH) as conn:
        if request.method == 'POST':
            data = request.json
            conn.execute("INSERT INTO scripts (name, script_body) VALUES (?, ?)", (data['name'], data['script_body']))
            conn.commit()
            return jsonify({"status": "saved"})
        else:
            cursor = conn.execute("SELECT id, name, script_body FROM scripts")
            scripts = [{"id": row[0], "name": row[1], "script_body": row[2]} for row in cursor]
            return jsonify(scripts)

@app.route('/run/<int:script_id>', methods=['POST'])
def run_script(script_id):
    return jsonify({"status": f"Executed script {script_id} (mock response)"})

if __name__ == '__main__':
    init_db()
    app.run(host='0.0.0.0', port=5000)