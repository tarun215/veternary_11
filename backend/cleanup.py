import os
from flask import Flask
from app import db, app, Appointment, Treatment, Bill, Pet, Veterinarian

with app.app_context():
    # Find all appointments added after the seed data (seed data uses IDs 1 and 2)
    recent_apts = Appointment.query.filter(Appointment.appointment_id > 2).all()
    count = len(recent_apts)
    
    for apt in recent_apts:
        # Delete associated treatments
        Treatment.query.filter_by(appointment_id=apt.appointment_id).delete()
        
        # Delete associated bills
        Bill.query.filter_by(appointment_id=apt.appointment_id).delete()
        
        # Delete the appointment itself
        db.session.delete(apt)
        
    db.session.commit()
    print(f"Successfully removed {count} recently added appointments (and their associated medical notes/bills).")
