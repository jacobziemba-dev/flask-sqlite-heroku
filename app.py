import os
import sqlite3
from datetime import datetime
from flask import Flask, render_template, request, jsonify

app = Flask(__name__)
app.config['DATABASE'] = 'app.db'

def get_db_connection():
      """Get database connection"""
      conn = sqlite3.connect(app.config['DATABASE'])
      conn.row_factory = sqlite3.Row
      return conn

def init_db():
      """Initialize the database"""
      conn = get_db_connection()
      c = conn.cursor()
      c.execute('''
          CREATE TABLE IF NOT EXISTS tasks (
              id INTEGER PRIMARY KEY AUTOINCREMENT,
              title TEXT NOT NULL,
              completed INTEGER DEFAULT 0,
              created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
          )
      ''')
      conn.commit()
      conn.close()

@app.route('/')
def index():
      """Serve the main page"""
      return render_template('index.html')

@app.route('/api/tasks', methods=['GET'])
def get_tasks():
      """Get all tasks"""
      conn = get_db_connection()
      tasks = conn.execute('SELECT * FROM tasks ORDER BY created_at DESC').fetchall()
      conn.close()
      return jsonify([dict(task) for task in tasks])

@app.route('/api/tasks', methods=['POST'])
def create_task():
      """Create a new task"""
      data = request.get_json()
      title = data.get('title', '').strip()

    if not title:
              return jsonify({'error': 'Title is required'}), 400

    conn = get_db_connection()
    conn.execute('INSERT INTO tasks (title) VALUES (?)', (title,))
    conn.commit()
    task = conn.execute('SELECT * FROM tasks ORDER BY id DESC LIMIT 1').fetchone()
    conn.close()

    return jsonify(dict(task)), 201

@app.route('/api/tasks/<int:task_id>', methods=['PUT'])
def update_task(task_id):
      """Update a task"""
      data = request.get_json()
      completed = data.get('completed')

    conn = get_db_connection()
    conn.execute('UPDATE tasks SET completed = ? WHERE id = ?', (completed, task_id))
    conn.commit()
    task = conn.execute('SELECT * FROM tasks WHERE id = ?', (task_id,)).fetchone()
    conn.close()

    return jsonify(dict(task))

@app.route('/api/tasks/<int:task_id>', methods=['DELETE'])
def delete_task(task_id):
      """Delete a task"""
      conn = get_db_connection()
      conn.execute('DELETE FROM tasks WHERE id = ?', (task_id,))
      conn.commit()
      conn.close()

    return jsonify({'success': True}), 204

if __name__ == '__main__':
      init_db()
      port = int(os.environ.get('PORT', 5000))
      app.run(host='0.0.0.0', port=port, debug=False)
