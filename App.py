from flask import Flask, request, jsonify
from flask_sqlalchemy import SQLAlchemy
from flask_cors import CORS
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
# React frontend (localhost:5173) backend kooda pesa CORS thevai
CORS(app) 

# Database Configuration (SQLite)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///attendance.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)

# ==========================================
# 1. DATABASE SCHEMA (Table Creation)
# ==========================================
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    # register_number student-ku irukkum, teacher-ku thevaiyilla
    register_number = db.Column(db.String(50), unique=True, nullable=True) 
    # email teacher-ku irukkum
    email = db.Column(db.String(100), unique=True, nullable=True)
    password_hash = db.Column(db.String(200), nullable=False)
    role = db.Column(db.String(20), nullable=False) # 'student' or 'teacher'

# ==========================================
# 2. AUTO-ADD STUDENTS (Run on startup)
# ==========================================
def seed_database():
    # Database table create pannum
    db.create_all()
    
    # Already data irukka nu check pannum
    if User.query.first() is None:
        print("Creating initial users in Database...")
        
        # Default Teacher Account
        teacher = User(
            name='Vaikundamoothy', 
            email='vaikundamoorthi339@gmail.com', 
            password_hash=generate_password_hash('Moorthy@123'), 
            role='teacher'
        )
        db.session.add(teacher)

        # Student Accounts (Neenga sonna 6 students)
        students_data = [
            {'name': 'Valan Arasu', 'reg': '961224148030', 'pass': 'valan123'},
            {'name': 'Abraham', 'reg': '961224148001', 'pass': 'abraham123'},
            {'name': 'Pradeep', 'reg': '961224148018', 'pass': 'pradeep123'},
            {'name': 'Vibanesh', 'reg': '961224148031', 'pass': 'vibanesh123'},
            {'name': 'Tharun', 'reg': '961224148027', 'pass': 'tharun123'},
            {'name': 'Nishanth', 'reg': '961224148016', 'pass': 'nishanth123'}
        ]

        for s in students_data:
            student = User(
                name=s['name'],
                register_number=s['reg'],
                password_hash=generate_password_hash(s['pass']),
                role='student'
            )
            db.session.add(student)

        db.session.commit()
        print("All students and teacher added successfully!")

# ==========================================
# 3. LOGIN API ENDPOINT
# ==========================================
@app.route('/api/login', methods=['POST'])
def login():
    data = request.get_json()
    identifier = data.get('username') # React anuppura identifier (email or reg no)
    password = data.get('password')

    # Find user by Email (if teacher) OR Register Number (if student)
    user = User.query.filter((User.email == identifier) | (User.register_number == identifier)).first()

    # User irukkara? Password correct ah check pannu
    if user and check_password_hash(user.password_hash, password):
        # React code ethirpaakura same format-la response anuppurom
        return jsonify({
            'message': 'Login Successful',
            'token': 'dummy_jwt_token_123', # Real project-la JWT use pannuvom
            'role': user.role,
            'user': {
                'name': user.name,
                'register_number': user.register_number
            }
        }), 200
    else:
        return jsonify({'message': 'Invalid Username or Password'}), 401

if __name__ == '__main__':
    with app.app_context():
        seed_database() # Start aagum pothu DB check panni create pannum
    
    app.run(port=5001, debug=True)