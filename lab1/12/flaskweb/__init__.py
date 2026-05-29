import json
import mariadb
from flask import Flask, request, url_for, render_template, abort, jsonify, make_response, redirect, send_from_directory

app = Flask(__name__)

def get_db_connection():
    try:
        conn = mariadb.connect(
            host="127.0.0.1",
            user="leeseungmin",
            password="1234",
            database="ch4",
            port=3306
        )
        return conn
    except mariadb.Error as e:
        print(f"Error connecting to MariaDB: {e}")
        return None

def get_schedules():
    conn = get_db_connection()
    if not conn:
        return None
    cur = conn.cursor()
    cur.execute("SELECT id, name, deadline, description, complete FROM schedule2")
    results = []
    for row in cur.fetchall():
        results.append({
            "id": row[0],
            "name": row[1],
            "deadline": str(row[2]),
            "description": row[3],
            "complete": row[4]
        })
    cur.close()
    conn.close()
    return json.dumps(results)

def put_data(numid, **kwargs):
    conn = get_db_connection()
    if not conn:
        return abort(500)
    cur = conn.cursor()
    for key, value in kwargs.items():
        cur.execute(f"UPDATE schedule2 SET {key}=? WHERE id=?", (value, numid))
    conn.commit()
    cur.execute("SELECT id, name, deadline, description, complete FROM schedule2 WHERE id=?", (numid,))
    row = cur.fetchone()
    cur.close()
    conn.close()
    if row:
        return jsonify({"id": row[0], "name": row[1], "deadline": str(row[2]), "description": row[3], "complete": row[4]})
    return abort(404, "Data not found")

@app.route('/schedule', methods=['GET'])
def schedules():
    return jsonify(get_schedules())

@app.route('/schedule', methods=['POST'])
def create_schedule():
    if not request.json or not 'name' in request.json:
        abort(400)
    conn = get_db_connection()
    if not conn:
        return abort(500)
    cur = conn.cursor()
    import datetime
    deadline = str(datetime.datetime.now() + datetime.timedelta(days=request.json.get('deadline', 0)))
    cur.execute("SELECT id FROM schedule2 ORDER BY id DESC LIMIT 1")
    row = cur.fetchone()
    id = (row[0] + 1) if row else 1
    description = request.json.get('description', '')
    cur.execute("INSERT INTO schedule2 (id, name, deadline, description, complete) VALUES (?, ?, ?, ?, ?)",
                (id, request.json['name'], deadline, description, 0))
    conn.commit()
    cur.close()
    conn.close()
    return make_response(jsonify({"id": id, "name": request.json['name'], "deadline": deadline, "description": description, "complete": 0}))

@app.route('/schedule/<int:idnum>', methods=['GET'])
def schedule(idnum):
    conn = get_db_connection()
    if not conn:
        return abort(500)
    cur = conn.cursor()
    cur.execute("SELECT id, name, deadline, description, complete FROM schedule2 WHERE id=?", (idnum,))
    row = cur.fetchone()
    cur.close()
    conn.close()
    if row:
        return jsonify({"id": row[0], "name": row[1], "deadline": str(row[2]), "description": row[3], "complete": row[4]})
    return abort(404, "Page not found")

@app.route('/schedule/<int:idnum>', methods=['DELETE'])
def delete_schedule(idnum):
    conn = get_db_connection()
    if not conn:
        return abort(500)
    cur = conn.cursor()
    cur.execute("DELETE FROM schedule22 WHERE id=?", (idnum,))
    conn.commit()
    cur.close()
    conn.close()
    return ''

@app.route('/schedule/<int:idnum>/name', methods=['PUT'])
def put_name(idnum):
    if not request.json or not 'name' in request.json:
        abort(400)
    return put_data(idnum, name=request.json['name'])

@app.route('/schedule/<int:idnum>/description', methods=['PUT'])
def put_description(idnum):
    if not request.json or not 'description' in request.json:
        abort(400)
    return put_data(idnum, description=request.json['description'])

@app.route('/schedule/<int:idnum>/deadline', methods=['PUT'])
def put_deadline(idnum):
    if not request.json or not 'deadline' in request.json:
        abort(400)
    import datetime
    deadline = datetime.datetime.strptime(request.json.get('deadline',
        str(datetime.datetime.now())), "%d/%m/%y %H:%M")
    return put_data(idnum, deadline=deadline)

@app.route('/schedule/<int:idnum>/complete', methods=['PUT'])
def put_complete(idnum):
    conn = get_db_connection()
    if not conn:
        return abort(500)
    cur = conn.cursor()
    cur.execute("SELECT complete FROM schedule2 WHERE id=?", (idnum,))
    row = cur.fetchone()
    cur.close()
    conn.close()
    if row:
        complete = 0 if row[0] == 1 else 1
        return put_data(idnum, complete=complete)
    return abort(404, "Data not found")

from . import web