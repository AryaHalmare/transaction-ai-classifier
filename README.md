# Transaction AI Classifier - Complete Project Overview

## Project Purpose

**Transaction AI Classifier** is an end-to-end machine learning system that automatically categorizes financial transactions from bank statements (PDF/CSV) into 12 predefined categories using a fine-tuned DistilBERT model.

---

## Project Architecture

```
transaction-ai-classifier/
├── training/          # ML Model Training Pipeline
├── backend/           # FastAPI Backend Server
├── frontend/          # React Web Application
├── screenshot/        # Screenshots of the UI
└── venv/              # Python Virtual Environment
```

---

## How to Run the Entire Program

Follow these steps to set up, train the model, launch the backend, and start the frontend for a fully working system.

### 1. Clone the Repository and Setup Environment

```bash
git clone <repo-url>
cd transaction-ai-classifier
python -m venv venv
# Windows
.\venv\Scripts\activate
# Linux/Mac
source venv/bin/activate
pip install -r backend/requirements.txt
```

### 2. Train the Model (One-Time Setup)

From the project root, run:

```bash
cd training

# Step 1: Data Preparation
python dataset_builder.py

# Step 2: Stage A Training (classifier head only)
python train_stageA.py

# Step 3: Stage B Training (full fine-tuning)
python train_stageB.py

# Step 4: Copy final model to backend
cd ..
cp -r training/models/final_model backend/models/
```

*If you already have a trained model in `backend/models/final_model`, you can skip the training steps above and use the provided model.*

### 3. Run Backend (API Server)

```bash
cd backend
uvicorn app.main:app --reload
```
Backend API runs on: [http://127.0.0.1:8000](http://127.0.0.1:8000)

### 4. Start Frontend (React App)

```bash
cd ../frontend
npm install           # first time only
npm run dev
```
Frontend runs on: [http://localhost:3000](http://localhost:3000)

### 5. Access the Application

Open your browser and go to [http://localhost:3000](http://localhost:3000)

---

## Screenshots

### Upload Pages

#### Upload Page - Main Interface
![Upload Page 1](Screenshot/Upload_Page_1.png)

#### Upload Page - File Selection
![Upload Page 2](Screenshot/Upload_Page_2.png)

### Transaction Display

#### Display Transactions - View 1
![Display Transaction 1](Screenshot/Display_Transaction_1.png)

#### Display Transactions - View 2
![Display Transaction 2](Screenshot/Display_Transaction_2.png)

#### Display Transactions - View 3
![Display Transaction 3](Screenshot/Display_transaction_3.png)

### Transaction Editing

#### Edit Transaction - View 1
![Edit Transaction 1](Screenshot/Edit_Transaction_1.png)

#### Edit Transaction - View 2
![Edit Transaction 2](Screenshot/Edit_transaction_2.png)

---

## Detailed Component Breakdown

### 1️. **Training Pipeline** (`training/`)

**Purpose:** Train and fine-tune a DistilBERT model on transaction data

#### Components:

**A. Data Preparation (`dataset_builder.py`)**
- **Input:** `data/transactions_50k.csv` (50,000 labeled transactions)
- **Process:**
  - Reads CSV with columns: `description` (transaction text) and `weak_label` (category)
  - Creates label mapping (12 categories → numeric IDs)
  - Performs stratified train/validation/test split (80/10/10)
  - Saves processed datasets and `label_map.json`
- **Output:**
  - `processed/train.csv` - Training data
  - `processed/val.csv` - Validation data
  - `processed/test.csv` - Test data
  - `processed/label_map.json` - Category mapping

**B. Stage A Training (`train_stageA.py`)**
- **Strategy:** Transfer Learning - Freeze BERT, train classifier head
- **Model:** DistilBERT-base-uncased (60M parameters)
- **Process:**
  - Loads pre-trained DistilBERT
  - **Freezes** all BERT encoder layers (no gradient updates)
  - **Trains only** the classification head
  - Uses Hugging Face Trainer API
- **Hyperparameters:**
  - Learning Rate: 5e-4
  - Batch Size: 32
  - Epochs: 3
  - Max Length: 64 tokens
- **Output:** Intermediate model checkpoint

**C. Stage B Training (`train_stageB.py`)**
- **Strategy:** Full Fine-tuning - Unfreeze entire model
- **Process:**
  - Loads Stage A checkpoint
  - **Unfreezes** all DistilBERT layers
  - Fine-tunes entire model end-to-end
  - Lower learning rate for stability
- **Hyperparameters:**
  - Learning Rate: 3e-5 (10x smaller than Stage A)
  - Batch Size: 16
  - Epochs: 2
- **Output:** Final trained model → `models/final_model/`

**Why Two Stages?**
- **Stage A:** Quickly adapts classifier to task without overfitting
- **Stage B:** Fine-tunes entire model for better performance
- **Result:** Better accuracy than single-stage training

---

### 2️. **Backend API** (`backend/`)

**Technology:** FastAPI (Python), PyTorch, Transformers

#### Architecture:

```
backend/
├── app/
│   ├── main.py              # FastAPI app entry point
│   ├── api/
│   │   ├── upload.py        # File upload endpoints
│   │   └── predict.py       # Single prediction endpoint
│   ├── ml/
│   │   ├── model_server.py  # Model loading & inference
│   │   └── preprocess.py    # Text cleaning
│   ├── utils/
│   │   ├── pdf_parser.py    # PDF extraction
│   │   ├── csv_parser.py    # CSV extraction
│   │   └── storage.py       # Result persistence
│   └── schemas/
│       └── predict_schema.py # Request validation
├── models/
│   └── final_model/         # Trained DistilBERT model
└── storage/                 # Classified results (JSON files)
```

#### Detailed Component Explanation:

**A. Main Application (`app/main.py`)**
- **Framework:** FastAPI
- **Features:**
  - CORS enabled for React frontend (localhost:3000)
  - Two router groups: `/upload` and `/predict`
  - Health check endpoint: `GET /`
- **Purpose:** Application entry point, middleware configuration

**B. Upload Endpoints (`app/api/upload.py`)**
- **Endpoints:**
  - `POST /upload/pdf` - Upload and classify PDF files
  - `POST /upload/csv` - Upload and classify CSV files
- **Workflow:**
  1. Receives file upload
  2. Extracts transaction lines (pdf_parser/csv_parser)
  3. **For each transaction:**
     - Cleans text (preprocess.py)
     - Runs through DistilBERT model (model_server.py)
     - Gets category + confidence
  4. Stores all results (storage.py)
  5. Returns classified transactions
- **Response Format:**
  ```json
  {
    "status": "success",
    "total_transactions": 73,
    "data": [
      {
        "transaction": "Paid to BALAJI IDLI GRUH DEBIT ₹120",
        "predicted_category": "Person Transfer",
        "confidence": 1.0
      },
      ...
    ],
    "stored_at": "backend/storage/classified_pdf_20251122_151224.json"
  }
  ```

**C. Prediction Endpoint (`app/api/predict.py`)**
- **Endpoint:** `POST /predict/`
- **Purpose:** Classify a single transaction text
- **Input:**
  ```json
  { "text": "Paid Swiggy 450 rupees" }
  ```
- **Output:**
  ```json
  {
    "transaction": "Paid Swiggy 450 rupees",
    "predicted_category": "Food Delivery",
    "confidence": 0.99
  }
  ```

**D. Model Server (`app/ml/model_server.py`)**
- **Purpose:** Load and serve the trained DistilBERT model
- **Key Features:**
  - **Dynamic Label Loading:** Reads labels from `label_map.json` (ensures consistency)
  - **GPU Support:** Automatically uses CUDA if available
  - **Model Loading:** Loads tokenizer + model at startup
  - **Inference Function:** `predict_category(text)` → (category, confidence)
- **Process:**
  1. Clean text (lowercase, remove special chars)
  2. Tokenize with DistilBERT tokenizer
  3. Run through model (forward pass)
  4. Apply softmax to get probabilities
  5. Return top category + confidence

**E. Text Preprocessing (`app/ml/preprocess.py`)**
- **Function:** `clean_text(text)`
- **Steps:**
  1. Convert to lowercase
  2. Remove extra whitespace
  3. Remove special characters (keep alphanumeric + spaces)
- **Purpose:** Normalize text to match training data format

**F. PDF Parser (`app/utils/pdf_parser.py`)**
- **Library:** pdfplumber
- **Process:**
  1. Opens PDF from bytes
  2. Extracts text from each page
  3. Splits into lines
  4. **Filters** lines containing transaction keywords:
     - "upi", "gpay", "phonepe", "credit", "debit"
     - "amazon", "swiggy", "zomato", "fuel", "petrol"
     - "shop", "store", "payment", "txn", "transaction"
  5. Returns list of transaction strings
- **Limitation:** Keyword-based filtering (may miss some transactions)

**G. CSV Parser (`app/utils/csv_parser.py`)**
- **Library:** pandas
- **Process:**
  1. Reads CSV from bytes
  2. Detects transaction column (checks: "description", "narration", "details", "merchant", "transaction")
  3. If found: returns that column as list
  4. If not found: flattens all text columns
- **Flexible:** Handles various CSV formats

**H. Storage System (`app/utils/storage.py`)**
- **Purpose:** Persist classified transactions
- **Features:**
  - Saves to `backend/storage/` directory
  - Timestamped filenames: `classified_{source}_{timestamp}.json`
  - Includes metadata: source file, timestamp, total count
  - JSON format for easy inspection
- **Function:** `save_classified_transactions(transactions, source)`

---

### 3️. **Frontend Application** (`frontend/`)

**Technology:** React 18, Vite, Tailwind CSS, React Router

#### Architecture:

```
frontend/
├── src/
│   ├── pages/
│   │   ├── LandingPage.jsx      # File upload interface
│   │   ├── ProcessingPage.jsx  # Processing status
│   │   └── ResultsPage.jsx     # Results dashboard
│   ├── components/
│   │   └── TransactionModal.jsx # Transaction detail/edit modal
│   ├── services/
│   │   └── api.js              # API client functions
│   ├── App.jsx                 # Router configuration
│   └── main.jsx                # React entry point
```

#### Detailed Component Explanation:

**A. Landing Page (`pages/LandingPage.jsx`)**
- **Purpose:** File upload interface
- **Features:**
  - Drag-and-drop file upload
  - Click to browse files
  - File type validation (PDF/CSV only)
  - File preview (name, size)
  - "Use Sample CSV" button (generates sample file)
  - Responsive design with Tailwind CSS
- **User Flow:** Upload → Navigate to Processing Page

**B. Processing Page (`pages/ProcessingPage.jsx`)**
- **Purpose:** Show upload and processing status
- **States:**
  1. **Uploading:** Progress bar (0-60%)
  2. **Processing:** "Extracting transactions..." (60-100%)
  3. **Complete:** Shows transaction count, auto-redirects
  4. **Error:** Error message with retry option
- **Features:**
  - Real-time progress updates
  - Loading spinner animation
  - File type icon display
  - Automatic navigation to results

**C. Results Page (`pages/ResultsPage.jsx`)**
- **Purpose:** Display and manage classified transactions
- **Features:**
  - **Summary Bar:**
    - Total transactions count
    - Category-wise counts
  - **Filters:**
    - Search by transaction text
    - Filter by category (dropdown)
    - Sort by confidence/category/transaction
  - **Transaction Table:**
    - Transaction text (truncated)
    - Category badge (color-coded)
    - Confidence bar + percentage
    - Edit button (opens modal)
  - **Export Buttons:**
    - Export JSON (full data with metadata)
    - Export CSV (transaction, category, confidence)
- **State Management:** Uses React hooks (useState, useMemo)

**D. Transaction Modal (`components/TransactionModal.jsx`)**
- **Purpose:** Edit and re-predict individual transactions
- **Features:**
  - View full transaction text
  - Edit transaction text (textarea)
  - "Re-run Prediction" button
  - Shows current prediction
  - Shows new prediction after re-running
  - Save changes (updates main table)
  - Cancel option
- **API Call:** Uses `predictSingle()` from API service

**E. API Service (`services/api.js`)**
- **Purpose:** Centralized API client
- **Functions:**
  - `uploadPDF(file)` → POST /upload/pdf
  - `uploadCSV(file)` → POST /upload/csv
  - `predictSingle(text)` → POST /predict/
  - `checkHealth()` → GET /
- **Library:** Axios
- **Base URL:** `http://127.0.0.1:8000`

---

## Complete Data Flow

### Training Phase (One-Time Setup):

```
Raw Data (50k transactions)
    ↓
dataset_builder.py
    ├── Load CSV
    ├── Create label mapping
    ├── Stratified split
    └── Save train/val/test + label_map.json
    ↓
train_stageA.py
    ├── Load DistilBERT-base-uncased
    ├── Freeze encoder layers
    ├── Train classifier head (3 epochs)
    └── Save checkpoint
    ↓
train_stageB.py
    ├── Load Stage A checkpoint
    ├── Unfreeze all layers
    ├── Fine-tune entire model (2 epochs)
    └── Save final_model/
    ↓
Copy to backend/models/final_model/
```

### Inference Phase (Runtime):

```
User uploads PDF/CSV
    ↓
Frontend (LandingPage)
    ├── File validation
    └── POST /upload/pdf or /upload/csv
    ↓
Backend (upload.py)
    ├── Receive file
    ├── Extract transactions (pdf_parser/csv_parser)
    └── For each transaction:
        ├── clean_text() → preprocess.py
        ├── predict_category() → model_server.py
        │   ├── Tokenize
        │   ├── Model forward pass
        │   ├── Softmax
        │   └── Return (category, confidence)
        └── Store result
    ↓
storage.py
    └── Save to JSON file
    ↓
Return response to frontend
    ↓
Frontend (ResultsPage)
    ├── Display transactions
    ├── Filters & search
    └── Export options
```

---

## Transaction Categories (12 Classes)

1. **Bills & Utilities** - Electricity, water, internet bills
2. **Entertainment** - Movies, streaming, games
3. **Food Delivery** - Swiggy, Zomato, food orders
4. **Fuel** - Petrol, diesel, gas stations
5. **Groceries** - Supermarkets, grocery stores
6. **Medical** - Pharmacy, hospitals, medical expenses
7. **Other** - Uncategorized transactions
8. **Person Transfer** - UPI transfers, peer-to-peer payments
9. **Rent** - House rent, property payments
10. **Salary** - Income, salary credits
11. **Shopping** - Online/offline shopping, retail
12. **Travel** - Uber, Ola, flights, hotels

---

## Technology Stack

### Backend:
- **Framework:** FastAPI (Python web framework)
- **ML Framework:** PyTorch
- **NLP Library:** Hugging Face Transformers
- **Model:** DistilBERT-base-uncased (60M parameters)
- **Data Processing:** pandas, pdfplumber
- **Server:** Uvicorn (ASGI server)

### Frontend:
- **Framework:** React 18
- **Build Tool:** Vite
- **Styling:** Tailwind CSS
- **Routing:** React Router v6
- **HTTP Client:** Axios
- **Icons:** Lucide React

### Training:
- **ML Framework:** PyTorch + Transformers
- **Training API:** Hugging Face Trainer
- **Data:** Hugging Face Datasets
- **Acceleration:** Hugging Face Accelerate

---

## Dependencies

### Backend (`requirements.txt`):
```
fastapi          # Web framework
uvicorn          # ASGI server
transformers     # Hugging Face transformers
torch            # PyTorch
pandas           # Data manipulation
pdfplumber       # PDF parsing
pydantic         # Data validation
python-multipart # File uploads
scikit-learn     # Data splitting
datasets         # Hugging Face datasets
accelerate       # Training acceleration
```

### Frontend (`package.json`):
```json
{
  "react": "^18.2.0",
  "react-dom": "^18.2.0",
  "react-router-dom": "^6.20.0",
  "axios": "^1.6.2",
  "lucide-react": "^0.294.0",
  "vite": "^5.0.8",
  "tailwindcss": "^3.3.6"
}
```

---

## Model Performance

- **Model:** DistilBERT-base-uncased
- **Training Data:** 50,000 transactions
- **Categories:** 12 classes
- **Training Strategy:** Two-stage fine-tuning
- **Inference Speed:** ~50-100ms per transaction (CPU)
- **Accuracy:** Model trained and ready for production use

---

## Data Storage

### Training Data:
- **Location:** `training/data/transactions_50k.csv`
- **Format:** CSV with `description` and `weak_label` columns
- **Size:** 50,000 labeled transactions

### Model Artifacts:
- **Location:** `backend/models/final_model/`
- **Contents:**
  - `model.safetensors` - Model weights
  - `config.json` - Model configuration
  - `tokenizer.json` - Tokenizer files
  - `vocab.txt` - Vocabulary

### Classified Results:
- **Location:** `backend/storage/`
- **Format:** JSON files
- **Naming:** `classified_{source}_{timestamp}.json`
- **Contents:**
  - Source file name
  - Timestamp
  - Total transaction count
  - Array of classified transactions

---

## Security & Best Practices

### Implemented:
- ✅ CORS configuration for frontend
- ✅ Input validation (Pydantic schemas)
- ✅ File type validation
- ✅ Error handling in API endpoints
- ✅ Text sanitization (preprocessing)

### Future Improvements:
- ⚠️ Authentication/Authorization
- ⚠️ Rate limiting
- ⚠️ File size limits
- ⚠️ Database for persistent storage
- ⚠️ API key management

---

## Use Cases

1. **Personal Finance Apps** - Automatic expense categorization
2. **Accounting Software** - Bookkeeping automation
3. **Banking Apps** - Transaction insights
4. **Expense Tracking** - Budget management
5. **Financial Analytics** - Spending pattern analysis

---

## Project Status

### Completed:
- ML model training pipeline
- Backend API with all endpoints
- Frontend React application
- File upload and processing
- Automatic classification
- Results storage
- Export functionality
- Search and filtering
- Transaction editing

### Future Enhancements:
- Database integration (PostgreSQL/MongoDB)
- User authentication
- Batch processing API
- Model retraining pipeline
- Analytics dashboard
- Mobile app
- Multi-language support

---

## Key Achievements

1. **End-to-End ML System** - Complete pipeline from training to deployment
2. **Production-Ready API** - FastAPI with proper error handling
3. **Modern Frontend** - React with beautiful UI
4. **Automatic Classification** - Handles PDF and CSV inputs
5. **Scalable Architecture** - Modular, maintainable codebase

---

## File Structure Summary

```
transaction-ai-classifier/
├── training/              # ML Training
│   ├── data/             # Raw training data
│   ├── processed/        # Processed datasets
│   ├── dataset_builder.py
│   ├── train_stageA.py
│   └── train_stageB.py
│
├── backend/              # FastAPI Backend
│   ├── app/
│   │   ├── api/         # API endpoints
│   │   ├── ml/          # ML model serving
│   │   ├── utils/       # Utilities (parsers, storage)
│   │   └── main.py      # App entry
│   ├── models/          # Trained model
│   └── storage/         # Classified results
│
├── frontend/             # React Frontend
│   ├── src/
│   │   ├── pages/       # Page components
│   │   ├── components/  # Reusable components
│   │   └── services/    # API client
│   └── package.json
│
└── venv/                 # Python environment
```

---

## Learning Outcomes

This project demonstrates:
- **ML Engineering:** Model training, deployment, inference
- **Full-Stack Development:** Backend API + Frontend UI
- **NLP:** Transformer models, text classification
- **Software Architecture:** Modular design, separation of concerns
- **API Design:** RESTful endpoints, proper error handling
- **Modern Web Development:** React, Tailwind CSS, Vite

---

**Project Status:** **Fully Functional**

The system is complete and ready for use. Users can upload bank statements, get automatic transaction categorization, and export results for further analysis.
