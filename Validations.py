from flask import Flask, request, jsonify, send_file
from flask_bcrypt import Bcrypt
from flask_cors import CORS
import psycopg2
import uuid
from datetime import datetime
import os
import traceback

app = Flask(__name__)
CORS(app)
bcrypt = Bcrypt(app)

@app.route('/')
def home():
    return send_file('login_page.html')

@app.route('/login_page.html')
def serve_login_page():
    return send_file('login_page.html')

@app.route('/register_page.html')
def serve_register_page():
    return send_file('register_page.html')

@app.route('/upload.html')
def serve_upload_page():
    return send_file('upload.html')

# Database connection
conn = psycopg2.connect(
    dbname="userdb",
    user="tanushzutshi",  
    password="tan2701",  
    host="localhost",
    port="5432"
)

client_conn = psycopg2.connect(
    dbname="clientdb",
    user="tanushzutshi",
    password="tan2701",
    host="localhost",
    port="5432"
)
cur = client_conn.cursor()
cur_log = conn.cursor()
cur.execute("SET search_path TO public, wells_fargo, bank_of_america, chase, msu_fcu, goldman_sachs")

# Login route
@app.route('/login', methods=['POST'])
def login():
    data = request.json
    username = data.get("username")
    password = data.get("password")

    cur_log.execute("SELECT password FROM users WHERE username = %s", (username,))
    result = cur_log.fetchone()
    if result:
        stored_password = result[0]
        if bcrypt.check_password_hash(stored_password, password):
            return jsonify({"success": True})
    return jsonify({"success": False}), 401

# Register route
@app.route('/register', methods=['POST'])
def register():
    data = request.json
    username = data.get("username")
    password = data.get("password")
    confirm_password = data.get("confirmPassword")
    email = data.get("email")
    company = data.get("company")  # This is optional unless required in DB

    if password != confirm_password:
        return jsonify({"success": False, "message": "Passwords do not match"}), 400

    hashed_pw = bcrypt.generate_password_hash(password).decode("utf-8")

    try:
        cur_log.execute("""
            INSERT INTO users (username, password, email, company)
            VALUES (%s, %s, %s, %s)
        """, (username, hashed_pw, email, company))
        conn.commit()
        return jsonify({"success": True})
    except psycopg2.Error as e:
        conn.rollback()  # <<< THIS IS IMPORTANT
        return jsonify({"success": False, "message": str(e)}), 500

@app.route('/upload', methods=['POST'])
def upload_file():
    try:
        print("Request received")
        file = request.files.get('file')
        client = request.form.get('client')
        form_type = request.form.get('formType')

        print("file:", file)
        print("client:", client)
        print("form_type:", form_type)

        if not file or not client or not form_type:
            return jsonify({"error": "Missing data"}), 400

        # Construct schema and table names
        schema = client.lower().replace(" ", "_")
        table_map = {
            "Account Opening": "account_opening_forms",
            "Loan Application": "loan_applications",
            "KYC Form": "kyc_forms",
            "Insurance Claim": "insurance_claims"
        }
        table_name = table_map.get(form_type)
        if not table_name:
            return jsonify({"error": "Invalid form type"}), 400

        # Save file to disk (or keep in memory if you want)
        save_path = os.path.join("uploads", file.filename)
        file.save(save_path)

        cur.execute(
            f"INSERT INTO {schema}.files (filename, uploader, form_type) VALUES (%s, %s, %s) RETURNING file_id",
            (file.filename, "test_user", form_type)
        )
        file_id = cur.fetchone()[0]
        client_conn.commit()

        return jsonify({"success": True, "file_id": str(file_id)})

    except Exception as e:
        import traceback
        traceback.print_exc()
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True)

