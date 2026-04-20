import React from 'react';
import { PredictionResponse } from '../types';
import { CheckCircle, AlertTriangle, Info, Heart, Activity } from 'lucide-react';

interface ResultsDisplayProps {
  result: PredictionResponse | null;
  loading: boolean;
}

const ResultsDisplay: React.FC<ResultsDisplayProps> = ({ result, loading }) => {
  if (loading) {
    return (
      <div className="max-w-2xl mx-auto bg-white rounded-2xl shadow-xl p-8 text-center">
        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600 mx-auto mb-4"></div>
        <h3 className="text-xl font-semibold text-gray-900 mb-2">Analyzing Your Data</h3>
        <p className="text-gray-600">Our AI model is processing your health parameters...</p>
      </div>
    );
  }

  if (!result) {
    return null;
  }

  const getRiskIcon = () => {
    if (result.prediction === 1) {
      return <AlertTriangle className="w-8 h-8 text-red-600" />;
    }
    return <CheckCircle className="w-8 h-8 text-green-600" />;
  };

  const getRiskColor = () => {
    if (result.prediction === 1) {
      return 'bg-red-50 border-red-200 text-red-800';
    }
    return 'bg-green-50 border-green-200 text-green-800';
  };

  const getProbabilityColor = (probability: number) => {
    if (probability >= 0.8) return 'text-red-600';
    if (probability >= 0.6) return 'text-orange-600';
    if (probability >= 0.4) return 'text-yellow-600';
    return 'text-green-600';
  };

  return (
    <div className="max-w-2xl mx-auto bg-white rounded-2xl shadow-xl p-8">
      <div className="text-center mb-8">
        <div className={`inline-flex items-center justify-center w-16 h-16 rounded-full mb-4 ${getRiskColor()}`}>
          {getRiskIcon()}
        </div>
        <h2 className="text-3xl font-bold text-gray-900 mb-2">
          {result.prediction === 1 ? 'Diabetes Risk Detected' : 'Low Diabetes Risk'}
        </h2>
        <div className={`inline-flex items-center px-4 py-2 rounded-full text-sm font-medium ${getRiskColor()}`}>
          <Heart className="w-4 h-4 mr-2" />
          {result.risk_level}
        </div>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mb-8">
        <div className="text-center p-6 bg-gray-50 rounded-lg">
          <div className="text-3xl font-bold text-gray-900 mb-2">
            {(result.probability * 100).toFixed(1)}%
          </div>
          <div className="text-sm text-gray-600">Probability</div>
        </div>
        
        <div className="text-center p-6 bg-gray-50 rounded-lg">
          <div className={`text-2xl font-bold mb-2 ${getProbabilityColor(result.probability)}`}>
            {result.confidence}
          </div>
          <div className="text-sm text-gray-600">Confidence</div>
        </div>
        
        <div className="text-center p-6 bg-gray-50 rounded-lg">
          <div className={`text-2xl font-bold mb-2 ${result.prediction === 1 ? 'text-red-600' : 'text-green-600'}`}>
            {result.prediction === 1 ? 'Positive' : 'Negative'}
          </div>
          <div className="text-sm text-gray-600">Prediction</div>
        </div>
      </div>

      <div className="mb-8">
        <h3 className="text-lg font-semibold text-gray-900 mb-4 flex items-center">
          <Activity className="w-5 h-5 mr-2" />
          Health Recommendations
        </h3>
        <div className="space-y-3">
          {result.recommendations.map((recommendation, index) => (
            <div key={index} className="flex items-start p-4 bg-blue-50 rounded-lg">
              <Info className="w-5 h-5 text-blue-600 mt-0.5 mr-3 flex-shrink-0" />
              <p className="text-sm text-blue-800">{recommendation}</p>
            </div>
          ))}
        </div>
      </div>

      <div className="p-4 bg-yellow-50 rounded-lg border border-yellow-200">
        <div className="flex items-start">
          <AlertTriangle className="w-5 h-5 text-yellow-600 mt-0.5 mr-2 flex-shrink-0" />
          <div className="text-sm text-yellow-800">
            <p className="font-medium mb-1">Important Medical Notice</p>
            <p>This prediction is for informational purposes only and should not replace professional medical advice. Please consult with healthcare providers for proper diagnosis and treatment.</p>
          </div>
        </div>
      </div>
    </div>
  );
};

export default ResultsDisplay;
