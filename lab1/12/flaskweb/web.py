import json
from . import app, get_schedules, get_db_connection, put_data
from flask import send_from_directory, render_template, redirect, url_for, request, abort

@app.route('/js/<path:filename>')
def js_static(filename):
    return send_from_directory('../bootstrap/js', filename)

@app.route('/css/<path:filename>')
def css_static(filename):
    return send_from_directory('../bootstrap/css', filename)

@app.route('/fonts/<path:filename>')
def fonts_static(filename):
    return send_from_directory('../bootstrap/fonts', filename)

@app.route('/')
def home():
    data = get_schedules()
    row = json.loads(data) if data else None
    if row:
        return render_template('home.html', schedules=row)
    return "Ack! We have encountered an error..."

def toggle(numid):
    conn = get_db_connection()
    if not conn:
        return
    cur = conn.cursor()
    cur.execute("SELECT complete FROM schedule2 WHERE id=?", (numid,))
    row = cur.fetchone()
    if row:
        complete = 0 if row[0] == 1 else 1
        cur.execute("UPDATE schedule2 SET complete=? WHERE id=?", (complete, numid))
        conn.commit()
    cur.close()
    conn.close()

@app.route('/complete/<int:idnum>')
def finish(idnum):
    toggle(idnum)
    return redirect(url_for('scheduleone', idnum=idnum))

@app.route('/page/done')
def all_done():
    conn = get_db_connection()
    if not conn:
        return abort(500)
    cur = conn.cursor()
    cur.execute("SELECT COUNT(*) FROM schedule2")
    count = cur.fetchone()[0]
    cur.execute("SELECT COUNT(*) FROM schedule2 WHERE complete=1")
    complete_count = cur.fetchone()[0]
    cur.execute("SELECT COUNT(*) FROM schedule2 WHERE complete=0")
    uncomplete_count = cur.fetchone()[0]
    cur.close()
    conn.close()
    percentage = int(float(complete_count) / float(count) * 100) if count > 0 else 0
    return render_template('done.html',
        percentage=percentage, complete=complete_count,
        uncomplete=uncomplete_count)

@app.route('/page/<int:idnum>/description', methods=['POST'])
def submit_description(idnum):
    description = request.form.get('description')
    http_method = request.form.get('http_method')
    if http_method == "PUT":
        put_data(idnum, description=description)
    return redirect(url_for('scheduleone', idnum=idnum))

@app.route('/page/<int:idnum>')
def scheduleone(idnum):
    conn = get_db_connection()
    if not conn:
        return abort(500)
    cur = conn.cursor()
    cur.execute("SELECT id, name, deadline, description, complete FROM schedule2 WHERE id=?", (idnum,))
    row = cur.fetchone()
    cur.execute("SELECT COUNT(*) FROM schedule2")
    count = cur.fetchone()[0]
    cur.close()
    conn.close()
    prevlink = int(idnum) - 1 if int(idnum) >= 1 else 1
    nextlink = "done" if int(idnum) == count else int(idnum) + 1
    if row:
        schedule = {"id": row[0], "name": row[1], "deadline": str(row[2]), "description": row[3], "complete": row[4]}
        return render_template('scheduleitem.html',
            schedule=schedule, prevlink=prevlink, nextlink=nextlink)
    return abort(404, "Page not found")

@app.route('/add', methods=['POST'])
def add_schedule():
    name = request.form.get('name')
    deadline = request.form.get('deadline')
    description = request.form.get('description', '')
    conn = get_db_connection()
    if not conn:
        return abort(500)
    cur = conn.cursor()
    cur.execute("SELECT id FROM schedule2 ORDER BY id DESC LIMIT 1")
    row = cur.fetchone()
    id = (row[0] + 1) if row else 1
    cur.execute("INSERT INTO schedule2 (id, name, deadline, description, complete) VALUES (?, ?, ?, ?, ?)",
                (id, name, deadline, description, 0))
    conn.commit()
    cur.close()
    conn.close()
    return redirect(url_for('home'))

@app.route('/delete/<int:idnum>', methods=['POST'])
def delete_schedule_page(idnum):
    conn = get_db_connection()
    if not conn:
        return abort(500)
    cur = conn.cursor()
    cur.execute("DELETE FROM schedule2 WHERE id=?", (idnum,))
    conn.commit()
    cur.close()
    conn.close()
    return redirect(url_for('home'))