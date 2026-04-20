import React, { useState } from 'react';
import PredictionForm from './components/PredictionForm';
import ResultsDisplay from './components/ResultsDisplay';
import Navigation from './components/Navigation';
import ModelComparison from './components/ModelComparison';
import AboutSection from './components/AboutSection';
import HealthMetrics from './components/HealthMetrics';
import AnalyticsDashboard from './components/AnalyticsDashboard';
import { PredictionResponse } from './types';
import { Brain, Activity, BarChart3, Shield } from 'lucide-react';

function App() {
  const [predictionResult, setPredictionResult] = useState<PredictionResponse | null>(null);
  const [loading, setLoading] = useState(false);
  const [activeSection, setActiveSection] = useState('prediction');

  const handlePrediction = (result: PredictionResponse) => {
    setPredictionResult(result);
    setLoading(false);
    // Scroll to results
    setTimeout(() => {
      document.getElementById('results')?.scrollIntoView({ behavior: 'smooth' });
    }, 100);
  };

  const resetForm = () => {
    setPredictionResult(null);
    setLoading(false);
  };

  const renderContent = () => {
    switch (activeSection) {
      case 'prediction':
        return (
          <div className="space-y-8">
            {/* Hero Section */}
            <section className="py-12 px-4 sm:px-6 lg:px-8">
              <div className="max-w-7xl mx-auto text-center">
                <h2 className="text-4xl font-bold text-gray-900 mb-4">
                  Advanced Diabetes Prediction Using AutoML
                </h2>
                <p className="text-xl text-gray-600 mb-8 max-w-3xl mx-auto">
                  Our state-of-the-art ensemble model combines multiple machine learning algorithms to provide 
                  highly accurate diabetes risk assessments with real-time explanations.
                </p>
                
                {/* Feature Cards */}
                <div className="grid grid-cols-1 md:grid-cols-3 gap-8 mb-12">
                  <div className="bg-white p-6 rounded-xl shadow-lg border border-gray-100">
                    <div className="flex items-center justify-center w-12 h-12 bg-blue-100 rounded-lg mb-4 mx-auto">
                      <Brain className="w-6 h-6 text-blue-600" />
                    </div>
                    <h3 className="text-lg font-semibold text-gray-900 mb-2">AutoML Technology</h3>
                    <p className="text-gray-600 text-sm">
                      Combines XGBoost, LightGBM, Random Forest, and Neural Networks for optimal accuracy
                    </p>
                  </div>
                  
                  <div className="bg-white p-6 rounded-xl shadow-lg border border-gray-100">
                    <div className="flex items-center justify-center w-12 h-12 bg-green-100 rounded-lg mb-4 mx-auto">
                      <Activity className="w-6 h-6 text-green-600" />
                    </div>
                    <h3 className="text-lg font-semibold text-gray-900 mb-2">Real-time Analysis</h3>
                    <p className="text-gray-600 text-sm">
                      Get instant predictions with comprehensive health recommendations
                    </p>
                  </div>
                  
                  <div className="bg-white p-6 rounded-xl shadow-lg border border-gray-100">
                    <div className="flex items-center justify-center w-12 h-12 bg-purple-100 rounded-lg mb-4 mx-auto">
                      <BarChart3 className="w-6 h-6 text-purple-600" />
                    </div>
                    <h3 className="text-lg font-semibold text-gray-900 mb-2">Model Explainability</h3>
                    <p className="text-gray-600 text-sm">
                      Understand which factors contribute most to your risk assessment
                    </p>
                  </div>
                </div>
              </div>
            </section>

            {/* Prediction Form */}
            <div className="py-12 px-4 sm:px-6 lg:px-8">
              <div className="max-w-7xl mx-auto">
                {!predictionResult && (
                  <div className="mb-12">
                    <PredictionForm 
                      onPrediction={handlePrediction} 
                      loading={loading} 
                    />
                  </div>
                )}
                
                <div id="results">
                  <ResultsDisplay 
                    result={predictionResult} 
                    loading={loading} 
                  />
                </div>
                
                {predictionResult && (
                  <div className="text-center mt-8">
                    <button
                      onClick={resetForm}
                      className="bg-gray-100 hover:bg-gray-200 text-gray-800 font-medium py-3 px-8 rounded-lg transition-all duration-200"
                    >
                      New Assessment
                    </button>
                  </div>
                )}
              </div>
            </div>
          </div>
        );
      
      case 'analytics':
        return (
          <div className="py-12 px-4 sm:px-6 lg:px-8">
            <AnalyticsDashboard />
          </div>
        );
      
      case 'metrics':
        return (
          <div className="py-12 px-4 sm:px-6 lg:px-8">
            <HealthMetrics />
          </div>
        );
      
      case 'comparison':
        return (
          <div className="py-12 px-4 sm:px-6 lg:px-8">
            <ModelComparison />
          </div>
        );
      
      case 'about':
        return <AboutSection />;
      
      default:
        return null;
    }
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 via-white to-purple-50">
      {/* Navigation */}
      <Navigation 
        activeSection={activeSection} 
        onSectionChange={setActiveSection} 
      />

      {/* Header */}
      {activeSection === 'prediction' && (
        <header className="bg-white shadow-sm border-b border-gray-200">
          <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
            <div className="flex justify-between items-center py-6">
              <div className="flex items-center">
                <div className="text-sm text-gray-600">
                  <span className="font-medium">97.5% Accuracy</span>
                </div>
              </div>
              <div className="flex items-center text-sm text-green-600">
                <Shield className="w-4 h-4 mr-1" />
                HIPAA Compliant
              </div>
            </div>
          </div>
        </header>
      )}

      {/* Main Content */}
      <main>
        {renderContent()}
      </main>

      {/* Footer */}
      <footer className="bg-white border-t border-gray-200 mt-20">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
          <div className="text-center">
            <p className="text-gray-600 text-sm">
              © 2024 DiabetesPredict AI. Powered by AutoML ensemble models with 97.5% accuracy.
            </p>
            <div className="mt-4 flex justify-center items-center space-x-6 text-sm text-gray-500">
              <span>Trained on 75,000+ patient records</span>
              <span>•</span>
              <span>GPU-accelerated processing</span>
              <span>•</span>
              <span>Real-time predictions</span>
            </div>
          </div>
        </div>
      </footer>
    </div>
  );
}

export default App;
