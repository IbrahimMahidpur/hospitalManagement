
from flask import Flask, render_template, request, redirect, url_for, flash, session
import mysql.connector


app = Flask(__name__)
app.secret_key = 'your_secret_key'


# MySQL configuration
DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',
    'password': 'ibbu@1234',  # Change this to your MySQL password
    'database': 'hospital_db'
}


def get_db_connection():
    return mysql.connector.connect(**DB_CONFIG)

# -------------------- ADMIN LOGIN --------------------
def login_required(f):
    from functools import wraps
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'admin_id' not in session:
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function


# Admin signup route
@app.route('/signup', methods=['GET', 'POST'])
def signup():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        # Check if username exists
        cursor.execute('SELECT * FROM admin WHERE username=%s', (username,))
        existing = cursor.fetchone()
        if existing:
            flash('Username already exists!')
            conn.close()
            return render_template('signup.html')
        cursor2 = conn.cursor()
        cursor2.execute('INSERT INTO admin (username, password) VALUES (%s, %s)', (username, password))
        conn.commit()
        conn.close()
        flash('Signup successful! Please log in.')
        return redirect(url_for('login'))
    return render_template('signup.html')

# Admin login route
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute('SELECT * FROM admin WHERE username=%s AND password=%s', (username, password))
        admin = cursor.fetchone()
        conn.close()
        if admin:
            session['admin_id'] = admin['admin_id']
            session['admin_username'] = admin['username']
            flash('Login successful!')
            return redirect(url_for('home'))
        else:
            flash('Invalid username or password!')
    return render_template('login.html')


# Admin profile route
@app.route('/profile', methods=['GET', 'POST'])
@login_required
def profile():
    admin_id = session.get('admin_id')
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute('SELECT * FROM admin WHERE admin_id=%s', (admin_id,))
    admin = cursor.fetchone()
    if request.method == 'POST':
        new_password = request.form['new_password']
        if new_password:
            cursor2 = conn.cursor()
            cursor2.execute('UPDATE admin SET password=%s WHERE admin_id=%s', (new_password, admin_id))
            conn.commit()
            flash('Password updated!')
    conn.close()
    return render_template('profile.html', admin=admin)

# Admin logout route
@app.route('/logout')
def logout():
    session.clear()
    flash('Logged out successfully!')
    return redirect(url_for('login'))


# Home route
@app.route('/')
@login_required
def home():
    return render_template('index.html')


# -------------------- PATIENTS --------------------
@app.route('/patients')
@login_required
def view_patients():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute('SELECT * FROM patients')
    patients = cursor.fetchall()
    conn.close()
    return render_template('patients.html', patients=patients)


@app.route('/add_patient', methods=['GET', 'POST'])
@login_required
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
@login_required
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
@login_required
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
@login_required
def view_doctors():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute('SELECT * FROM doctors')
    doctors = cursor.fetchall()
    conn.close()
    return render_template('doctors.html', doctors=doctors)


@app.route('/add_doctor', methods=['GET', 'POST'])
@login_required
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
@login_required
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
@login_required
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
@login_required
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
@login_required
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
@login_required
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
@login_required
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
@login_required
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
@login_required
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
@login_required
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
@login_required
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
