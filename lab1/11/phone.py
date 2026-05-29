from flask import Flask, request, jsonify, render_template
import mariadb
import sys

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

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/contacts', methods=['GET', 'POST', 'PUT', 'DELETE'])
def manage_contacts():
    conn = get_db_connection()
    if not conn:
        return jsonify({"status": "error", "message": "DB 연결 실패"}), 500
        
    cur = conn.cursor()

    try:
        if request.method == 'GET':
            # 전체 조회
            cur.execute("SELECT id, name, birth, gender, phone FROM student")
            contacts = []
            for row in cur.fetchall():
                contacts.append({"id": row[0], "name": row[1], "birth": str(row[2]), "gender": row[3], "phone": row[4]})
            return jsonify(contacts)

        elif request.method == 'POST':
            # 추가
            data = request.json
            cur.execute("INSERT INTO student (id, name, birth, gender, phone) VALUES (?, ?, ?, ?, ?)",
                        (data['id'], data['name'], data['birth'], data['gender'], data['phone']))
            conn.commit()
            return jsonify({"status": "success", "message": "추가 완료"})

        elif request.method == 'PUT':
            # 전화번호 수정
            data = request.json
            cur.execute("UPDATE student SET phone=? WHERE id=?", (data['phone'], data['id']))
            conn.commit()
            return jsonify({"status": "success", "message": "수정 완료"})

        elif request.method == 'DELETE':
            # 삭제
            data = request.json
            cur.execute("DELETE FROM student WHERE id=?", (data['id'],))
            conn.commit()
            return jsonify({"status": "success", "message": "삭제 완료"})

    except mariadb.Error as e:
        return jsonify({"status": "error", "message": str(e)}), 500
    finally:
        cur.close()
        conn.close()

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)