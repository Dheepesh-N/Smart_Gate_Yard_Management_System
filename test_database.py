
from src.backend.database import Base, engine, SessionLocal
from src.backend.models import Vehicle, Driver, Shipment

# Create tables if they don't exist
Base.metadata.create_all(bind=engine)

db = SessionLocal()

try:
    # 1. Insert Vehicle
    vehicle = Vehicle(
        registration_number="TN01AB1234",
        vehicle_type="Truck",
        owner_name="ABC Logistics"
    )

    # 2. Insert Driver
    driver = Driver(
        name="Arun Kumar",
        license_number="TN2026001234",
        phone="9876543210"
    )

    db.add_all([vehicle, driver])
    db.commit()

    # 3. Retrieve saved records
    db.refresh(vehicle)
    db.refresh(driver)

    # 4. Insert Shipment
    shipment = Shipment(
        reference_number="SHP001",
        vehicle_id=vehicle.id,
        driver_id=driver.id,
        origin="Chennai",
        destination="Bangalore",
        status="Pending"
    )

    db.add(shipment)
    db.commit()
    db.refresh(shipment)

    # 5. Retrieve and display
    print("\n--- VEHICLE ---")
    print(vehicle.id, vehicle.registration_number)

    print("\n--- DRIVER ---")
    print(driver.id, driver.name)

    print("\n--- SHIPMENT ---")
    print(shipment.reference_number)
    print("Vehicle:", shipment.vehicle.registration_number)
    print("Driver:", shipment.driver.name)

    print("\nDatabase test completed successfully!")

except Exception as e:
    db.rollback()
    print("Database test failed:", e)

finally:
    db.close()
