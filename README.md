# SmartGate – AI-Powered Gate Automation & Yard Management System

An intelligent Gate Automation and Yard Management System that combines Computer Vision, YOLO-based object detection, Optical Character Recognition (OCR), and backend automation to streamline vehicle entry, exit, verification, and yard operations.

SmartGate aims to reduce manual gate operations, improve vehicle identification accuracy, and provide better visibility into vehicle movement and yard availability.

---

## Project Overview

SmartGate is designed to automate vehicle identification and gate management in logistics facilities, warehouses, and industrial premises.

The system uses Computer Vision to detect vehicle number plates, extracts registration numbers using OCR, and verifies vehicle information against registered records.

It also provides a dashboard for managing vehicles, gate operations, shipments, and yard availability.

### Main Workflow

```text
Vehicle Camera / Image
        |
        v
Vehicle Detection
        |
        v
YOLO Number Plate Detection
        |
        v
Number Plate Extraction
        |
        v
Image Preprocessing
        |
        v
PaddleOCR Text Recognition
        |
        v
Plate Normalization & Validation
        |
        v
Vehicle Verification
        |
        v
FastAPI Backend
        |
        v
Database
        |
        v
SmartGate Dashboard
```

---

## Key Features

### 1. AI-Based Number Plate Detection
- YOLO-based license plate detection.
- Custom-trained YOLO model for vehicle number plates.
- Automatic identification of number plate regions.
- Bounding-box-based plate localization.

### 2. Automatic Number Plate Recognition
- PaddleOCR integration for text extraction.
- Image preprocessing to improve recognition.
- Plate text normalization.
- Indian vehicle registration number validation.
- Confidence-based recognition results.

### 3. Vehicle Management
- Register and manage vehicle information.
- Retrieve registered vehicle records.
- Verify detected number plates against vehicle records.

### 4. Gate Management
- Vehicle entry and exit management.
- Vehicle verification through the backend.
- Gate operation records.
- Vehicle movement tracking.

### 5. Shipment Management
- Shipment record management.
- Vehicle and shipment information handling.
- Shipment tracking through the backend.

### 6. Yard Management
- Yard slot management.
- Available and occupied slot tracking.
- Vehicle occupancy information.
- Yard utilization overview.

### 7. Dashboard
- Registered vehicle statistics.
- Trucks currently inside.
- Total shipment statistics.
- Available and occupied yard slots.
- Vehicle, gate, shipment, and yard management pages.

### 8. Live Camera Integration – Experimental
- Smartphone camera used as an IP camera.
- Live video stream testing through OpenCV.
- YOLO-based plate detection on camera frames.
- Entry and exit camera processing experiments.
- Live CCTV automation is under development and is not yet part of the deployed dashboard.

---

## Technology Stack

| Category | Technologies |
|---|---|
| Programming Language | Python |
| Computer Vision | OpenCV |
| Object Detection | YOLO11 |
| OCR | PaddleOCR |
| Backend | FastAPI |
| Database | SQLite |
| ORM | SQLAlchemy |
| API Testing | Pytest |
| Frontend | HTML, CSS, JavaScript |
| Dashboard | Streamlit |
| Version Control | Git & GitHub |

---

## Machine Learning Model

### YOLO License Plate Detection

A custom YOLO11 model was trained using a dataset of truck and vehicle number plate images.

**Training Configuration**

| Parameter | Value |
|---|---|
| Model | YOLO11n |
| Dataset Images | 470 |
| Training Images | 376 |
| Validation Images | 94 |
| Image Size | 416 |
| Epochs | 30 |
| Batch Size | 2 |
| Training Device | CPU |
| Class | License Plate |

### Model Evaluation Results

Evaluation was performed using 94 validation images.

| Metric | Result |
|---|---:|
| Ground Truth Boxes | 118 |
| Predicted Boxes | 121 |
| Matched Detections | 116 |
| False Positives | 5 |
| False Negatives | 2 |
| Precision | 95.87% |
| Recall | 98.31% |
| F1 Score | 97.07% |

### OCR Evaluation

PaddleOCR was tested on the 116 matched plate detections.

| Metric | Result |
|---|---:|
| Successfully Extracted Plates | 116 |
| Extraction Rate | 100% |

*Note: The OCR result represents successful text extraction on the tested matched detections. It does not necessarily mean every extracted character was an exact ground-truth match.*

---

## System Architecture

SmartGate is organized into three major layers:

**1. Vision Layer**
- OpenCV image processing.
- YOLO number plate detection.
- Plate cropping and enhancement.
- PaddleOCR text extraction.
- Number plate validation.

**2. Backend Layer**
- FastAPI REST API.
- Vehicle verification.
- Gate operations.
- Shipment management.
- Yard management.
- SQLAlchemy database integration.

**3. Application Layer**
- Dashboard overview.
- Vehicle management.
- Gate management.
- Shipment management.
- Yard management.
- Vision testing interface.

---

## Project Structure

```text
SmartGate/
│
├── src/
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
│   └── vision/
│       ├── plate_pipeline.py
│       ├── plate_ocr.py
│       ├── plate_validation.py
│       └── dual_camera_ocr.py
│
├── dashboard/
│   └── app.py
│
├── frontend/
│   ├── index.html
│   ├── dashboard.js
│   └── pages/
│
├── models/
│   └── license_plate.pt
│
├── data/
│   └── license_plate.yaml
│
├── docs/
│   └── RESULTS.md
│
├── reports/
│
├── tests/
│
├── .gitignore
├── requirements.txt
└── README.md
```

---

## Installation and Setup

### Prerequisites

- Python 3.10 or later (a compatible version for the installed dependencies).
- Git.
- Visual Studio Code or another Python IDE.

### 1. Clone the Repository

```bash
git clone https://github.com/Dheepesh-N/Smart_Gate_Yard_Management_System.git
```

```bash
cd Smart_Gate_Yard_Management_System
```

### 2. Create a Virtual Environment

```bash
python -m venv .venv
```

### 3. Activate the Environment

Windows PowerShell:

```powershell
.venv\Scripts\activate
```

### 4. Install Dependencies

```bash
pip install -r requirements.txt
```

### 5. Run the FastAPI Backend

```bash
uvicorn src.backend.main:app --reload
```

Backend API:

```text
http://127.0.0.1:8000
```

API Documentation:

```text
http://127.0.0.1:8000/docs
```

### 6. Run the Streamlit Dashboard

```bash
streamlit run dashboard/app.py
```

Dashboard:

```text
http://localhost:8501
```

---

## Testing

SmartGate includes automated tests for the number plate validation and backend API functionality.

### Number Plate Validation Tests

```bash
pytest tests/test_plate_validation.py -v
```

**Result:** 23 tests passed.

### Backend API Tests

```bash
pytest tests/test_api.py -v
```

**Result:** 16 tests passed.

---

## Deployment Status

The project currently runs locally.

The public cloud deployment is planned using the following architecture:

| Component | Planned Service |
|---|---|
| Public Dashboard | Streamlit Community Cloud |
| Alternative Frontend Hosting | Cloudflare Pages |
| Cloud Backend | Cloudflare Workers |
| Cloud Database | Cloudflare D1 |
| Browser AI Inference | ONNX Runtime Web + WebGPU |
| AI Development and Testing | Local Laptop |

The Cloudflare architecture is being explored for browser-side AI processing, where supported devices can use their own GPU through WebGPU with CPU fallback.

The live camera and dual-camera processing workflow is still experimental.

---

## Future Enhancements

- Complete live entry and exit camera integration.
- Vehicle tracking to avoid duplicate detections.
- Automatic selection of the clearest vehicle image.
- Improve OCR accuracy under different lighting conditions.
- Integrate automated entry and exit event processing.
- Add secure cloud database integration.
- Implement role-based administrator access.
- Deploy the public dashboard.
- Add real-time dashboard updates.
- Integrate physical gate control and safety mechanisms in a future version.

---

## Project Objectives

- Reduce manual vehicle registration and verification.
- Automate vehicle number plate identification.
- Improve gate entry and exit monitoring.
- Maintain accurate vehicle movement records.
- Improve yard visibility and slot utilization.
- Demonstrate the practical application of Computer Vision and AI in logistics operations.

---

## Developer

**Dheepesh N**

B.Tech – Artificial Intelligence and Machine Learning

GitHub: [Dheepesh-N](https://github.com/Dheepesh-N)

Project Repository: [Smart_Gate_Yard_Management_System](https://github.com/Dheepesh-N/Smart_Gate_Yard_Management_System)

---

*SmartGate – Making vehicle entry, exit, and yard management smarter through AI and automation.*
