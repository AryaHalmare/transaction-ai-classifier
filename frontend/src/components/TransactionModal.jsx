import { useState } from 'react';
import { X, RefreshCw, Loader2 } from 'lucide-react';

function TransactionModal({ transaction, onClose, onRepredict, onUpdate }) {
  const [editedText, setEditedText] = useState(transaction.transaction);
  const [isRepredicting, setIsRepredicting] = useState(false);
  const [newPrediction, setNewPrediction] = useState(null);

  const handleRepredict = async () => {
    setIsRepredicting(true);
    try {
      const result = await onRepredict(editedText);
      if (result) {
        setNewPrediction(result);
      }
    } catch (error) {
      console.error('Repredict error:', error);
    } finally {
      setIsRepredicting(false);
    }
  };

  const handleSave = () => {
    const updated = {
      ...transaction,
      transaction: editedText,
      predicted_category: newPrediction?.predicted_category || transaction.predicted_category,
      confidence: newPrediction?.confidence || transaction.confidence,
    };
    onUpdate(updated);
  };

  return (
    <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50 p-4">
      <div className="bg-white rounded-2xl shadow-2xl max-w-2xl w-full max-h-[90vh] overflow-y-auto">
        {/* Header */}
        <div className="flex items-center justify-between p-6 border-b">
          <h2 className="text-2xl font-bold text-gray-900">Transaction Details</h2>
          <button
            onClick={onClose}
            className="text-gray-400 hover:text-gray-600 transition-colors"
          >
            <X className="w-6 h-6" />
          </button>
        </div>

        {/* Content */}
        <div className="p-6 space-y-6">
          {/* Original Transaction */}
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Transaction Text
            </label>
            <textarea
              value={editedText}
              onChange={(e) => setEditedText(e.target.value)}
              className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
              rows="3"
            />
          </div>

          {/* Current Prediction */}
          <div className="bg-gray-50 rounded-lg p-4">
            <h3 className="text-sm font-medium text-gray-700 mb-3">Current Prediction</h3>
            <div className="flex items-center justify-between">
              <div>
                <span className="px-3 py-1 inline-flex text-sm font-semibold rounded-full bg-blue-100 text-blue-800">
                  {transaction.predicted_category}
                </span>
              </div>
              <div className="text-sm text-gray-600">
                Confidence: {(transaction.confidence * 100).toFixed(1)}%
              </div>
            </div>
          </div>

          {/* Repredict Button */}
          <div className="flex items-center gap-4">
            <button
              onClick={handleRepredict}
              disabled={isRepredicting || editedText.trim() === ''}
              className="flex items-center gap-2 px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 disabled:bg-gray-300 disabled:cursor-not-allowed transition-colors"
            >
              {isRepredicting ? (
                <>
                  <Loader2 className="w-5 h-5 animate-spin" />
                  <span>Repredicting...</span>
                </>
              ) : (
                <>
                  <RefreshCw className="w-5 h-5" />
                  <span>Re-run Prediction</span>
                </>
              )}
            </button>
            {editedText !== transaction.transaction && (
              <span className="text-sm text-gray-500">
                Text has been modified
              </span>
            )}
          </div>

          {/* New Prediction Result */}
          {newPrediction && (
            <div className="bg-green-50 border border-green-200 rounded-lg p-4">
              <h3 className="text-sm font-medium text-green-800 mb-3">New Prediction</h3>
              <div className="flex items-center justify-between">
                <div>
                  <span className="px-3 py-1 inline-flex text-sm font-semibold rounded-full bg-green-100 text-green-800">
                    {newPrediction.predicted_category}
                  </span>
                </div>
                <div className="text-sm text-green-700">
                  Confidence: {(newPrediction.confidence * 100).toFixed(1)}%
                </div>
              </div>
            </div>
          )}

          {/* Action Buttons */}
          <div className="flex gap-3 pt-4 border-t">
            <button
              onClick={handleSave}
              className="flex-1 px-4 py-3 bg-blue-600 text-white rounded-lg font-semibold hover:bg-blue-700 transition-colors"
            >
              Save Changes
            </button>
            <button
              onClick={onClose}
              className="flex-1 px-4 py-3 bg-gray-200 text-gray-800 rounded-lg font-semibold hover:bg-gray-300 transition-colors"
            >
              Cancel
            </button>
          </div>
        </div>
      </div>
    </div>
  );
}

export default TransactionModal;

