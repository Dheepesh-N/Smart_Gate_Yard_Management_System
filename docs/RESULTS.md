# SmartGate – Project Results and Testing Report

**Project:** SmartGate – Intelligent Truck Gate Management System  
**Report updated:** 30 November 2026  
**Purpose:** Record computer-vision evaluation, local CPU performance, cloud GPU performance, and backend API test results.

---

## 1. Project overview

SmartGate processes truck images to recognize vehicle registration plates and connect the result to gate-management workflows.

**Processing flow**

1. Truck image input
2. OpenCV image preprocessing
3. YOLO license-plate detection
4. License-plate crop extraction
5. PaddleOCR text recognition
6. Plate normalization and Indian registration-format validation
7. FastAPI backend
8. Vehicle and gate-record database operations

---

## 2. License-plate detector evaluation

**Validation dataset**

| Metric | Result |
|---|---:|
| Validation images | 94 |
| Ground-truth plate boxes | 118 |
| Predicted plate boxes | 121 |
| Matched detections | 116 |
| False positives (FP) | 5 |
| False negatives (FN) | 2 |
| Precision | 95.87% |
| Recall | 98.31% |
| F1-score | 97.07% |

**Interpretation:** The YOLO detector achieved a 97.07% F1-score on this validation run. These figures evaluate plate localization, not exact OCR character recognition.

---

## 3. Local computer performance – CPU

**Environment recorded**

- Operating system: Windows 11
- Processor: Intel Core i3-N305
- RAM: 8 GB
- Python: 3.13.1
- Execution: Local FastAPI endpoint
- OCR: PaddleOCR
- Detector: YOLO license-plate model

### Five-request API benchmark

| Request | Detection | Preprocessing | OCR | Pipeline total |
|---:|---:|---:|---:|---:|
| 1 | 14.303 s | 0.076 s | 46.766 s | 61.150 s |
| 2 | 0.783 s | 0.077 s | 46.589 s | 47.456 s |
| 3 | 0.364 s | 0.054 s | 44.419 s | 44.846 s |
| 4 | 0.181 s | 0.044 s | 46.299 s | 46.529 s |
| 5 | 0.284 s | 0.046 s | 44.940 s | 45.335 s |
| **Average** | **3.183 s** | **0.059 s** | **45.803 s** | **49.063 s** |

**Observation:** PaddleOCR was the dominant time-consuming stage in this local benchmark. The first detection request was slower than subsequent requests, so the average detection time is affected by startup/warm-up.

---

## 4. Cloud GPU performance – Colab

### Repeated single-image pipeline benchmark

**Test:** The same image (`truck_2.png`) was processed five times in one Colab runtime.

| Run | Detection | Preprocessing | OCR | External total |
|---:|---:|---:|---:|---:|
| 1 | 20.85 ms | 1.64 ms | 372.69 ms | 0.40 s |
| 2 | 24.79 ms | 1.92 ms | 415.79 ms | 0.44 s |
| 3 | 29.63 ms | 2.15 ms | 423.44 ms | 0.46 s |
| 4 | 27.05 ms | 2.38 ms | 402.58 ms | 0.43 s |
| 5 | 25.21 ms | 1.90 ms | 399.88 ms | 0.43 s |
| **Average** | **25.51 ms** | **2.00 ms** | **402.88 ms** | **0.432 s** |

All five runs returned the same recognized plate text (`RJ09GA0165`), confidence (`0.998`), and accepted status in that test. This consistency does not independently prove that the recognized text matches the image's ground truth.

### 27-image batch run

| Metric | Result |
|---|---:|
| Images processed | 27 |
| Total processing time | 27.81 s |
| Average time per image | 1.03 s |
| Fastest image | 0.43 s |
| Slowest image | 5.59 s |
| Accepted / format-valid | 12 |
| Needs verification | 14 |
| No plate text detected | 1 |

**Observation:** Runtime varied by image. One image required substantially longer OCR processing than the typical cases.

**Important:** The 27-image result is a batch benchmark. It is separate from the five repeated runs on one image.

---

## 5. Local CPU and cloud GPU comparison

| Measurement | Local CPU API benchmark | Colab pipeline benchmark |
|---|---:|---:|
| Test method | 5 API requests | 5 repeated pipeline runs |
| Average total time | 49.063 s | 0.432 s |
| Average OCR time | 45.803 s | 402.88 ms |

The observed average total-time ratio is approximately **113.6×** in favour of the Colab run.

**Comparison limitation:** The local measurement was made through FastAPI, while the Colab measurement called the pipeline directly. They used the same core recognition pipeline, but the measurement paths are not perfectly identical. Treat 113.6× as an indicative observed ratio, not a controlled hardware-only speedup claim. The exact Colab GPU model and PaddleOCR's actual device placement should be recorded from the runtime before making a definitive GPU acceleration claim.

---

## 6. Backend API testing – Day 20

**Test file:** `tests/test_api.py`  
**Command:**

```powershell
python -m pytest tests/test_api.py -v
```

**Environment:** Python 3.13.1, Windows 11, project `.venv`

| Test coverage | Result |
|---|---|
| Vehicle registration | Passed |
| Get all vehicles | Passed |
| Get vehicle by ID | Passed |
| Invalid vehicle registration | Passed |
| Duplicate vehicle registration | Passed |
| Vehicle not found | Passed |
| Gate entry | Passed |
| Duplicate gate entry prevention | Passed |
| Entry for unregistered vehicle | Passed |
| Gate exit | Passed |
| Exit without an active entry | Passed |
| Database update after entry | Passed |
| Database update after exit | Passed |
| Active vehicle listing | Passed |
| Gate history | Passed |
| Database health check | Passed |

**Pytest summary**

```text
16 passed, 1 warning in 68.63s
```

The warning was from Paddle's optional `ccache` utility not being installed. It did not cause a test failure.

**Database safety:** The tests use a temporary SQLite database through a dependency override; they do not need to modify the normal project database.

---

## 7. Important evaluation limitations and next improvements

- YOLO precision, recall, and F1 measure plate detection, not OCR character accuracy.
- OCR confidence is not the same as exact-match accuracy.
- Format validation (`is_valid`) only indicates whether the recognized text matches an accepted format; it does not prove that every character is correct.
- Build a labelled test set containing each image's correct registration number.
- Report OCR exact-match accuracy, character error rate (CER), and the number of unreadable/failed images.
- Test different lighting, angles, motion blur, dirt, night-time images, and multiple vehicles.
- Record the exact Colab GPU model, Paddle version, Paddle CUDA support, and active Paddle device.
- Repeat local and cloud benchmarks using the same images, same number of warm-up runs, same number of measured runs, and the same timing boundaries.

---

## 8. Current project status

| Component | Recorded status |
|---|---|
| YOLO plate detection | Evaluated on 94 validation images |
| PaddleOCR integration | Integrated and tested in the pipeline |
| Plate normalization and format validation | Implemented; unit tests previously passed |
| FastAPI backend | API tests passed |
| SQLite database integration | Entry/exit persistence tests passed |
| Local CPU benchmark | Recorded |
| Colab pipeline benchmark | Recorded |
| Ground-truth OCR accuracy evaluation | Still required |
| Controlled CPU-vs-GPU benchmark | Still required |

**Overall:** SmartGate has a working prototype pipeline and backend with encouraging detector metrics and recorded local/cloud runtime measurements. The next major evaluation task is a ground-truth OCR accuracy study and a controlled CPU-versus-GPU benchmark.
