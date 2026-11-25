# 🚛 SmartGate – AI-Powered Yard Gate Automation System

## 1. Project Overview

SmartGate is an AI-powered Yard Gate Automation System designed
to automate truck identification, gate entry/exit management,
shipment tracking, and yard inventory management.

The system uses Computer Vision and OCR to identify truck
license plates and extract vehicle registration numbers.

The extracted information is integrated with a backend system
and database to automate gate operations and maintain real-time
yard records.

### Problem Statement

Traditional logistics yards rely on manual processes to record
truck entries, verify shipments, assign parking locations, and
track vehicle movements.

These processes can lead to:
- Manual data entry errors.
- Delays during truck entry and exit.
- Difficulty tracking vehicles inside the yard.
- Inefficient parking and dock assignments.
- Limited real-time visibility.

### Proposed Solution

SmartGate provides an integrated solution using:

1. Computer Vision for vehicle/license plate detection.
2. OCR for automatic number extraction.
3. REST APIs for gate workflow management.
4. MySQL for vehicle and shipment records.
5. Dashboard for real-time yard monitoring.

---

## 2. Project Objectives

- Automate truck license plate identification.
- Extract registration numbers using OCR.
- Maintain vehicle and driver information.
- Automate gate entry and exit records.
- Verify vehicle and shipment information.
- Track vehicles currently inside the yard.
- Assign parking slots and dock doors.
- Display operational information through a dashboard.
- Evaluate computer vision accuracy and processing time.

---

## 3. Technology Stack

| Technology | Purpose |
|------------|---------|
| Python | Main programming language |
| OpenCV | Image processing |
| YOLO | License plate detection |
| PaddleOCR | Text extraction |
| PyTorch | Deep learning inference |
| NumPy | Image data processing |
| FastAPI | Backend REST APIs |
| MySQL | Database |
| SQLAlchemy | Database integration |
| Streamlit | Dashboard |
| Pytest | Testing |
| Git & GitHub | Version control |

---

## 4. System Architecture

## System Workflow
```
Truck Image
     ↓
Image Processing (OpenCV)
     ↓
License Plate Detection (YOLO)
     ↓
Plate Region Extraction
     ↓
Text Recognition (EasyOCR)
     ↓
FastAPI Backend
     ↓
Vehicle & Shipment Verification
     ↓
MySQL Database
     ↓
Yard Management Dashboard
```

---

# 5. DEVELOPMENT ROADMAP

The project will be developed in 25 working days.

Each task must be completed and tested before moving
to the next task.

Estimated daily effort: 2 hours.

---

# PHASE 1: COMPUTER VISION FOUNDATION

## WEEK 1 – Image Processing Using OpenCV

Goal: Develop an image preprocessing module that prepares
truck images for license plate detection.

### DAY 1 – Image Loading and Validation

File:
src/vision/image_processor.py

Tasks:
- [x] Create the image_processor.py file.
- [x] Implement image loading using cv2.imread().
- [x] Validate whether the image exists.
- [x] Handle invalid image formats.
- [x] Display the original truck image.
- [x] Print image dimensions and channels.

Expected Output:
Successfully load and display a truck image.

### DAY 2 – Image Properties and Manipulation

File:
src/vision/image_processor.py

Tasks:
- [X] Understand image representation using NumPy.
- [X] Extract image height and width.
- [X] Understand BGR color channels.
- [X] Implement image resizing.
- [X] Implement image cropping.
- [X] Save processed images.

Expected Output:
Resized and cropped truck images.

### DAY 3 – Color Space Conversion

File:
src/vision/image_processor.py

Tasks:
- [X] Convert BGR images into RGB.
- [X] Convert color images into grayscale.
- [X] Understand image channels.
- [X] Save grayscale images.
- [X] Compare original and grayscale images.

Expected Output:
Original, RGB and grayscale images.

### DAY 4 – Image Enhancement

File:
src/vision/image_processor.py

Tasks:
- [X] Implement Gaussian Blur.
- [X] Understand image noise.
- [X] Apply noise reduction.
- [X] Implement CLAHE.
- [X] Apply adaptive thresholding.
- [X] Compare enhanced images.

Expected Output:
Enhanced license plate images.

### DAY 5 – Edge Detection

File:
src/vision/image_processor.py

Tasks:
- [X] Implement Canny edge detection.
- [X] Understand image gradients.
- [X] Apply morphological operations.
- [X] Identify object boundaries.
- [X] Save edge detection output.

Expected Output:
Edge-detected truck images.

### DAY 6 – Contour Detection

File:
src/vision/image_processor.py

Tasks:
- [X] Implement contour detection.
- [X] Find rectangular regions.
- [X] Calculate contour area.
- [X] Calculate aspect ratios.
- [X] Filter potential license plate regions.
- [X] Draw bounding boxes.

Expected Output:
Potential license plate regions highlighted.

### DAY 7 – Image Processing Integration

File:
src/vision/image_processor.py

Tasks:
- [X] Combine image preprocessing functions.
- [X] Organize reusable functions.
- [X] Create a complete preprocessing pipeline.
- [X] Save intermediate processing results.
- [X] Test using different truck images.

Expected Output:
A reusable image preprocessing module.

WEEK 1 COMPLETION:
- [X] All image processing functions work.
- [X] Different truck images are processed.
- [X] Code is organized and documented.

---

# PHASE 2: LICENSE PLATE DETECTION AND OCR

## WEEK 2 – Computer Vision and Text Recognition

Goal: Automatically detect license plates and extract
vehicle registration numbers.

### DAY 8 – YOLO Integration

File:
src/vision/plate_detector.py

Tasks:
- [X] Understand object detection.
- [X] Understand YOLO architecture.
- [X] Set up a pretrained license plate detection model.
- [X] Load model weights.
- [X] Run inference on a truck image.
- [X] Extract bounding box coordinates.

Expected Output:
Detected license plate bounding boxes.

Note: Use a pretrained license plate detection model.
A general vehicle detection model does not necessarily
detect license plates.

### DAY 9 – License Plate Extraction

File:
src/vision/plate_detector.py

Tasks:
- [X] Extract license plate coordinates.
- [X] Crop detected plate regions.
- [X] Save individual plate images.
- [X] Handle multiple detections.
- [X] Handle images without detected plates.

Expected Output:
Cropped license plate images.

### DAY 10 – OCR Integration

File:
src/vision/plate_ocr.py

Tasks:
- [X] Install PaddleOCR.
- [X] Initialize the OCR reader.
- [X] Read cropped license plate images.
- [X] Extract detected text.
- [X] Retrieve OCR confidence scores.
- [X] Normalize extracted text.

Expected Output:
Extracted vehicle registration number.

### DAY 11 – Complete Detection Pipeline

File:
src/vision/plate_pipeline.py

Tasks:
- [X] Connect image preprocessing.
- [X] Integrate YOLO detection.
- [X] Integrate plate cropping.
- [X] Integrate OCR.
- [X] Return structured detection results.
- [X] Handle detection failures.

Expected Output:
Truck image → License plate → Extracted text.

### DAY 12 – Registration Number Validation

File:
src/vision/plate_validation.py

Tasks:
- [X] Normalize extracted text.
- [X] Validate Indian vehicle registration patterns.
- [X] Identify invalid OCR results.
- [X] Introduce confidence-based manual review.
- [X] Prevent automatic approval of uncertain results.

Expected Output:
Valid, invalid or manual-review status.

### DAY 13 – Model Evaluation

File:
src/vision/batch_evaluate.py

Tasks:
- [X] Prepare a small labeled image dataset.
- [X] Run detection on multiple images.
- [X] Calculate detection precision.
- [X] Calculate detection recall.
- [X] Calculate OCR exact-match accuracy.
- [X] Measure processing time.
- [X] Save evaluation results.

Expected Output:
Computer vision evaluation report.

### DAY 14 – Vision Testing

File:
tests/test_plate_validation.py

Tasks:
- [X] Test valid registration numbers.
- [X] Test invalid registration numbers.
- [X] Test empty OCR results.
- [X] Test text normalization.
- [X] Test confidence-based review.
- [X] Run pytest.

Expected Output:
Passing computer vision validation tests.

WEEK 2 COMPLETION:
- [X] License plate detection works.
- [X] OCR extracts registration numbers.
- [X] Validation works.
- [X] Evaluation report is generated.

---

# PHASE 3: BACKEND DEVELOPMENT

## WEEK 3 – FastAPI and Database Integration

Goal: Build the backend responsible for vehicle registration,
shipment management and gate operations.

### DAY 15 – Database Design

Files:
src/backend/database.py
src/backend/models.py

Tasks:
- [ ] Set up SQLAlchemy.
- [ ] Connect to MySQL (SQLite can be used initially).
- [ ] Create Vehicles table.
- [ ] Create Drivers table.
- [ ] Create Shipments table.
- [ ] Create GateRecords table.
- [ ] Define primary and foreign keys.
- [ ] Test database connectivity.

Expected Output:
Working database with relational tables.

### DAY 16 – FastAPI Setup

File:
src/backend/main.py

Tasks:
- [ ] Install FastAPI.
- [ ] Initialize FastAPI application.
- [ ] Configure database dependency.
- [ ] Create health-check endpoint.
- [ ] Configure API documentation.
- [ ] Run using Uvicorn.

Expected Output:
Working backend at /docs.

### DAY 17 – Vehicle Management APIs

File:
src/backend/routes/vehicles.py

Tasks:
- [ ] Create vehicle registration endpoint.
- [ ] Retrieve all vehicles.
- [ ] Retrieve vehicle by ID.
- [ ] Update vehicle details.
- [ ] Delete vehicle records.
- [ ] Validate duplicate registration numbers.

Expected Output:
Vehicle CRUD APIs.

### DAY 18 – Gate Entry and Exit APIs

File:
src/backend/routes/gate.py

Tasks:
- [ ] Implement truck entry endpoint.
- [ ] Implement truck exit endpoint.
- [ ] Record entry timestamp.
- [ ] Record exit timestamp.
- [ ] Prevent duplicate active entries.
- [ ] Maintain gate activity history.

Expected Output:
Functional gate management APIs.

### DAY 19 – Computer Vision API Integration

File:
src/backend/routes/vision.py

Tasks:
- [ ] Create image upload endpoint.
- [ ] Accept truck images.
- [ ] Invoke plate detection pipeline.
- [ ] Retrieve OCR results.
- [ ] Return registration number.
- [ ] Return confidence and review status.
- [ ] Handle processing errors.

Expected Output:
Image upload API connected to OCR.

### DAY 20 – Backend Testing

File:
tests/test_api.py

Tasks:
- [ ] Test vehicle registration.
- [ ] Test vehicle retrieval.
- [ ] Test gate entry.
- [ ] Test gate exit.
- [ ] Test invalid requests.
- [ ] Test duplicate entries.
- [ ] Verify database updates.

Expected Output:
Tested backend functionality.

WEEK 3 COMPLETION:
- [ ] FastAPI works.
- [ ] Database integration works.
- [ ] Vehicle APIs work.
- [ ] Gate entry and exit work.
- [ ] Vision pipeline connects to backend.

---

# PHASE 4: YARD MANAGEMENT AND DASHBOARD

## WEEK 4 – Yard Operations

Goal: Track vehicles inside the yard and manage
parking locations and dock assignments.

### DAY 21 – Yard Inventory Management

Files:
src/backend/models.py
src/backend/routes/yard.py

Tasks:
- [ ] Create YardSlots table.
- [ ] Register available parking slots.
- [ ] Retrieve available slots.
- [ ] Assign parking slots to trucks.
- [ ] Prevent duplicate slot assignments.
- [ ] Release occupied slots.

Expected Output:
Yard inventory management APIs.

### DAY 22 – Shipment Management

File:
src/backend/routes/shipments.py

Tasks:
- [ ] Register shipments.
- [ ] Retrieve shipment information.
- [ ] Associate shipments with vehicles.
- [ ] Update shipment status.
- [ ] Track loading and unloading.
- [ ] Implement dock door assignments.

Expected Output:
Shipment and dock management APIs.

### DAY 23 – Dashboard Development

File:
dashboard/app.py

Tasks:
- [ ] Create Streamlit application.
- [ ] Display total truck entries.
- [ ] Display trucks currently inside.
- [ ] Display completed exits.
- [ ] Display pending manual verification.
- [ ] Display available parking slots.
- [ ] Display recent gate activity.

Expected Output:
Working yard management dashboard.

### DAY 24 – Gate Capture Interface

File:
dashboard/pages/1_Gate_Capture.py

Tasks:
- [ ] Add truck image upload.
- [ ] Display uploaded image.
- [ ] Display detected license plate.
- [ ] Display OCR output.
- [ ] Display confidence score.
- [ ] Allow manual correction.
- [ ] Allow operator confirmation.
- [ ] Submit confirmed result to backend.

Expected Output:
Interactive gate operator interface.

---

# PHASE 5: TESTING AND DOCUMENTATION

## WEEK 5 – Integration and Finalization

### DAY 25 – Final Integration and Documentation

Files:
README.md
docs/RESULTS.md

Tasks:
- [ ] Integrate computer vision and backend.
- [ ] Integrate backend and dashboard.
- [ ] Test complete truck entry workflow.
- [ ] Test complete truck exit workflow.
- [ ] Test shipment verification.
- [ ] Test yard slot assignment.
- [ ] Record actual model evaluation metrics.
- [ ] Document system architecture.
- [ ] Add screenshots.
- [ ] Document installation instructions.
- [ ] Push completed project to GitHub.

Expected Output:
Complete SmartGate application.

---

# 6. Final Project Features

The completed system should support:

### Computer Vision
- Truck image processing.
- License plate detection.
- Plate extraction.
- OCR recognition.
- Confidence-based validation.
- Detection evaluation.

### Gate Management
- Vehicle registration.
- Driver information.
- Shipment verification.
- Automated gate entry.
- Automated gate exit.
- Gate history.

### Yard Management
- Vehicle tracking.
- Yard occupancy.
- Parking slot assignment.
- Dock door assignment.
- Shipment status tracking.

### Dashboard
- Operational KPIs.
- Gate activity.
- Vehicle inventory.
- Pending verification.
- Yard occupancy.

---

# 7. Project Folder Structure
```
SmartGate/
│
├── src/
│   ├── vision/
│   │   ├── image_processor.py
│   │   ├── plate_detector.py
│   │   ├── plate_ocr.py
│   │   ├── plate_pipeline.py
│   │   ├── plate_validation.py
│   │   └── batch_evaluate.py
│   │
│   ├── backend/
│   │   ├── main.py
│   │   ├── database.py
│   │   ├── models.py
│   │   ├── schemas.py
│   │   └── routes/
│   │       ├── vehicles.py
│   │       ├── gate.py
│   │       ├── vision.py
│   │       ├── yard.py
│   │       └── shipments.py
│   │
│   └── services/
│       └── gate_service.py
│
├── dashboard/
│   ├── app.py
│   └── pages/
│       └── 1_Gate_Capture.py
│
├── data/
│   ├── input/
│   └── processed/
│
├── tests/
│   ├── test_plate_validation.py
│   └── test_api.py
│
├── docs/
│   └── RESULTS.md
│
├── requirements.txt
├── README.md
└── .gitignore
```
---

# 8. Development Rules

1. Complete tasks sequentially.
2. Do not move to the next task until the current task works.
3. Use functions and reusable modules.
4. Avoid writing the entire application inside one Python file.
5. Handle exceptions and invalid inputs.
6. Test each module independently.
7. Maintain Git commits regularly.
8. Document important technical decisions.
9. Never report unmeasured accuracy results.
10. Keep the code understandable and maintainable.

---

# 9. Git Workflow

Initialize repository:

git init

Create development branch:

git checkout -b development

For each completed task:

git add .
git commit -m "Day 1: Implement image loading"

Example commits:

Day 1: Implement image loading
Day 2: Add image properties and resizing
Day 3: Implement color conversion
Day 4: Add image enhancement
Day 5: Implement edge detection

Push repository:

git remote add origin YOUR_GITHUB_REPOSITORY

git push -u origin development

Merge completed development work into main
after testing.

---

# 10. Learning Outcomes

By completing this project, you will gain practical experience in:

- Python programming.
- Computer Vision.
- Image Processing.
- Object Detection.
- OCR.
- Deep Learning inference.
- REST API development.
- Backend engineering.
- Database design.
- SQL.
- Software testing.
- Git collaboration.
- System integration.
- Technical documentation.

---

# 11. Project Completion Checklist

## Computer Vision
- [ ] Image processing completed.
- [ ] License plate detection completed.
- [ ] OCR integration completed.
- [ ] Validation completed.
- [ ] Model evaluation completed.

## Backend
- [ ] Database completed.
- [ ] FastAPI completed.
- [ ] Vehicle APIs completed.
- [ ] Gate APIs completed.
- [ ] Shipment APIs completed.
- [ ] Yard APIs completed.

## Frontend
- [ ] Dashboard completed.
- [ ] Gate capture interface completed.
- [ ] Backend integration completed.

## Final Delivery
- [ ] All tests passed.
- [ ] Documentation completed.
- [ ] Screenshots added.
- [ ] GitHub repository updated.
- [ ] Project demonstration recorded.

---

## Final Goal

Build a working AI-powered yard gate automation prototype
that demonstrates how Computer Vision, OCR, backend APIs,
and database systems can solve real-world logistics problems.

**Project Name:** SmartGate
**Category:** AI / Computer Vision / Backend Development
**Target:** Kaleris Software Engineering Internship
