from flask import Flask, request, jsonify, render_template
from flask_cors import CORS
from flask_sqlalchemy import SQLAlchemy
import random
import os
import datetime
from sqlalchemy import func

# Configure templates and static folder paths relative to backend directory
template_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '../views'))
static_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '../public'))

app = Flask(__name__, template_folder=template_dir, static_folder=static_dir, static_url_path='/public')
CORS(app)

# Configure the MySQL database connection
app.config['SQLALCHEMY_DATABASE_URI'] = 'mysql+mysqlconnector://root:WJ28%40krhps@localhost/vet_clinic'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Initialize the database
db = SQLAlchemy(app)

# --- Database Models (Based on ER Diagram) ---

# M:N Association Table for Pet and Veterinarian
pet_vet_assignment = db.Table('pet_vet_assignment',
    db.Column('pet_id', db.Integer, db.ForeignKey('pets.pet_id'), primary_key=True),
    db.Column('vet_id', db.Integer, db.ForeignKey('veterinarians.vet_id'), primary_key=True)
)

class Owner(db.Model):
    __tablename__ = 'owners'
    owner_id = db.Column(db.Integer, primary_key=True)
    first_name = db.Column(db.String(50), nullable=False)
    middle_name = db.Column(db.String(50))
    last_name = db.Column(db.String(50), nullable=False)
    phone = db.Column(db.String(20))
    street = db.Column(db.String(100))
    city = db.Column(db.String(50))
    pincode = db.Column(db.String(20))
    
    pets = db.relationship('Pet', backref='owner')

class Pet(db.Model):
    __tablename__ = 'pets'
    pet_id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    species = db.Column(db.String(50), nullable=False)
    age = db.Column(db.Integer)
    owner_id = db.Column(db.Integer, db.ForeignKey('owners.owner_id'))
    
    # Many-to-Many with Veterinarians
    veterinarians = db.relationship('Veterinarian', secondary=pet_vet_assignment, backref=db.backref('pets', lazy='dynamic'))
    appointments = db.relationship('Appointment', backref='pet')

class Veterinarian(db.Model):
    __tablename__ = 'veterinarians'
    vet_id = db.Column(db.Integer, primary_key=True)
    first_name = db.Column(db.String(50), nullable=False)
    middle_name = db.Column(db.String(50))
    last_name = db.Column(db.String(50), nullable=False)
    specialization = db.Column(db.String(100), nullable=False)
    phone = db.Column(db.String(20))
    graduated_from = db.Column(db.String(100))
    experience_years = db.Column(db.Integer)
    bio = db.Column(db.Text)
    
    # One-to-Many with Appointments (Schedule)
    appointments = db.relationship('Appointment', backref='veterinarian')

class Appointment(db.Model):
    __tablename__ = 'appointments'
    appointment_id = db.Column(db.Integer, primary_key=True)
    appointment_datetime = db.Column(db.DateTime, nullable=False)
    pet_id = db.Column(db.Integer, db.ForeignKey('pets.pet_id'))
    vet_id = db.Column(db.Integer, db.ForeignKey('veterinarians.vet_id'))
    
    treatments = db.relationship('Treatment', backref='appointment')
    bills = db.relationship('Bill', backref='appointment')

class Treatment(db.Model):
    __tablename__ = 'treatments'
    treatment_id = db.Column(db.Integer, primary_key=True)
    cost = db.Column(db.Numeric(10, 2), nullable=False)
    description = db.Column(db.Text)
    appointment_id = db.Column(db.Integer, db.ForeignKey('appointments.appointment_id'))

class Bill(db.Model):
    __tablename__ = 'bills'
    bill_id = db.Column(db.Integer, primary_key=True)
    discount = db.Column(db.Numeric(10, 2), default=0.00)
    gst_tax = db.Column(db.Numeric(10, 2), default=0.00)
    total_amt = db.Column(db.Numeric(10, 2), nullable=False)
    date = db.Column(db.DateTime, default=datetime.datetime.utcnow)
    appointment_id = db.Column(db.Integer, db.ForeignKey('appointments.appointment_id'))

# --- Routes for pages ---

page_titles = {
    'home': 'Home',
    'dashboard': 'Admin Dashboard',
    'patients': 'Patient Management',
    'appointments': 'Appointments',
    'doctors': 'Doctors',
    'billing': 'Billing & Payments',
    'emergency': 'Emergency Care'
}

@app.route('/')
@app.route('/home')
def home():
    return render_template('home.html', view='home', page_title=page_titles['home'], year=datetime.datetime.now().year)

@app.route('/dashboard')
def dashboard():
    try:
        recent_appointments = Appointment.query.order_by(Appointment.appointment_datetime.desc()).limit(5).all()
        
        total_appointments = Appointment.query.count()
        active_patients = Pet.query.count()
        total_revenue_query = db.session.query(func.sum(Bill.total_amt)).scalar()
        revenue = f"${total_revenue_query:,.2f}" if total_revenue_query else "$0.00"
        
        # We don't have a specific emergency flag in the new ER diagram, so we mock this
        emergency_cases = 0
        
        stats = {
            "total_appointments": total_appointments,
            "active_patients": active_patients,
            "revenue": revenue,
            "emergency_cases": emergency_cases
        }
    except Exception as e:
        print("Error fetching dashboard data:", e)
        recent_appointments = []
        stats = {
            "total_appointments": 0,
            "active_patients": 0,
            "revenue": "$0.00",
            "emergency_cases": 0
        }
    return render_template('dashboard.html', view='dashboard', page_title=page_titles['dashboard'], year=datetime.datetime.now().year, recent_appointments=recent_appointments, stats=stats)

@app.route('/patients')
def patients():
    try:
        all_patients = Pet.query.all()
    except Exception as e:
        print("Error fetching patients:", e)
        all_patients = []
    return render_template('patients.html', view='patients', page_title=page_titles['patients'], year=datetime.datetime.now().year, all_patients=all_patients)

@app.route('/appointments')
def appointments():
    try:
        all_patients = Pet.query.all()
        all_doctors = Veterinarian.query.all()
    except Exception as e:
        print("Error fetching appointments data:", e)
        all_patients = []
        all_doctors = []
    return render_template('appointments.html', view='appointments', page_title=page_titles['appointments'], year=datetime.datetime.now().year, all_patients=all_patients, all_doctors=all_doctors)

@app.route('/doctors')
def doctors():
    try:
        all_doctors = Veterinarian.query.all()
    except Exception as e:
        print("Error fetching doctors:", e)
        all_doctors = []
    return render_template('doctors.html', view='doctors', page_title=page_titles['doctors'], year=datetime.datetime.now().year, all_doctors=all_doctors)

@app.route('/billing')
def billing():
    try:
        all_invoices = Bill.query.all()
        
        # Calculate some stats for the billing page
        current_month = datetime.datetime.now().month
        monthly_revenue = db.session.query(func.sum(Bill.total_amt)).filter(db.extract('month', Bill.date) == current_month).scalar() or 0
        monthly_revenue_str = f"${monthly_revenue:,.2f}"
    except Exception as e:
        print("Error fetching billing data:", e)
        all_invoices = []
        monthly_revenue_str = "$0.00"
    return render_template('billing.html', view='billing', page_title=page_titles['billing'], year=datetime.datetime.now().year, all_invoices=all_invoices, monthly_revenue=monthly_revenue_str)

@app.route('/emergency')
def emergency():
    return render_template('emergency.html', view='emergency', page_title=page_titles['emergency'], year=datetime.datetime.now().year)

# --- API Routes ---

@app.route('/api/pets', methods=['POST'])
def add_pet():
    try:
        data = request.json
        # For simplicity, assign to the first owner if no owner provided
        owner_id = data.get('owner_id')
        if not owner_id:
            first_owner = Owner.query.first()
            owner_id = first_owner.owner_id if first_owner else None
            
        new_pet = Pet(
            name=data['name'],
            species=data['species'],
            age=int(data['age']),
            owner_id=owner_id
        )
        db.session.add(new_pet)
        db.session.commit()
        return jsonify({"success": True, "message": "Pet added successfully!", "pet_id": new_pet.pet_id})
    except Exception as e:
        print("Error adding pet:", e)
        db.session.rollback()
        return jsonify({"success": False, "message": str(e)}), 500

@app.route('/api/appointments', methods=['POST'])
def book_appointment():
    try:
        data = request.json
        # Parse datetime string from input type="datetime-local" (YYYY-MM-DDTHH:MM)
        dt = datetime.datetime.strptime(data['datetime'], '%Y-%m-%dT%H:%M')
        
        # Check if the doctor already has an appointment at this exact time
        vet_id = data.get('vet_id')
        if vet_id:
            existing_apt = Appointment.query.filter_by(vet_id=vet_id, appointment_datetime=dt).first()
            if existing_apt:
                return jsonify({"success": False, "message": "Slot full! The selected doctor already has an appointment at this time."}), 409
        
        new_apt = Appointment(
            appointment_datetime=dt,
            pet_id=data['pet_id'],
            vet_id=vet_id
        )
        db.session.add(new_apt)
        db.session.commit()
        
        # Link to vet via pet assignment if provided
        vet_id = data.get('vet_id')
        if vet_id:
            pet = Pet.query.get(data['pet_id'])
            vet = Veterinarian.query.get(vet_id)
            if vet not in pet.veterinarians:
                pet.veterinarians.append(vet)
                db.session.commit()
                
        # Create initial treatment record for the reason
        if data.get('reason'):
            new_treat = Treatment(
                cost=0.00,
                description=data['reason'],
                appointment_id=new_apt.appointment_id
            )
            db.session.add(new_treat)
            db.session.commit()
            
        return jsonify({"success": True, "message": "Appointment booked successfully!"})
    except Exception as e:
        print("Error booking appointment:", e)
        db.session.rollback()
        return jsonify({"success": False, "message": str(e)}), 500

@app.route('/api/pets/<int:pet_id>/history', methods=['GET'])
def get_pet_history(pet_id):
    try:
        pet = Pet.query.get(pet_id)
        if not pet:
            return jsonify({"success": False, "message": "Pet not found"}), 404
            
        history = []
        for apt in pet.appointments:
            for treat in apt.treatments:
                history.append({
                    "date": apt.appointment_datetime.strftime('%Y-%m-%d'),
                    "time": apt.appointment_datetime.strftime('%I:%M %p'),
                    "description": treat.description,
                    "cost": float(treat.cost)
                })
        # Sort by date descending
        history.sort(key=lambda x: x['date'], reverse=True)
        return jsonify({"success": True, "history": history, "pet_name": pet.name})
    except Exception as e:
        print("Error fetching history:", e)
        return jsonify({"success": False, "message": str(e)}), 500

@app.route('/api/treatments', methods=['POST'])
def add_treatment_vitals():
    try:
        data = request.json
        appointment_id = data.get('appointment_id')
        
        if not appointment_id:
            pet_id = data.get('pet_id')
            pet = Pet.query.get(pet_id)
            if not pet or not pet.appointments:
                return jsonify({"success": False, "message": "Pet has no appointments to attach vitals to."}), 400
            
            # Get most recent appointment
            recent_apt = sorted(pet.appointments, key=lambda a: a.appointment_datetime, reverse=True)[0]
            appointment_id = recent_apt.appointment_id
        
        new_treat = Treatment(
            cost=0.00,
            description=f"Vitals Update: {data['notes']}",
            appointment_id=appointment_id
        )
        db.session.add(new_treat)
        db.session.commit()
        return jsonify({"success": True, "message": "Vitals/Notes updated successfully!"})
    except Exception as e:
        print("Error adding vitals:", e)
        db.session.rollback()
        return jsonify({"success": False, "message": str(e)}), 500

@app.route('/api/doctors/<int:vet_id>/profile', methods=['GET'])
def get_doctor_profile(vet_id):
    try:
        vet = Veterinarian.query.get(vet_id)
        if not vet:
            return jsonify({"success": False, "message": "Doctor not found"}), 404
            
        schedule = []
        for apt in vet.appointments:
            schedule.append({
                "appointment_id": apt.appointment_id,
                "date": apt.appointment_datetime.strftime('%Y-%m-%d'),
                "time": apt.appointment_datetime.strftime('%I:%M %p'),
                "pet_name": apt.pet.name,
                "species": apt.pet.species
            })
        schedule.sort(key=lambda x: x['date'], reverse=True)
        
        profile = {
            "first_name": vet.first_name,
            "last_name": vet.last_name,
            "specialization": vet.specialization,
            "phone": vet.phone,
            "graduated_from": vet.graduated_from,
            "experience_years": vet.experience_years,
            "bio": vet.bio
        }
        return jsonify({"success": True, "profile": profile, "schedule": schedule})
    except Exception as e:
        print("Error fetching doctor profile:", e)
        return jsonify({"success": False, "message": str(e)}), 500

if __name__ == '__main__':
    app.run(port=5000, debug=True)
