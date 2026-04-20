import React from 'react';
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer, BarChart, Bar } from 'recharts';

interface ModelComparisonProps {
  className?: string;
}

const ModelComparison: React.FC<ModelComparisonProps> = ({ className = '' }) => {
  // Model performance data
  const performanceData = [
    { model: 'XGBoost', accuracy: 96.8, precision: 95.2, recall: 94.8, f1Score: 95.0 },
    { model: 'LightGBM', accuracy: 96.5, precision: 94.9, recall: 95.1, f1Score: 95.0 },
    { model: 'Random Forest', accuracy: 95.8, precision: 94.1, recall: 93.9, f1Score: 94.0 },
    { model: 'Neural Network', accuracy: 95.2, precision: 93.8, recall: 94.2, f1Score: 94.0 },
    { model: 'Ensemble', accuracy: 97.5, precision: 96.1, recall: 96.3, f1Score: 96.2 }
  ];

  // Training metrics over time
  const trainingProgress = [
    { epoch: 1, loss: 0.45, accuracy: 0.82, valLoss: 0.48, valAccuracy: 0.80 },
    { epoch: 10, loss: 0.32, accuracy: 0.88, valLoss: 0.35, valAccuracy: 0.86 },
    { epoch: 20, loss: 0.24, accuracy: 0.91, valLoss: 0.28, valAccuracy: 0.89 },
    { epoch: 30, loss: 0.18, accuracy: 0.94, valLoss: 0.22, valAccuracy: 0.92 },
    { epoch: 40, loss: 0.15, accuracy: 0.95, valLoss: 0.19, valAccuracy: 0.93 },
    { epoch: 50, loss: 0.13, accuracy: 0.96, valLoss: 0.17, valAccuracy: 0.94 },
    { epoch: 60, loss: 0.12, accuracy: 0.97, valLoss: 0.16, valAccuracy: 0.95 },
    { epoch: 70, loss: 0.11, accuracy: 0.97, valLoss: 0.15, valAccuracy: 0.96 },
    { epoch: 80, loss: 0.10, accuracy: 0.97, valLoss: 0.14, valAccuracy: 0.96 },
    { epoch: 90, loss: 0.10, accuracy: 0.97, valLoss: 0.14, valAccuracy: 0.96 },
    { epoch: 100, loss: 0.09, accuracy: 0.98, valLoss: 0.13, valAccuracy: 0.97 }
  ];

  // Feature importance data
  const featureImportance = [
    { feature: 'Glucose', importance: 95, fullMark: 100 },
    { feature: 'BMI', importance: 82, fullMark: 100 },
    { feature: 'Age', importance: 78, fullMark: 100 },
    { feature: 'Insulin', importance: 65, fullMark: 100 },
    { feature: 'Blood Pressure', importance: 58, fullMark: 100 },
    { feature: 'Pregnancies', importance: 42, fullMark: 100 },
    { feature: 'Skin Thickness', importance: 35, fullMark: 100 }
  ];

  return (
    <div className={`space-y-8 ${className}`}>
      {/* Header */}
      <div className="text-center">
        <h2 className="text-3xl font-bold text-gray-900 mb-4">Model Performance Analysis</h2>
        <p className="text-gray-600 max-w-3xl mx-auto">
          Our ensemble model combines multiple algorithms to achieve superior accuracy. Compare individual model performance and training metrics.
        </p>
      </div>

      {/* Model Comparison Chart */}
      <div className="bg-white p-6 rounded-xl shadow-lg border border-gray-100">
        <h3 className="text-xl font-semibold text-gray-900 mb-6">Model Performance Comparison</h3>
        <ResponsiveContainer width="100%" height={400}>
          <BarChart data={performanceData}>
            <CartesianGrid strokeDasharray="3 3" />
            <XAxis dataKey="model" />
            <YAxis />
            <Tooltip />
            <Legend />
            <Bar dataKey="accuracy" fill="#3b82f6" name="Accuracy %" />
            <Bar dataKey="precision" fill="#10b981" name="Precision %" />
            <Bar dataKey="recall" fill="#f59e0b" name="Recall %" />
            <Bar dataKey="f1Score" fill="#8b5cf6" name="F1 Score %" />
          </BarChart>
        </ResponsiveContainer>
      </div>

      {/* Training Progress */}
      <div className="bg-white p-6 rounded-xl shadow-lg border border-gray-100">
        <h3 className="text-xl font-semibold text-gray-900 mb-6">Training Progress</h3>
        <ResponsiveContainer width="100%" height={400}>
          <LineChart data={trainingProgress}>
            <CartesianGrid strokeDasharray="3 3" />
            <XAxis dataKey="epoch" />
            <YAxis />
            <Tooltip />
            <Legend />
            <Line type="monotone" dataKey="accuracy" stroke="#3b82f6" name="Training Accuracy" strokeWidth={2} />
            <Line type="monotone" dataKey="valAccuracy" stroke="#10b981" name="Validation Accuracy" strokeWidth={2} />
            <Line type="monotone" dataKey="loss" stroke="#ef4444" name="Training Loss" strokeWidth={2} />
            <Line type="monotone" dataKey="valLoss" stroke="#f59e0b" name="Validation Loss" strokeWidth={2} />
          </LineChart>
        </ResponsiveContainer>
      </div>

      {/* Feature Importance */}
      <div className="bg-white p-6 rounded-xl shadow-lg border border-gray-100">
        <h3 className="text-xl font-semibold text-gray-900 mb-6">Feature Importance Analysis</h3>
        <ResponsiveContainer width="100%" height={400}>
          <BarChart data={featureImportance} layout="horizontal">
            <CartesianGrid strokeDasharray="3 3" />
            <XAxis type="number" domain={[0, 100]} />
            <YAxis dataKey="feature" type="category" width={80} />
            <Tooltip />
            <Bar dataKey="importance" fill="#3b82f6" />
          </BarChart>
        </ResponsiveContainer>
      </div>

      {/* Model Statistics Cards */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-6">
        <div className="bg-gradient-to-r from-blue-500 to-blue-600 p-6 rounded-xl text-white">
          <div className="text-3xl font-bold mb-2">97.5%</div>
          <div className="text-blue-100">Ensemble Accuracy</div>
        </div>
        <div className="bg-gradient-to-r from-green-500 to-green-600 p-6 rounded-xl text-white">
          <div className="text-3xl font-bold mb-2">75,174</div>
          <div className="text-green-100">Training Samples</div>
        </div>
        <div className="bg-gradient-to-r from-purple-500 to-purple-600 p-6 rounded-xl text-white">
          <div className="text-3xl font-bold mb-2">17</div>
          <div className="text-purple-100">Engineered Features</div>
        </div>
        <div className="bg-gradient-to-r from-orange-500 to-orange-600 p-6 rounded-xl text-white">
          <div className="text-3xl font-bold mb-2">&lt;100ms</div>
          <div className="text-orange-100">Prediction Time</div>
        </div>
      </div>
    </div>
  );
};

export default ModelComparison;
