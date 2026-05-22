import os
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from app import db, app, Owner, Pet, Veterinarian, Appointment, Treatment, Bill, pet_vet_assignment
from sqlalchemy import text

with app.app_context():
    # Disable foreign key checks to drop everything cleanly
    db.session.execute(text('SET FOREIGN_KEY_CHECKS = 0;'))
    
    # Drop old tables manually just in case
    db.session.execute(text('DROP TABLE IF EXISTS invoices;'))
    db.session.execute(text('DROP TABLE IF EXISTS appointments;'))
    db.session.execute(text('DROP TABLE IF EXISTS patients;'))
    db.session.execute(text('DROP TABLE IF EXISTS doctors;'))
    
    db.drop_all()
    db.session.execute(text('SET FOREIGN_KEY_CHECKS = 1;'))
    db.session.commit()
    print("Dropped all tables.")
    
    db.create_all()
    print("Created all tables based on new schema.")

    # Insert dummy data
    owner1 = Owner(first_name="Tharun", last_name="S", phone="9876543210", street="123 Vet Street", city="Pet City", pincode="12345")
    owner2 = Owner(first_name="Susanth", last_name="K", phone="9988776655", street="456 Animal Ave", city="Pet City", pincode="12345")
    db.session.add_all([owner1, owner2])
    db.session.commit()

    pet1 = Pet(name="Chintu", species="Cat", age=2, owner_id=owner1.owner_id)
    pet2 = Pet(name="Sunny", species="Bird", age=5, owner_id=owner2.owner_id)
    db.session.add_all([pet1, pet2])
    db.session.commit()

    vet1 = Veterinarian(
        first_name="Sathwik", last_name="Kamath", specialization="General Checkups", phone="1122334455",
        graduated_from="Veterinary College of Pet City", experience_years=8, bio="Dr. Kamath is a specialist in general checkups and preventative care."
    )
    vet2 = Veterinarian(
        first_name="Michael", last_name="Chen", specialization="Surgery", phone="5566778899",
        graduated_from="State University of Veterinary Medicine", experience_years=12, bio="Dr. Chen is a leading expert in soft tissue and orthopedic surgery."
    )
    db.session.add_all([vet1, vet2])
    db.session.commit()

    # Assign pets to vets (M:N)
    pet1.veterinarians.append(vet1)
    pet2.veterinarians.append(vet2)
    db.session.commit()

    import datetime
    apt1 = Appointment(appointment_datetime=datetime.datetime(2026, 5, 16, 10, 0), pet_id=pet1.pet_id, vet_id=vet1.vet_id)
    apt2 = Appointment(appointment_datetime=datetime.datetime(2026, 5, 16, 14, 30), pet_id=pet2.pet_id, vet_id=vet2.vet_id)
    db.session.add_all([apt1, apt2])
    db.session.commit()

    treat1 = Treatment(cost=85.00, description="Annual Checkup", appointment_id=apt1.appointment_id)
    treat2 = Treatment(cost=120.00, description="Beak Trimming", appointment_id=apt2.appointment_id)
    db.session.add_all([treat1, treat2])
    db.session.commit()

    bill1 = Bill(discount=0, gst_tax=5.00, total_amt=90.00, date=datetime.datetime.now(), appointment_id=apt1.appointment_id)
    bill2 = Bill(discount=10.00, gst_tax=10.00, total_amt=120.00, date=datetime.datetime.now(), appointment_id=apt2.appointment_id)
    db.session.add_all([bill1, bill2])
    db.session.commit()

    print("Dummy data inserted!")
