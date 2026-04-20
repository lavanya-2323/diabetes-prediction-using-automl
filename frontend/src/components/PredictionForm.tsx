import React, { useState } from 'react';
import { PatientData, PredictionResponse, FormErrors } from '../types';
import { Activity, Heart, AlertTriangle, CheckCircle } from 'lucide-react';

interface PredictionFormProps {
  onPrediction: (data: PredictionResponse) => void;
  loading: boolean;
}

const PredictionForm: React.FC<PredictionFormProps> = ({ onPrediction, loading }) => {
  const [formData, setFormData] = useState<PatientData>({
    glucose: 0,
    bmi: 0,
    age: 0,
    blood_pressure: undefined,
    insulin: undefined,
    skin_thickness: undefined,
    pregnancies: undefined,
  });

  const [errors, setErrors] = useState<FormErrors>({});

  const validateForm = (): boolean => {
    const newErrors: FormErrors = {};

    if (formData.glucose <= 0 || formData.glucose > 400) {
      newErrors.glucose = formData.glucose <= 0 ? 'Glucose must be greater than 0' : 'Glucose must be less than 400 mg/dL';
    }

    if (formData.bmi <= 10 || formData.bmi > 60) {
      newErrors.bmi = formData.bmi <= 10 ? 'BMI must be greater than 10' : 'BMI must be less than 60';
    }

    if (formData.age <= 0 || formData.age > 120) {
      newErrors.age = formData.age <= 0 ? 'Age must be greater than 0' : 'Age must be less than 120';
    }

    if (formData.blood_pressure !== undefined && (formData.blood_pressure <= 30 || formData.blood_pressure > 250)) {
      newErrors.blood_pressure = 'Blood pressure must be between 30 and 250 mmHg';
    }

    setErrors(newErrors);
    return Object.keys(newErrors).length === 0;
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    
    if (!validateForm()) return;

    try {
      const response = await fetch('http://localhost:8000/predict', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(formData),
      });

      if (!response.ok) {
        throw new Error('Prediction failed');
      }

      const result: PredictionResponse = await response.json();
      onPrediction(result);
    } catch (error) {
      console.error('Error making prediction:', error);
      alert('Failed to make prediction. Please try again.');
    }
  };

  const handleInputChange = (field: keyof PatientData, value: string | number) => {
    setFormData(prev => ({
      ...prev,
      [field]: field === 'age' || field === 'pregnancies' ? parseInt(value as string) || 0 : parseFloat(value as string) || 0,
    }));
    
    // Clear error for this field if it exists in FormErrors
    if (field in ['glucose', 'bmi', 'age', 'blood_pressure'] && errors[field as keyof FormErrors]) {
      setErrors(prev => ({ ...prev, [field]: undefined }));
    }
  };

  const getRiskColor = (level: string) => {
    switch (level.toLowerCase()) {
      case 'high risk': return 'text-red-600 bg-red-50';
      case 'moderate risk': return 'text-orange-600 bg-orange-50';
      case 'low risk': return 'text-yellow-600 bg-yellow-50';
      default: return 'text-green-600 bg-green-50';
    }
  };

  return (
    <div className="max-w-2xl mx-auto bg-white rounded-2xl shadow-xl p-8">
      <div className="text-center mb-8">
        <div className="inline-flex items-center justify-center w-16 h-16 bg-blue-100 rounded-full mb-4">
          <Heart className="w-8 h-8 text-blue-600" />
        </div>
        <h2 className="text-3xl font-bold text-gray-900 mb-2">Diabetes Risk Assessment</h2>
        <p className="text-gray-600">Enter your health parameters to get an AI-powered diabetes prediction</p>
      </div>

      <form onSubmit={handleSubmit} className="space-y-6">
        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          {/* Required Fields */}
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              <Activity className="inline w-4 h-4 mr-1" />
              Glucose Level (mg/dL) *
            </label>
            <input
              type="number"
              step="0.1"
              value={formData.glucose || ''}
              onChange={(e) => handleInputChange('glucose', e.target.value)}
              className={`w-full px-4 py-3 border rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent transition-all duration-200 ${
                errors.glucose ? 'border-red-500' : 'border-gray-300'
              }`}
              placeholder="e.g., 120"
              required
            />
            {errors.glucose && (
              <p className="mt-1 text-sm text-red-600">{errors.glucose}</p>
            )}
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              BMI (Body Mass Index) *
            </label>
            <input
              type="number"
              step="0.1"
              value={formData.bmi || ''}
              onChange={(e) => handleInputChange('bmi', e.target.value)}
              className={`w-full px-4 py-3 border rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent transition-all duration-200 ${
                errors.bmi ? 'border-red-500' : 'border-gray-300'
              }`}
              placeholder="e.g., 25.5"
              required
            />
            {errors.bmi && (
              <p className="mt-1 text-sm text-red-600">{errors.bmi}</p>
            )}
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Age (years) *
            </label>
            <input
              type="number"
              value={formData.age || ''}
              onChange={(e) => handleInputChange('age', e.target.value)}
              className={`w-full px-4 py-3 border rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent transition-all duration-200 ${
                errors.age ? 'border-red-500' : 'border-gray-300'
              }`}
              placeholder="e.g., 45"
              required
            />
            {errors.age && (
              <p className="mt-1 text-sm text-red-600">{errors.age}</p>
            )}
          </div>

          {/* Optional Fields */}
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Blood Pressure (mmHg)
            </label>
            <input
              type="number"
              step="0.1"
              value={formData.blood_pressure || ''}
              onChange={(e) => handleInputChange('blood_pressure', e.target.value)}
              className={`w-full px-4 py-3 border rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent transition-all duration-200 ${
                errors.blood_pressure ? 'border-red-500' : 'border-gray-300'
              }`}
              placeholder="e.g., 120"
            />
            {errors.blood_pressure && (
              <p className="mt-1 text-sm text-red-600">{errors.blood_pressure}</p>
            )}
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Insulin Level (μU/mL)
            </label>
            <input
              type="number"
              step="0.1"
              value={formData.insulin || ''}
              onChange={(e) => handleInputChange('insulin', e.target.value)}
              className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent transition-all duration-200"
              placeholder="e.g., 15"
            />
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Skin Thickness (mm)
            </label>
            <input
              type="number"
              step="0.1"
              value={formData.skin_thickness || ''}
              onChange={(e) => handleInputChange('skin_thickness', e.target.value)}
              className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent transition-all duration-200"
              placeholder="e.g., 20"
            />
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Number of Pregnancies
            </label>
            <input
              type="number"
              value={formData.pregnancies || ''}
              onChange={(e) => handleInputChange('pregnancies', e.target.value)}
              className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent transition-all duration-200"
              placeholder="e.g., 2"
              min="0"
              max="20"
            />
          </div>
        </div>

        <div className="flex justify-center pt-6">
          <button
            type="submit"
            disabled={loading}
            className="bg-blue-600 hover:bg-blue-700 disabled:bg-blue-400 text-white font-medium py-3 px-8 rounded-lg transition-all duration-200 transform hover:scale-105 focus:outline-none focus:ring-2 focus:ring-blue-500 focus:ring-offset-2 disabled:transform-none"
          >
            {loading ? (
              <div className="flex items-center">
                <div className="animate-spin rounded-full h-5 w-5 border-b-2 border-white mr-2"></div>
                Analyzing...
              </div>
            ) : (
              <div className="flex items-center">
                <Activity className="w-5 h-5 mr-2" />
                Get Prediction
              </div>
            )}
          </button>
        </div>
      </form>

      <div className="mt-8 p-4 bg-blue-50 rounded-lg">
        <div className="flex items-start">
          <AlertTriangle className="w-5 h-5 text-blue-600 mt-0.5 mr-2 flex-shrink-0" />
          <div className="text-sm text-blue-800">
            <p className="font-medium mb-1">Medical Disclaimer</p>
            <p>This tool is for informational purposes only and should not replace professional medical advice. Always consult with healthcare providers for medical decisions.</p>
          </div>
        </div>
      </div>
    </div>
  );
};

export default PredictionForm;
