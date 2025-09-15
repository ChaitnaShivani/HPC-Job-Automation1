# ui/dashboard.py - simple Flask dashboard
from flask import Flask, render_template_string
import sqlite3, os

TEMPLATE = """
<!doctype html>
<title>HPC Jobs Dashboard</title>
<h1>Jobs</h1>
<table border='1' cellpadding='6' cellspacing='0'>
<tr><th>ID</th><th>Name</th><th>Scheduler</th><th>Status</th><th>Created</th><th>Started</th><th>Finished</th><th>Output</th></tr>
{% for job in jobs %}
<tr>
  <td>{{job['id']}}</td>
  <td>{{job['job_name']}}</td>
  <td>{{job['scheduler']}}</td>
  <td>{{job['status']}}</td>
  <td>{{job['created_at']}}</td>
  <td>{{job['started_at']}}</td>
  <td>{{job['finished_at']}}</td>
  <td>{% if job['output_path'] %}<a href='/output/{{job['id']}}'>view</a>{% else %}-{% endif %}</td>
</tr>
{% endfor %}
</table>
"""

def create_app(db_path='jobs.db'):
    app = Flask(__name__)
    app.config['DB_PATH'] = db_path

    def query_jobs():
        conn = sqlite3.connect(db_path)
        conn.row_factory = sqlite3.Row
        rows = conn.execute('SELECT * FROM jobs ORDER BY id DESC').fetchall()
        conn.close()
        return rows

    @app.route('/')
    def index():
        jobs = query_jobs()
        return render_template_string(TEMPLATE, jobs=jobs)

    @app.route('/output/<int:job_id>')
    def output(job_id):
        conn = sqlite3.connect(db_path)
        row = conn.execute('SELECT output_path FROM jobs WHERE id=?', (job_id,)).fetchone()
        conn.close()
        if row and row[0] and os.path.exists(row[0]):
            with open(row[0], 'r', encoding='utf-8') as f:
                return '<pre>' + f.read() + '</pre>'
        return 'No output available.'

    return app