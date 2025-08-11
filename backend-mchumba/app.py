import os
from flask import Flask, request, jsonify, send_from_directory
from werkzeug.utils import secure_filename
from flask_login import LoginManager, UserMixin, login_user, login_required, logout_user
from flask_cors import CORS   # <-- Kitu muhimu kwa browser

UPLOAD_FOLDER = 'uploads'
ALLOWED_EXTENSIONS = {'pdf', 'doc', 'docx', 'ppt', 'pptx', 'jpg', 'png', 'jpeg'}

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.secret_key = "supersecretkey"

CORS(app, supports_credentials=True)   # <-- CORS support hapa

login_manager = LoginManager()
login_manager.init_app(app)

# Dummy user (for demo)
class User(UserMixin):
    def __init__(self, id):
        self.id = id
        self.username = "lecturer"
        self.password = "password123"

users = {'lecturer': User(id=1)}

@login_manager.user_loader
def load_user(user_id):
    return users['lecturer']

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@app.route('/login', methods=['POST'])
def login():
    username = request.form.get('username')
    password = request.form.get('password')
    if username == 'lecturer' and password == 'password123':
        login_user(users['lecturer'])
        return jsonify({"success": True, "message": "Logged in"}), 200
    else:
        return jsonify({"success": False, "message": "Invalid credentials"}), 401

@app.route('/logout')
@login_required
def logout():
    logout_user()
    return jsonify({"success": True, "message": "Logged out"}), 200

@app.route('/upload', methods=['POST'])
@login_required
def upload_file():
    if 'file' not in request.files:
        return jsonify({"success": False, "message": "No file part"}), 400
    file = request.files['file']
    if file.filename == '':
        return jsonify({"success": False, "message": "No selected file"}), 400
    if file and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        title = request.form.get('title')
        description = request.form.get('description')
        year = request.form.get('year')
        if year not in ['first', 'second', 'third']:
            return jsonify({"success": False, "message": "Invalid year. Use 'first', 'second', or 'third'"}), 400
        save_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(save_path)
        # Save metadata (title, description, filename, year)
        with open('uploads/metadata.txt', 'a', encoding='utf-8') as f:
            f.write(f"{filename}|{title}|{description}|{year}\n")
        return jsonify({"success": True, "message": "File uploaded"}), 201
    else:
        return jsonify({"success": False, "message": "File type not allowed"}), 400

@app.route('/files', methods=['GET'])
@login_required
def list_files():
    year = request.args.get('year')
    if year not in ['first', 'second', 'third']:
        return jsonify({"success": False, "message": "Invalid or missing year parameter"}), 400
    files_list = []
    if os.path.exists('uploads/metadata.txt'):
        with open('uploads/metadata.txt', 'r', encoding='utf-8') as f:
            lines = f.readlines()
            for line in lines:
                try:
                    filename, title, description, file_year = line.strip().split('|')
                    if file_year == year:
                        files_list.append({
                            "filename": filename,
                            "title": title,
                            "description": description,
                            "year": file_year
                        })
                except ValueError:
                    continue
    return jsonify(files_list), 200

@app.route('/download/<year>/<filename>')
@login_required
def download_file(year, filename):
    if year not in ['first', 'second', 'third']:
        return jsonify({"success": False, "message": "Invalid year"}), 400
    # Check if file exists in metadata for that year
    found = False
    if os.path.exists('uploads/metadata.txt'):
        with open('uploads/metadata.txt', 'r', encoding='utf-8') as f:
            lines = f.readlines()
            for line in lines:
                try:
                    meta_filename, _, _, file_year = line.strip().split('|')
                    if meta_filename == filename and file_year == year:
                        found = True
                        break
                except ValueError:
                    continue
    if not found:
        return jsonify({"success": False, "message": "File not found for this year"}), 404
    return send_from_directory(app.config['UPLOAD_FOLDER'], filename, as_attachment=True)

# --- DELETE ROUTE ---
@app.route('/delete/<year>/<filename>', methods=['DELETE'])
@login_required
def delete_file(year, filename):
    if year not in ['first', 'second', 'third']:
        return jsonify({"success": False, "message": "Invalid year"}), 400

    metadata_path = os.path.join(app.config['UPLOAD_FOLDER'], 'metadata.txt')
    file_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
    found = False

    # 1. Futa metadata ya file
    if os.path.exists(metadata_path):
        with open(metadata_path, 'r', encoding='utf-8') as f:
            lines = f.readlines()
        with open(metadata_path, 'w', encoding='utf-8') as f:
            for line in lines:
                try:
                    meta_filename, _, _, file_year = line.strip().split('|')
                    if not (meta_filename == filename and file_year == year):
                        f.write(line)
                    else:
                        found = True
                except ValueError:
                    f.write(line)
    else:
        return jsonify({"success": False, "message": "Metadata file not found"}), 404

    if not found:
        return jsonify({"success": False, "message": "File metadata not found"}), 404

    # 2. Futa physical file uploads/
    if os.path.exists(file_path):
        try:
            os.remove(file_path)
        except Exception as e:
            return jsonify({"success": False, "message": f"Error deleting file: {str(e)}"}), 500

    return jsonify({"success": True, "message": "File deleted successfully"}), 200
# --- MWISHO WA DELETE ROUTE ---

if __name__ == '__main__':
    if not os.path.exists(UPLOAD_FOLDER):
        os.makedirs(UPLOAD_FOLDER)
    app.run(debug=True)