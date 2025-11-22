import { useState, useEffect } from 'react';
import { useNavigate, useLocation } from 'react-router-dom';
import { Loader2, CheckCircle, FileText, FileSpreadsheet } from 'lucide-react';
import { uploadPDF, uploadCSV } from '../services/api';

function ProcessingPage() {
  const navigate = useNavigate();
  const location = useLocation();
  const file = location.state?.file;

  const [status, setStatus] = useState('uploading'); // uploading, processing, complete, error
  const [progress, setProgress] = useState(0);
  const [result, setResult] = useState(null);
  const [error, setError] = useState(null);

  useEffect(() => {
    if (!file) {
      navigate('/');
      return;
    }

    processFile();
  }, [file]);

  const processFile = async () => {
    try {
      setStatus('uploading');
      setProgress(20);

      // Simulate upload progress
      const uploadProgress = setInterval(() => {
        setProgress((prev) => {
          if (prev < 60) return prev + 2;
          clearInterval(uploadProgress);
          return 60;
        });
      }, 100);

      setStatus('processing');
      setProgress(60);

      // Call appropriate API based on file type
      let response;
      if (file.type === 'application/pdf' || file.name.endsWith('.pdf')) {
        response = await uploadPDF(file);
      } else {
        response = await uploadCSV(file);
      }

      clearInterval(uploadProgress);
      setProgress(100);
      setStatus('complete');
      setResult(response);

      // Navigate to results after 1 second
      setTimeout(() => {
        navigate('/results', { state: { data: response, fileName: file.name } });
      }, 1000);
    } catch (err) {
      setStatus('error');
      setError(err.response?.data?.detail || err.message || 'An error occurred');
      console.error('Processing error:', err);
    }
  };

  if (status === 'error') {
    return (
      <div className="min-h-screen bg-gradient-to-br from-blue-50 to-indigo-100 flex items-center justify-center">
        <div className="bg-white rounded-2xl shadow-xl p-8 max-w-md w-full mx-4">
          <div className="text-center">
            <div className="w-16 h-16 bg-red-100 rounded-full flex items-center justify-center mx-auto mb-4">
              <span className="text-3xl">⚠️</span>
            </div>
            <h2 className="text-2xl font-bold text-gray-900 mb-2">Error</h2>
            <p className="text-gray-600 mb-6">{error}</p>
            <button
              onClick={() => navigate('/')}
              className="w-full py-3 px-6 bg-blue-600 text-white rounded-lg font-semibold hover:bg-blue-700"
            >
              Go Back
            </button>
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 to-indigo-100 flex items-center justify-center">
      <div className="bg-white rounded-2xl shadow-xl p-8 max-w-md w-full mx-4">
        <div className="text-center">
          {/* File Icon */}
          <div className="mb-6">
            {file?.type === 'application/pdf' || file?.name?.endsWith('.pdf') ? (
              <FileText className="w-20 h-20 text-blue-600 mx-auto" />
            ) : (
              <FileSpreadsheet className="w-20 h-20 text-blue-600 mx-auto" />
            )}
          </div>

          {/* Status Messages */}
          {status === 'uploading' && (
            <>
              <h2 className="text-2xl font-bold text-gray-900 mb-2">Uploading...</h2>
              <p className="text-gray-600 mb-6">Sending your file to the server</p>
            </>
          )}

          {status === 'processing' && (
            <>
              <h2 className="text-2xl font-bold text-gray-900 mb-2">Processing</h2>
              <p className="text-gray-600 mb-2">Extracting transactions from your file...</p>
              <p className="text-sm text-gray-500">This may take a moment</p>
            </>
          )}

          {status === 'complete' && (
            <>
              <div className="w-16 h-16 bg-green-100 rounded-full flex items-center justify-center mx-auto mb-4">
                <CheckCircle className="w-10 h-10 text-green-600" />
              </div>
              <h2 className="text-2xl font-bold text-gray-900 mb-2">Complete!</h2>
              {result && (
                <p className="text-gray-600 mb-2">
                  Found {result.total_transactions} transactions
                </p>
              )}
              <p className="text-sm text-gray-500">Redirecting to results...</p>
            </>
          )}

          {/* Progress Bar */}
          <div className="mt-8">
            <div className="w-full bg-gray-200 rounded-full h-3 mb-2">
              <div
                className="bg-blue-600 h-3 rounded-full transition-all duration-300"
                style={{ width: `${progress}%` }}
              ></div>
            </div>
            <p className="text-sm text-gray-600">{progress}%</p>
          </div>

          {/* Loading Spinner */}
          {status !== 'complete' && (
            <div className="mt-6">
              <Loader2 className="w-8 h-8 text-blue-600 animate-spin mx-auto" />
            </div>
          )}
        </div>
      </div>
    </div>
  );
}

export default ProcessingPage;

