from flask import Flask, render_template, request, redirect, session
import os
from openpyxl import Workbook, load_workbook

app = Flask(__name__)
app.secret_key = 'change_this_secret_key'

USERS_FILE = 'users.xlsx'
SUB_FILE = 'submissions.xlsx'

ADMIN_USER = 'admin'
ADMIN_PASS = 'admin123'

# Initialize users file
if not os.path.exists(USERS_FILE):
    wb = Workbook()
    ws = wb.active
    ws.append(["Username", "Password", "Role"])
    # add admin account
    ws.append([ADMIN_USER, ADMIN_PASS, "admin"])
    wb.save(USERS_FILE)

# Initialize submissions file
if not os.path.exists(SUB_FILE):
    wb2 = Workbook()
    ws2 = wb2.active
    ws2.append(["CustomerName", "Mobile", "Email", "Profile", "Eligibility", "Options"])
    wb2.save(SUB_FILE)

def check_user(username, password, role):
    wb = load_workbook(USERS_FILE)
    ws = wb.active
    for row in ws.iter_rows(min_row=2, values_only=True):
        if row[0] == username and row[1] == password and row[2] == role:
            return True
    return False

@app.route('/', methods=['GET'])
def home():
    return render_template('login.html')

@app.route('/login', methods=['POST'])
def login():
    role = request.form['role']
    username = request.form['username']
    password = request.form['password']
    if role == 'admin':
        if username == ADMIN_USER and password == ADMIN_PASS:
            session['username'] = username
            session['role'] = role
            return render_template('admin.html')
        else:
            return "Invalid admin credentials. <a href='/'>Back</a>"
    else:
        if check_user(username, password, 'user'):
            session['username'] = username
            session['role'] = 'user'
            return redirect('/form')
        else:
            return "Invalid user credentials. <a href='/'>Back</a>"

@app.route('/add_user', methods=['POST'])
def add_user():
    if 'role' not in session or session['role'] != 'admin':
        return "Not authorized."
    new_user = request.form['username']
    new_pass = request.form['password']
    wb = load_workbook(USERS_FILE)
    ws = wb.active
    # count users
    users_count = sum(1 for row in ws.iter_rows(min_row=2, values_only=True) if row[2] == 'user')
    if users_count >= 100:
        return "Maximum 100 users reached. <a href='/'>Back</a>"
    # check duplicate
    for row in ws.iter_rows(min_row=2, values_only=True):
        if row[0] == new_user:
            return f"User {new_user} already exists. <a href='/'>Back</a>"
    ws.append([new_user, new_pass, 'user'])
    wb.save(USERS_FILE)
    return f"User {new_user} added successfully. <a href='/'>Back</a>"

@app.route('/form', methods=['GET'])
def form():
    if 'role' not in session or session['role'] != 'user':
        return redirect('/')
    return render_template('form.html')

@app.route('/submit', methods=['POST'])
def submit():
    if 'role' not in session or session['role'] != 'user':
        return redirect('/')
    cust_name = request.form['cust_name']
    mobile = request.form['mobile']
    email = request.form.get('email','')
    profile = request.form['profile']
    # Here compute eligibility & options based on your logic
    # For example: if profile == "Salaried" then eligible else not
    if profile == "Salaried":
        eligibility = "Eligible"
        options = "Home Loan, Personal Loan"
    else:
        eligibility = "Check further"
        options = "Business Loan"
    # Append to submission file
    wb2 = load_workbook(SUB_FILE)
    ws2 = wb2.active
    ws2.append([cust_name, mobile, email, profile, eligibility, options])
    wb2.save(SUB_FILE)
    return render_template('result.html', cust_name=cust_name,
                           eligibility=eligibility, options=options)

@app.route('/logout')
def logout():
    session.clear()
    return redirect('/')

if __name__ == '__main__':
    app.run(debug=True)
