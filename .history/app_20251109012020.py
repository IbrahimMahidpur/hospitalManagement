from flask import Flask, render_template, request, redirect, url_for, flash
import mysql.connector

app = Flask(__name__)
app.secret_key = 'your_secret_key'

# MySQL configuration
DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',
    'password': 'yourpassword',  # Change this to your MySQL password
    'database': 'hospital_db'
}

def get_db_connection():
    return mysql.connector.connect(**DB_CONFIG)

# Home route
def home():
    return render_template('index.html')
app.route('/')(home)

# -------------------- PATIENTS --------------------
@app.route('/patients')
def view_patients():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute('SELECT * FROM patients')
    patients = cursor.fetchall()
    conn.close()
    return render_template('patients.html', patients=patients)

@app.route('/add_patient', methods=['GET', 'POST'])
def add_patient():
    if request.method == 'POST':
        name = request.form['name']
        age = request.form['age']
        gender = request.form['gender']
        contact = request.form['contact']
        address = request.form['address']
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute('INSERT INTO patients (name, age, gender, contact, address) VALUES (%s, %s, %s, %s, %s)',
                       (name, age, gender, contact, address))
        conn.commit()
        conn.close()
        flash('Patient added successfully!')
        return redirect(url_for('view_patients'))
    return render_template('add_patient.html')

@app.route('/edit_patient/<int:patient_id>', methods=['GET', 'POST'])
def edit_patient(patient_id):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    if request.method == 'POST':
        name = request.form['name']
        age = request.form['age']
        gender = request.form['gender']
        contact = request.form['contact']
        address = request.form['address']
        cursor.execute('UPDATE patients SET name=%s, age=%s, gender=%s, contact=%s, address=%s WHERE patient_id=%s',
                       (name, age, gender, contact, address, patient_id))
        conn.commit()
        conn.close()
        flash('Patient updated successfully!')
        return redirect(url_for('view_patients'))
    cursor.execute('SELECT * FROM patients WHERE patient_id=%s', (patient_id,))
    patient = cursor.fetchone()
    conn.close()
    return render_template('edit_patient.html', patient=patient)

@app.route('/delete_patient/<int:patient_id>')
def delete_patient(patient_id):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('DELETE FROM patients WHERE patient_id=%s', (patient_id,))
    conn.commit()
    conn.close()
    flash('Patient deleted successfully!')
    return redirect(url_for('view_patients'))

# -------------------- DOCTORS --------------------
@app.route('/doctors')
def view_doctors():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute('SELECT * FROM doctors')
    doctors = cursor.fetchall()
    conn.close()
    return render_template('doctors.html', doctors=doctors)

@app.route('/add_doctor', methods=['GET', 'POST'])
def add_doctor():
    if request.method == 'POST':
        name = request.form['name']
        specialization = request.form['specialization']
        phone = request.form['phone']
        email = request.form['email']
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute('INSERT INTO doctors (name, specialization, phone, email) VALUES (%s, %s, %s, %s)',
                       (name, specialization, phone, email))
        conn.commit()
        conn.close()
        flash('Doctor added successfully!')
        return redirect(url_for('view_doctors'))
    return render_template('add_doctor.html')

@app.route('/edit_doctor/<int:doctor_id>', methods=['GET', 'POST'])
def edit_doctor(doctor_id):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    if request.method == 'POST':
        name = request.form['name']
        specialization = request.form['specialization']
        phone = request.form['phone']
        email = request.form['email']
        cursor.execute('UPDATE doctors SET name=%s, specialization=%s, phone=%s, email=%s WHERE doctor_id=%s',
                       (name, specialization, phone, email, doctor_id))
        conn.commit()
        conn.close()
        flash('Doctor updated successfully!')
        return redirect(url_for('view_doctors'))
    cursor.execute('SELECT * FROM doctors WHERE doctor_id=%s', (doctor_id,))
    doctor = cursor.fetchone()
    conn.close()
    return render_template('edit_doctor.html', doctor=doctor)

@app.route('/delete_doctor/<int:doctor_id>')
def delete_doctor(doctor_id):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('DELETE FROM doctors WHERE doctor_id=%s', (doctor_id,))
    conn.commit()
    conn.close()
    flash('Doctor deleted successfully!')
    return redirect(url_for('view_doctors'))

# -------------------- APPOINTMENTS --------------------
@app.route('/appointments')
def view_appointments():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute('''SELECT a.*, p.name as patient_name, d.name as doctor_name FROM appointments a
                      JOIN patients p ON a.patient_id = p.patient_id
                      JOIN doctors d ON a.doctor_id = d.doctor_id''')
    appointments = cursor.fetchall()
    conn.close()
    return render_template('appointments.html', appointments=appointments)

@app.route('/add_appointment', methods=['GET', 'POST'])
def add_appointment():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute('SELECT patient_id, name FROM patients')
    patients = cursor.fetchall()
    cursor.execute('SELECT doctor_id, name FROM doctors')
    doctors = cursor.fetchall()
    if request.method == 'POST':
        patient_id = request.form['patient_id']
        doctor_id = request.form['doctor_id']
        date = request.form['date']
        time = request.form['time']
        status = request.form['status']
        cursor2 = conn.cursor()
        cursor2.execute('INSERT INTO appointments (patient_id, doctor_id, date, time, status) VALUES (%s, %s, %s, %s, %s)',
                        (patient_id, doctor_id, date, time, status))
        conn.commit()
        conn.close()
        flash('Appointment scheduled!')
        return redirect(url_for('view_appointments'))
    conn.close()
    return render_template('add_appointment.html', patients=patients, doctors=doctors)

@app.route('/edit_appointment/<int:appointment_id>', methods=['GET', 'POST'])
def edit_appointment(appointment_id):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute('SELECT * FROM appointments WHERE appointment_id=%s', (appointment_id,))
    appointment = cursor.fetchone()
    cursor.execute('SELECT patient_id, name FROM patients')
    patients = cursor.fetchall()
    cursor.execute('SELECT doctor_id, name FROM doctors')
    doctors = cursor.fetchall()
    if request.method == 'POST':
        patient_id = request.form['patient_id']
        doctor_id = request.form['doctor_id']
        date = request.form['date']
        time = request.form['time']
        status = request.form['status']
        cursor2 = conn.cursor()
        cursor2.execute('UPDATE appointments SET patient_id=%s, doctor_id=%s, date=%s, time=%s, status=%s WHERE appointment_id=%s',
                        (patient_id, doctor_id, date, time, status, appointment_id))
        conn.commit()
        conn.close()
        flash('Appointment updated!')
        return redirect(url_for('view_appointments'))
    conn.close()
    return render_template('edit_appointment.html', appointment=appointment, patients=patients, doctors=doctors)

@app.route('/delete_appointment/<int:appointment_id>')
def delete_appointment(appointment_id):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('DELETE FROM appointments WHERE appointment_id=%s', (appointment_id,))
    conn.commit()
    conn.close()
    flash('Appointment cancelled!')
    return redirect(url_for('view_appointments'))

# -------------------- BILLING --------------------
@app.route('/billing')
def view_billing():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute('''SELECT b.*, a.date, a.time, p.name as patient_name, d.name as doctor_name FROM billing b
                      JOIN appointments a ON b.appointment_id = a.appointment_id
                      JOIN patients p ON a.patient_id = p.patient_id
                      JOIN doctors d ON a.doctor_id = d.doctor_id''')
    bills = cursor.fetchall()
    conn.close()
    return render_template('billing.html', bills=bills)

@app.route('/add_bill', methods=['GET', 'POST'])
def add_bill():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute('''SELECT a.appointment_id, p.name as patient_name, d.name as doctor_name, a.date FROM appointments a
                      JOIN patients p ON a.patient_id = p.patient_id
                      JOIN doctors d ON a.doctor_id = d.doctor_id''')
    appointments = cursor.fetchall()
    if request.method == 'POST':
        appointment_id = request.form['appointment_id']
        amount = request.form['amount']
        payment_status = request.form['payment_status']
        cursor2 = conn.cursor()
        cursor2.execute('INSERT INTO billing (appointment_id, amount, payment_status) VALUES (%s, %s, %s)',
                        (appointment_id, amount, payment_status))
        conn.commit()
        conn.close()
        flash('Bill added!')
        return redirect(url_for('view_billing'))
    conn.close()
    return render_template('add_bill.html', appointments=appointments)

@app.route('/edit_bill/<int:bill_id>', methods=['GET', 'POST'])
def edit_bill(bill_id):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute('SELECT * FROM billing WHERE bill_id=%s', (bill_id,))
    bill = cursor.fetchone()
    cursor.execute('''SELECT a.appointment_id, p.name as patient_name, d.name as doctor_name, a.date FROM appointments a
                      JOIN patients p ON a.patient_id = p.patient_id
                      JOIN doctors d ON a.doctor_id = d.doctor_id''')
    appointments = cursor.fetchall()
    if request.method == 'POST':
        appointment_id = request.form['appointment_id']
        amount = request.form['amount']
        payment_status = request.form['payment_status']
        cursor2 = conn.cursor()
        cursor2.execute('UPDATE billing SET appointment_id=%s, amount=%s, payment_status=%s WHERE bill_id=%s',
                        (appointment_id, amount, payment_status, bill_id))
        conn.commit()
        conn.close()
        flash('Bill updated!')
        return redirect(url_for('view_billing'))
    conn.close()
    return render_template('edit_bill.html', bill=bill, appointments=appointments)

@app.route('/delete_bill/<int:bill_id>')
def delete_bill(bill_id):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('DELETE FROM billing WHERE bill_id=%s', (bill_id,))
    conn.commit()
    conn.close()
    flash('Bill deleted!')
    return redirect(url_for('view_billing'))

if __name__ == '__main__':
    app.run(debug=True)
