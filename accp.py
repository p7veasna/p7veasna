from flask import Flask, render_template, request, redirect, jsonify
import sqlite3

app = Flask(__name__)

# បង្កើត Database និង Table ប្រសិនបើមិនទាន់មាន
def init_db():
    conn = sqlite3.connect('cyber_crime_web.db')
    cursor = conn.cursor()
    # តារាងបណ្តឹង
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS complaints (
            id TEXT PRIMARY KEY,
            complainant_id TEXT,
            date_filed TEXT,
            time_filed TEXT,
            crime_type TEXT,
            officer_name TEXT,
            investigation_process TEXT,
            target_unit TEXT,
            remarks TEXT
        )
    ''')
    # តារាងបុគ្គល (ប្តូរ id ទៅជា TEXT ដើម្បីដាក់ PS...)
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS person (
            id TEXT PRIMARY KEY,
            full_name TEXT NOT NULL,
            gender TEXT,
            nationality TEXT,
            dob TEXT,
            address TEXT,
            occupation TEXT,
            id_card_number TEXT,
            phone_number TEXT
        )
    ''')
    conn.commit()
    conn.close()

# មុខងារបង្កើត ID សម្រាប់បណ្តឹង (ឧ. 20240520001)
def generate_complaint_id(date_input):
    try:
        date_prefix = date_input.replace('-', '')
        conn = sqlite3.connect('cyber_crime_web.db')
        cursor = conn.cursor()
        cursor.execute("SELECT id FROM complaints WHERE id LIKE ? ORDER BY id DESC LIMIT 1", (date_prefix + '%',))
        last_record = cursor.fetchone()
        conn.close()
        new_num = str(int(last_record[0][-3:]) + 1).zfill(3) if last_record else "001"
        return date_prefix + new_num
    except: return None

# មុខងារបង្កើត ID សម្រាប់បុគ្គល (ឧ. PS19900101001)
def generate_person_id(dob_input):
    try:
        date_prefix = "PS" + dob_input.replace('-', '')
        conn = sqlite3.connect('cyber_crime_web.db')
        cursor = conn.cursor()
        cursor.execute("SELECT id FROM person WHERE id LIKE ? ORDER BY id DESC LIMIT 1", (date_prefix + '%',))
        last_record = cursor.fetchone()
        conn.close()
        new_num = str(int(last_record[0][-3:]) + 1).zfill(3) if last_record else "001"
        return date_prefix + new_num
    except: return None

@app.route('/')
def index():
    conn = sqlite3.connect('cyber_crime_web.db')
    cursor = conn.cursor()
    # ប្រើ JOIN ដើម្បីទាញយក full_name ពីតារាង person តាមរយៈ complainant_id
    query = '''
        SELECT c.*, p.full_name 
        FROM complaints c
        LEFT JOIN person p ON c.complainant_id = p.id
        ORDER BY c.id DESC
    '''
    cursor.execute(query)
    rows = cursor.fetchall()
    conn.close()
    return render_template('index.html', complaints=rows)

@app.route('/add', methods=['POST'])
def add():
    date_filed = request.form.get('date_filed')
    new_id = generate_complaint_id(date_filed)
    if not new_id: return "Error generating ID", 400

    conn = sqlite3.connect('cyber_crime_web.db')
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO complaints (id, complainant_id, date_filed, time_filed, crime_type, officer_name, investigation_process, target_unit, remarks)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    ''', (new_id, request.form.get('complainant_id'), date_filed, request.form.get('time_filed'), 
          request.form.get('crime_type'), request.form.get('officer_name'), 
          request.form.get('process'), request.form.get('unit'), request.form.get('remarks')))
    conn.commit()
    conn.close()
    return redirect('/')

@app.route('/get_persons')
def get_persons():
    conn = sqlite3.connect('cyber_crime_web.db')
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM person")
    rows = cursor.fetchall()
    conn.close()
    return jsonify([{"id":r[0],"full_name":r[1],"gender":r[2],"nationality":r[3],"dob":r[4],"address":r[5],"occupation":r[6],"id_card_number":r[7],"phone_number":r[8]} for r in rows])

@app.route('/add_person', methods=['POST'])
def add_person():
    dob = request.form.get('dob')
    p_id = generate_person_id(dob)
    
    conn = sqlite3.connect('cyber_crime_web.db')
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO person (id, full_name, gender, nationality, dob, address, occupation, id_card_number, phone_number)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    ''', (p_id, request.form.get('full_name'), request.form.get('gender'), request.form.get('nationality'), 
          dob, request.form.get('address'), request.form.get('occupation'), request.form.get('id_card'), request.form.get('phone')))
    conn.commit()
    conn.close()
    return redirect('/')

@app.route('/edit/<id>')
def edit(id):
    conn = sqlite3.connect('cyber_crime_web.db')
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM complaints WHERE id = ?", (id,))
    data = cursor.fetchone()
    conn.close()
    return render_template('edit.html', complaint=data) if data else ("Not Found", 404)

@app.route('/update/<id>', methods=['POST'])
def update(id):
    conn = sqlite3.connect('cyber_crime_web.db')
    cursor = conn.cursor()
    cursor.execute('''
        UPDATE complaints SET complainant_id=?, date_filed=?, time_filed=?, crime_type=?, 
        officer_name=?, investigation_process=?, target_unit=?, remarks=? WHERE id=?
    ''', (request.form.get('complainant_id'), request.form.get('date_filed'), request.form.get('time_filed'),
          request.form.get('crime_type'), request.form.get('officer_name'), 
          request.form.get('process'), request.form.get('unit'), request.form.get('remarks'), id))
    conn.commit()
    conn.close()
    return redirect('/')

@app.route('/delete/<id>')
def delete(id):
    conn = sqlite3.connect('cyber_crime_web.db')
    cursor = conn.cursor()
    cursor.execute("DELETE FROM complaints WHERE id=?", (id,))
    conn.commit()
    conn.close()
    return redirect('/')

if __name__ == '__main__':
    init_db()
    app.run(host='0.0.0.0', port=5001, debug=True)