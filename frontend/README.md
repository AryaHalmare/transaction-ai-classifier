# Transaction AI Classifier - Frontend

React frontend for the AI Transaction Categorizer application.

## Features

- 📄 **PDF & CSV Upload** - Drag and drop file upload
- 🤖 **Automatic Classification** - AI-powered transaction categorization
- 📊 **Results Dashboard** - View all classified transactions
- 🔍 **Search & Filter** - Search by text, filter by category
- ✏️ **Edit & Repredict** - Edit transaction text and re-run predictions
- 📥 **Export** - Download results as JSON or CSV

## Tech Stack

- React 18
- Vite
- Tailwind CSS
- React Router
- Axios
- Lucide React (Icons)

## Setup

1. **Install Dependencies**
   ```bash
   cd frontend
   npm install
   ```

2. **Start Development Server**
   ```bash
   npm run dev
   ```
   The app will run on `http://localhost:3000`

3. **Make sure backend is running**
   The backend should be running on `http://127.0.0.1:8000`

## Project Structure

```
frontend/
├── src/
│   ├── pages/
│   │   ├── LandingPage.jsx      # Upload page
│   │   ├── ProcessingPage.jsx   # Processing screen
│   │   └── ResultsPage.jsx      # Results dashboard
│   ├── components/
│   │   └── TransactionModal.jsx  # Transaction detail modal
│   ├── services/
│   │   └── api.js               # API service functions
│   ├── App.jsx                   # Main app component
│   └── main.jsx                  # Entry point
├── package.json
└── vite.config.js
```

## Usage

1. **Upload File**
   - Go to the landing page
   - Drag and drop a PDF or CSV file
   - Click "Upload & Categorize"

2. **View Results**
   - After processing, you'll see all classified transactions
   - Use search and filters to find specific transactions
   - Click edit icon to modify and re-predict

3. **Export Data**
   - Click "Export JSON" or "Export CSV" to download results

## API Endpoints Used

- `POST /upload/pdf` - Upload and classify PDF
- `POST /upload/csv` - Upload and classify CSV
- `POST /predict/` - Predict single transaction

## Build for Production

```bash
npm run build
```

The built files will be in the `dist/` directory.

