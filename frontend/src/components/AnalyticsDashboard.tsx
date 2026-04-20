import React, { useState } from 'react';
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer, AreaChart, Area, ScatterChart, Scatter, PieChart, Pie, Cell, BarChart, Bar, Treemap } from 'recharts';
import { Brain, Target, Zap, Shield, TrendingUp, Users } from 'lucide-react';

interface AnalyticsDashboardProps {
  className?: string;
}

const AnalyticsDashboard: React.FC<AnalyticsDashboardProps> = ({ className = '' }) => {
  const [selectedMetric, setSelectedMetric] = useState('accuracy');

  // Model performance metrics
  const modelMetrics = {
    accuracy: [
      { model: 'XGBoost', value: 96.8, benchmark: 95.2 },
      { model: 'LightGBM', value: 96.5, benchmark: 94.8 },
      { model: 'Random Forest', value: 95.8, benchmark: 93.9 },
      { model: 'Neural Network', value: 95.2, benchmark: 94.2 },
      { model: 'Ensemble', value: 97.5, benchmark: 96.1 }
    ],
    precision: [
      { model: 'XGBoost', value: 95.2, benchmark: 93.8 },
      { model: 'LightGBM', value: 94.9, benchmark: 93.5 },
      { model: 'Random Forest', value: 94.1, benchmark: 92.4 },
      { model: 'Neural Network', value: 93.8, benchmark: 92.8 },
      { model: 'Ensemble', value: 96.1, benchmark: 94.7 }
    ],
    recall: [
      { model: 'XGBoost', value: 94.8, benchmark: 93.2 },
      { model: 'LightGBM', value: 95.1, benchmark: 93.8 },
      { model: 'Random Forest', value: 93.9, benchmark: 92.1 },
      { model: 'Neural Network', value: 94.2, benchmark: 92.9 },
      { model: 'Ensemble', value: 96.3, benchmark: 94.8 }
    ],
    f1Score: [
      { model: 'XGBoost', value: 95.0, benchmark: 93.5 },
      { model: 'LightGBM', value: 95.0, benchmark: 93.6 },
      { model: 'Random Forest', value: 94.0, benchmark: 92.2 },
      { model: 'Neural Network', value: 94.0, benchmark: 92.8 },
      { model: 'Ensemble', value: 96.2, benchmark: 94.7 }
    ]
  };

  // Feature importance data
  const featureImportanceData = [
    { feature: 'Glucose', importance: 95, a: 95, fullMark: 100 },
    { feature: 'BMI', importance: 82, a: 82, fullMark: 100 },
    { feature: 'Age', importance: 78, a: 78, fullMark: 100 },
    { feature: 'Insulin', importance: 65, a: 65, fullMark: 100 },
    { feature: 'Blood Pressure', importance: 58, a: 58, fullMark: 100 },
    { feature: 'Pregnancies', importance: 42, a: 42, fullMark: 100 },
    { feature: 'Skin Thickness', importance: 35, a: 35, fullMark: 100 }
  ];

  // Prediction distribution
  const predictionDistribution = [
    { name: 'True Negative', value: 64234, color: '#10b981' },
    { name: 'True Positive', value: 7856, color: '#3b82f6' },
    { name: 'False Negative', value: 356, color: '#ef4444' },
    { name: 'False Positive', value: 2728, color: '#f59e0b' }
  ];

  // Risk score distribution
  const riskDistribution = [
    { range: '0-0.2', count: 28456, percentage: 37.9 },
    { range: '0.2-0.4', count: 22123, percentage: 29.4 },
    { range: '0.4-0.6', count: 15234, percentage: 20.3 },
    { range: '0.6-0.8', count: 7345, percentage: 9.8 },
    { range: '0.8-1.0', count: 2016, percentage: 2.6 }
  ];

  // Performance over time
  const performanceOverTime = [
    { month: 'Jan', ensemble: 96.2, bestSingle: 95.8, improvement: 0.4 },
    { month: 'Feb', ensemble: 96.5, bestSingle: 96.0, improvement: 0.5 },
    { month: 'Mar', ensemble: 96.8, bestSingle: 96.2, improvement: 0.6 },
    { month: 'Apr', ensemble: 97.0, bestSingle: 96.4, improvement: 0.6 },
    { month: 'May', ensemble: 97.2, bestSingle: 96.6, improvement: 0.6 },
    { month: 'Jun', ensemble: 97.5, bestSingle: 96.8, improvement: 0.7 }
  ];

  // Model contribution treemap
  const modelContribution = [
    { name: 'XGBoost', size: 30, color: '#3b82f6' },
    { name: 'LightGBM', size: 25, color: '#10b981' },
    { name: 'Random Forest', size: 20, color: '#f59e0b' },
    { name: 'Neural Network', size: 15, color: '#8b5cf6' },
    { name: 'Meta-Learner', size: 10, color: '#ef4444' }
  ];

  const metrics = [
    { id: 'accuracy', label: 'Accuracy', icon: <Target className="w-5 h-5" /> },
    { id: 'precision', label: 'Precision', icon: <Brain className="w-5 h-5" /> },
    { id: 'recall', label: 'Recall', icon: <Shield className="w-5 h-5" /> },
    { id: 'f1Score', label: 'F1 Score', icon: <Zap className="w-5 h-5" /> }
  ];

  return (
    <div className={`space-y-8 ${className}`}>
      {/* Header */}
      <div className="text-center">
        <h2 className="text-3xl font-bold text-gray-900 mb-4">Analytics Dashboard</h2>
        <p className="text-gray-600 max-w-3xl mx-auto">
          Comprehensive analysis of model performance, feature importance, and prediction patterns
        </p>
      </div>

      {/* Metric Selector */}
      <div className="flex justify-center">
        <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-1 inline-flex">
          {metrics.map((metric) => (
            <button
              key={metric.id}
              onClick={() => setSelectedMetric(metric.id)}
              className={`px-4 py-2 rounded-md text-sm font-medium transition-colors flex items-center space-x-2 ${
                selectedMetric === metric.id
                  ? 'bg-blue-500 text-white'
                  : 'text-gray-600 hover:text-gray-900'
              }`}
            >
              {metric.icon}
              <span>{metric.label}</span>
            </button>
          ))}
        </div>
      </div>

      {/* Main Analytics Grid */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
        {/* Model Performance Comparison */}
        <div className="bg-white p-6 rounded-xl shadow-lg border border-gray-100">
          <h3 className="text-xl font-semibold text-gray-900 mb-6">Model Performance Comparison</h3>
          <ResponsiveContainer width="100%" height={300}>
            <BarChart data={modelMetrics[selectedMetric as keyof typeof modelMetrics]}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis dataKey="model" />
              <YAxis />
              <Tooltip />
              <Legend />
              <Bar dataKey="value" fill="#3b82f6" name="Our Model" />
              <Bar dataKey="benchmark" fill="#94a3b8" name="Benchmark" />
            </BarChart>
          </ResponsiveContainer>
        </div>

        {/* Feature Importance Bar Chart */}
        <div className="bg-white p-6 rounded-xl shadow-lg border border-gray-100">
          <h3 className="text-xl font-semibold text-gray-900 mb-6">Feature Importance Analysis</h3>
          <ResponsiveContainer width="100%" height={300}>
            <BarChart data={featureImportanceData} layout="horizontal">
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis type="number" domain={[0, 100]} />
              <YAxis dataKey="feature" type="category" width={80} />
              <Tooltip />
              <Bar dataKey="importance" fill="#3b82f6" />
            </BarChart>
          </ResponsiveContainer>
        </div>
      </div>

      {/* Prediction Distribution */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
        <div className="bg-white p-6 rounded-xl shadow-lg border border-gray-100">
          <h3 className="text-xl font-semibold text-gray-900 mb-6">Prediction Distribution</h3>
          <ResponsiveContainer width="100%" height={300}>
            <PieChart>
              <Pie
                data={predictionDistribution}
                cx="50%"
                cy="50%"
                labelLine={false}
                label={({ name, percent }) => `${name}: ${percent ? (percent * 100).toFixed(1) : 0}%`}
                outerRadius={80}
                fill="#8884d8"
                dataKey="value"
              >
                {predictionDistribution.map((entry, index) => (
                  <Cell key={`cell-${index}`} fill={entry.color} />
                ))}
              </Pie>
              <Tooltip />
            </PieChart>
          </ResponsiveContainer>
        </div>

        <div className="bg-white p-6 rounded-xl shadow-lg border border-gray-100">
          <h3 className="text-xl font-semibold text-gray-900 mb-6">Risk Score Distribution</h3>
          <ResponsiveContainer width="100%" height={300}>
            <BarChart data={riskDistribution}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis dataKey="range" />
              <YAxis />
              <Tooltip />
              <Bar dataKey="count" fill="#8b5cf6" />
            </BarChart>
          </ResponsiveContainer>
        </div>
      </div>

      {/* Performance Over Time */}
      <div className="bg-white p-6 rounded-xl shadow-lg border border-gray-100">
        <h3 className="text-xl font-semibold text-gray-900 mb-6">Performance Improvement Over Time</h3>
        <ResponsiveContainer width="100%" height={300}>
          <BarChart data={performanceOverTime}>
            <CartesianGrid strokeDasharray="3 3" />
            <XAxis dataKey="month" />
            <YAxis />
            <Tooltip />
            <Legend />
            <Bar dataKey="ensemble" fill="#3b82f6" name="Ensemble Model" />
            <Bar dataKey="bestSingle" fill="#10b981" name="Best Single Model" />
            <Bar dataKey="improvement" fill="#f59e0b" name="Improvement %" />
          </BarChart>
        </ResponsiveContainer>
      </div>

      {/* Model Contribution Treemap */}
      <div className="bg-white p-6 rounded-xl shadow-lg border border-gray-100">
        <h3 className="text-xl font-semibold text-gray-900 mb-6">Ensemble Model Contribution</h3>
        <ResponsiveContainer width="100%" height={300}>
          <Treemap
            data={modelContribution}
            dataKey="size"
            aspectRatio={4 / 3}
            stroke="#fff"
            fill="#8884d8"
          />
        </ResponsiveContainer>
        <div className="mt-4 flex flex-wrap gap-4 justify-center">
          {modelContribution.map((model, index) => (
            <div key={index} className="flex items-center space-x-2">
              <div 
                className="w-4 h-4 rounded" 
                style={{ backgroundColor: model.color }}
              ></div>
              <span className="text-sm text-gray-600">{model.name}: {model.size}%</span>
            </div>
          ))}
        </div>
      </div>

      {/* Key Statistics Cards */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-6">
        <div className="bg-gradient-to-r from-blue-500 to-blue-600 p-6 rounded-xl text-white">
          <div className="flex items-center justify-between mb-2">
            <Target className="w-8 h-8" />
            <span className="text-2xl font-bold">97.5%</span>
          </div>
          <div className="text-blue-100">Overall Accuracy</div>
          <div className="text-xs text-blue-200 mt-1">+2.3% vs benchmark</div>
        </div>

        <div className="bg-gradient-to-r from-green-500 to-green-600 p-6 rounded-xl text-white">
          <div className="flex items-center justify-between mb-2">
            <TrendingUp className="w-8 h-8" />
            <span className="text-2xl font-bold">0.7%</span>
          </div>
          <div className="text-green-100">Monthly Improvement</div>
          <div className="text-xs text-green-200 mt-1">Last 6 months</div>
        </div>

        <div className="bg-gradient-to-r from-purple-500 to-purple-600 p-6 rounded-xl text-white">
          <div className="flex items-center justify-between mb-2">
            <Users className="w-8 h-8" />
            <span className="text-2xl font-bold">75K+</span>
          </div>
          <div className="text-purple-100">Training Samples</div>
          <div className="text-xs text-purple-200 mt-1">Diverse demographics</div>
        </div>

        <div className="bg-gradient-to-r from-orange-500 to-orange-600 p-6 rounded-xl text-white">
          <div className="flex items-center justify-between mb-2">
            <Brain className="w-8 h-8" />
            <span className="text-2xl font-bold">17</span>
          </div>
          <div className="text-orange-100">Features Engineered</div>
          <div className="text-xs text-orange-200 mt-1">Optimal selection</div>
        </div>
      </div>
    </div>
  );
};

export default AnalyticsDashboard;
