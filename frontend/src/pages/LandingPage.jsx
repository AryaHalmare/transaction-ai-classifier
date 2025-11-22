import { useState, useRef } from 'react';
import { useNavigate } from 'react-router-dom';
import { Upload, FileText, FileSpreadsheet, Sparkles } from 'lucide-react';

function LandingPage() {
  const [isDragging, setIsDragging] = useState(false);
  const [selectedFile, setSelectedFile] = useState(null);
  const fileInputRef = useRef(null);
  const navigate = useNavigate();

  const handleDragOver = (e) => {
    e.preventDefault();
    setIsDragging(true);
  };

  const handleDragLeave = (e) => {
    e.preventDefault();
    setIsDragging(false);
  };

  const handleDrop = (e) => {
    e.preventDefault();
    setIsDragging(false);
    
    const files = Array.from(e.dataTransfer.files);
    if (files.length > 0) {
      handleFileSelect(files[0]);
    }
  };

  const handleFileSelect = (file) => {
    const validTypes = ['application/pdf', 'text/csv', 'application/vnd.ms-excel'];
    const validExtensions = ['.pdf', '.csv'];
    const fileExtension = '.' + file.name.split('.').pop().toLowerCase();
    
    if (validTypes.includes(file.type) || validExtensions.includes(fileExtension)) {
      setSelectedFile(file);
    } else {
      alert('Please upload a PDF or CSV file');
    }
  };

  const handleFileInputChange = (e) => {
    if (e.target.files.length > 0) {
      handleFileSelect(e.target.files[0]);
    }
  };

  const handleUpload = async () => {
    if (!selectedFile) {
      alert('Please select a file first');
      return;
    }

    // Store file in sessionStorage for processing page
    sessionStorage.setItem('uploadFile', JSON.stringify({
      name: selectedFile.name,
      type: selectedFile.type,
      size: selectedFile.size,
    }));

    // Navigate to processing page with file
    navigate('/processing', { 
      state: { file: selectedFile }
    });
  };

  const createSampleCSV = () => {
    const sampleData = `description
Paid Swiggy 450 rupees
Uber Ride 320
Grocery Store 500
Fuel Station 2000
Netflix Subscription 799
Medical Store 350`;
    
    const blob = new Blob([sampleData], { type: 'text/csv' });
    const url = window.URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = 'sample_transactions.csv';
    a.click();
    window.URL.revokeObjectURL(url);
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 to-indigo-100">
      <div className="container mx-auto px-4 py-16">
        {/* Header */}
        <div className="text-center mb-12">
          <div className="flex items-center justify-center gap-3 mb-4">
            <Sparkles className="w-10 h-10 text-blue-600" />
            <h1 className="text-5xl font-bold text-gray-900">AI Transaction Categorizer</h1>
          </div>
          <p className="text-xl text-gray-600 mt-2">
            Automatically categorize your bank transactions using AI
          </p>
        </div>

        {/* Main Upload Card */}
        <div className="max-w-2xl mx-auto">
          <div className="bg-white rounded-2xl shadow-xl p-8">
            <h2 className="text-2xl font-semibold text-gray-800 mb-6 text-center">
              Upload Your Bank Statement
            </h2>

            {/* Drag and Drop Zone */}
            <div
              onDragOver={handleDragOver}
              onDragLeave={handleDragLeave}
              onDrop={handleDrop}
              onClick={() => fileInputRef.current?.click()}
              className={`border-2 border-dashed rounded-xl p-12 text-center cursor-pointer transition-all ${
                isDragging
                  ? 'border-blue-500 bg-blue-50'
                  : selectedFile
                  ? 'border-green-500 bg-green-50'
                  : 'border-gray-300 hover:border-blue-400 hover:bg-gray-50'
              }`}
            >
              <input
                ref={fileInputRef}
                type="file"
                accept=".pdf,.csv"
                onChange={handleFileInputChange}
                className="hidden"
              />
              
              {selectedFile ? (
                <div className="space-y-4">
                  <div className="flex items-center justify-center">
                    {selectedFile.type === 'application/pdf' ? (
                      <FileText className="w-16 h-16 text-green-600" />
                    ) : (
                      <FileSpreadsheet className="w-16 h-16 text-green-600" />
                    )}
                  </div>
                  <div>
                    <p className="text-lg font-semibold text-gray-800">{selectedFile.name}</p>
                    <p className="text-sm text-gray-500 mt-1">
                      {(selectedFile.size / 1024).toFixed(2)} KB
                    </p>
                  </div>
                  <button
                    onClick={(e) => {
                      e.stopPropagation();
                      setSelectedFile(null);
                    }}
                    className="text-sm text-red-600 hover:text-red-700"
                  >
                    Remove file
                  </button>
                </div>
              ) : (
                <div className="space-y-4">
                  <Upload className="w-16 h-16 text-gray-400 mx-auto" />
                  <div>
                    <p className="text-lg font-medium text-gray-700">
                      Drag and drop your file here
                    </p>
                    <p className="text-sm text-gray-500 mt-2">or click to browse</p>
                  </div>
                  <div className="flex items-center justify-center gap-4 mt-4">
                    <div className="flex items-center gap-2 text-sm text-gray-600">
                      <FileText className="w-5 h-5" />
                      <span>PDF</span>
                    </div>
                    <div className="flex items-center gap-2 text-sm text-gray-600">
                      <FileSpreadsheet className="w-5 h-5" />
                      <span>CSV</span>
                    </div>
                  </div>
                </div>
              )}
            </div>

            {/* Upload Button */}
            <div className="mt-6 space-y-3">
              <button
                onClick={handleUpload}
                disabled={!selectedFile}
                className={`w-full py-3 px-6 rounded-lg font-semibold text-white transition-all ${
                  selectedFile
                    ? 'bg-blue-600 hover:bg-blue-700 shadow-lg hover:shadow-xl'
                    : 'bg-gray-300 cursor-not-allowed'
                }`}
              >
                {selectedFile ? 'Upload & Categorize' : 'Select a file first'}
              </button>

              <button
                onClick={createSampleCSV}
                className="w-full py-2 px-4 text-sm text-blue-600 hover:text-blue-700 hover:underline"
              >
                Use Sample CSV File
              </button>
            </div>
          </div>

          {/* Info Cards */}
          <div className="grid md:grid-cols-3 gap-4 mt-8">
            <div className="bg-white rounded-lg p-4 shadow-md">
              <h3 className="font-semibold text-gray-800 mb-2">📄 PDF Support</h3>
              <p className="text-sm text-gray-600">
                Upload bank statement PDFs from PhonePe, Paytm, or any bank
              </p>
            </div>
            <div className="bg-white rounded-lg p-4 shadow-md">
              <h3 className="font-semibold text-gray-800 mb-2">📊 CSV Support</h3>
              <p className="text-sm text-gray-600">
                Upload transaction data in CSV format with description column
              </p>
            </div>
            <div className="bg-white rounded-lg p-4 shadow-md">
              <h3 className="font-semibold text-gray-800 mb-2">🤖 AI Powered</h3>
              <p className="text-sm text-gray-600">
                Automatic categorization using machine learning
              </p>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}

export default LandingPage;

