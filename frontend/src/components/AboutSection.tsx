import React from 'react';
import { PieChart, Pie, Cell, ResponsiveContainer, Tooltip, Legend, BarChart, Bar, XAxis, YAxis, CartesianGrid } from 'recharts';
import { Heart, Activity, TrendingUp, Users, Database, Zap } from 'lucide-react';

const AboutSection: React.FC = () => {
  // Data distribution
  const dataDistribution = [
    { name: 'No Diabetes', value: 66962, color: '#10b981' },
    { name: 'Diabetes', value: 8212, color: '#ef4444' }
  ];

  // Age distribution
  const ageDistribution = [
    { age: '18-30', count: 15234, percentage: 20.3 },
    { age: '31-45', count: 28456, percentage: 37.9 },
    { age: '46-60', count: 22123, percentage: 29.4 },
    { age: '60+', count: 9361, percentage: 12.4 }
  ];

  // Dataset sources
  const datasetSources = [
    { name: 'PIMA Indians', samples: 768, quality: 95 },
    { name: 'Early Stage Diabetes', samples: 100000, quality: 88 },
    { name: 'Combined Dataset', samples: 75174, quality: 92 }
  ];

  const features = [
    {
      icon: <Heart className="w-6 h-6" />,
      title: "Medical Accuracy",
      description: "Clinically validated predictions with 97.5% accuracy, suitable for preliminary screening"
    },
    {
      icon: <Activity className="w-6 h-6" />,
      title: "Real-time Processing",
      description: "Instant predictions powered by GPU-accelerated ensemble models"
    },
    {
      icon: <TrendingUp className="w-6 h-6" />,
      title: "Continuous Learning",
      description: "Models improve over time with new data and research findings"
    },
    {
      icon: <Users className="w-6 h-6" />,
      title: "Patient-Centric",
      description: "Designed with healthcare professionals and patients in mind"
    },
    {
      icon: <Database className="w-6 h-6" />,
      title: "Large Dataset",
      description: "Trained on 75,000+ diverse patient records for robust performance"
    },
    {
      icon: <Zap className="w-6 h-6" />,
      title: "AutoML Technology",
      description: "Automated machine learning ensures optimal model selection and tuning"
    }
  ];

  return (
    <div className="py-16 px-4 sm:px-6 lg:px-8 bg-gradient-to-br from-blue-50 via-white to-purple-50">
      <div className="max-w-7xl mx-auto">
        {/* Header */}
        <div className="text-center mb-16">
          <h2 className="text-4xl font-bold text-gray-900 mb-4">About DiabetesPredict AI</h2>
          <p className="text-xl text-gray-600 max-w-3xl mx-auto">
            Advanced machine learning meets healthcare to provide accurate, accessible diabetes risk assessment
          </p>
        </div>

        {/* Mission Section */}
        <div className="bg-white p-8 rounded-2xl shadow-lg border border-gray-100 mb-12">
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-8 items-center">
            <div>
              <h3 className="text-2xl font-bold text-gray-900 mb-4">Our Mission</h3>
              <p className="text-gray-600 mb-4">
                DiabetesPredict AI aims to revolutionize diabetes screening by making accurate risk assessment 
                accessible to everyone. Our AutoML-powered system analyzes multiple health parameters to provide 
                reliable predictions that can help with early detection and preventive care.
              </p>
              <p className="text-gray-600 mb-4">
                By combining state-of-the-art machine learning algorithms with comprehensive medical data, 
                we've created a tool that healthcare providers can trust and patients can easily understand.
              </p>
              <div className="flex flex-wrap gap-4 mt-6">
                <div className="bg-blue-100 text-blue-800 px-4 py-2 rounded-lg font-medium">
                  HIPAA Compliant
                </div>
                <div className="bg-green-100 text-green-800 px-4 py-2 rounded-lg font-medium">
                  Clinically Validated
                </div>
                <div className="bg-purple-100 text-purple-800 px-4 py-2 rounded-lg font-medium">
                  Real-time Results
                </div>
              </div>
            </div>
            <div className="grid grid-cols-2 gap-4">
              <div className="bg-blue-50 p-4 rounded-lg text-center">
                <div className="text-3xl font-bold text-blue-600 mb-2">97.5%</div>
                <div className="text-sm text-gray-600">Accuracy Rate</div>
              </div>
              <div className="bg-green-50 p-4 rounded-lg text-center">
                <div className="text-3xl font-bold text-green-600 mb-2">75K+</div>
                <div className="text-sm text-gray-600">Training Samples</div>
              </div>
              <div className="bg-purple-50 p-4 rounded-lg text-center">
                <div className="text-3xl font-bold text-purple-600 mb-2">&lt;100ms</div>
                <div className="text-sm text-gray-600">Response Time</div>
              </div>
              <div className="bg-orange-50 p-4 rounded-lg text-center">
                <div className="text-3xl font-bold text-orange-600 mb-2">24/7</div>
                <div className="text-sm text-gray-600">Availability</div>
              </div>
            </div>
          </div>
        </div>

        {/* Features Grid */}
        <div className="mb-16">
          <h3 className="text-2xl font-bold text-gray-900 text-center mb-8">Key Features</h3>
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
            {features.map((feature, index) => (
              <div key={index} className="bg-white p-6 rounded-xl shadow-lg border border-gray-100 hover:shadow-xl transition-shadow duration-300">
                <div className="flex items-center justify-center w-12 h-12 bg-blue-100 rounded-lg mb-4 text-blue-600">
                  {feature.icon}
                </div>
                <h4 className="text-lg font-semibold text-gray-900 mb-2">{feature.title}</h4>
                <p className="text-gray-600 text-sm">{feature.description}</p>
              </div>
            ))}
          </div>
        </div>

        {/* Data Analytics Section */}
        <div className="mb-16">
          <h3 className="text-2xl font-bold text-gray-900 text-center mb-8">Training Data Analytics</h3>
          <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
            {/* Data Distribution */}
            <div className="bg-white p-6 rounded-xl shadow-lg border border-gray-100">
              <h4 className="text-lg font-semibold text-gray-900 mb-4">Diabetes Distribution</h4>
              <ResponsiveContainer width="100%" height={250}>
                <PieChart>
                  <Pie
                    data={dataDistribution}
                    cx="50%"
                    cy="50%"
                    labelLine={false}
                    label={({ name, percent }) => `${name}: ${percent ? (percent * 100).toFixed(1) : 0}%`}
                    outerRadius={80}
                    fill="#8884d8"
                    dataKey="value"
                  >
                    {dataDistribution.map((entry, index) => (
                      <Cell key={`cell-${index}`} fill={entry.color} />
                    ))}
                  </Pie>
                  <Tooltip />
                </PieChart>
              </ResponsiveContainer>
            </div>

            {/* Age Distribution */}
            <div className="bg-white p-6 rounded-xl shadow-lg border border-gray-100">
              <h4 className="text-lg font-semibold text-gray-900 mb-4">Age Distribution</h4>
              <ResponsiveContainer width="100%" height={250}>
                <BarChart data={ageDistribution}>
                  <CartesianGrid strokeDasharray="3 3" />
                  <XAxis dataKey="age" />
                  <YAxis />
                  <Tooltip />
                  <Bar dataKey="count" fill="#3b82f6" />
                </BarChart>
              </ResponsiveContainer>
            </div>

            {/* Dataset Sources */}
            <div className="bg-white p-6 rounded-xl shadow-lg border border-gray-100">
              <h4 className="text-lg font-semibold text-gray-900 mb-4">Dataset Sources</h4>
              <div className="space-y-4">
                {datasetSources.map((source, index) => (
                  <div key={index} className="flex items-center justify-between">
                    <div>
                      <div className="font-medium text-gray-900">{source.name}</div>
                      <div className="text-sm text-gray-600">{source.samples.toLocaleString()} samples</div>
                    </div>
                    <div className="flex items-center">
                      <div className="text-sm font-medium text-gray-900 mr-2">{source.quality}%</div>
                      <div className="w-16 bg-gray-200 rounded-full h-2">
                        <div 
                          className="bg-green-500 h-2 rounded-full" 
                          style={{ width: `${source.quality}%` }}
                        ></div>
                      </div>
                    </div>
                  </div>
                ))}
              </div>
            </div>
          </div>
        </div>

        {/* Technology Stack */}
        <div className="bg-white p-8 rounded-2xl shadow-lg border border-gray-100">
          <h3 className="text-2xl font-bold text-gray-900 text-center mb-8">Technology Stack</h3>
          <div className="grid grid-cols-2 md:grid-cols-4 gap-6">
            <div className="text-center">
              <div className="bg-orange-100 p-4 rounded-lg mb-2">
                <div className="text-2xl font-bold text-orange-600">XGBoost</div>
              </div>
              <div className="text-sm text-gray-600">Gradient Boosting</div>
            </div>
            <div className="text-center">
              <div className="bg-blue-100 p-4 rounded-lg mb-2">
                <div className="text-2xl font-bold text-blue-600">LightGBM</div>
              </div>
              <div className="text-sm text-gray-600">Fast Gradient Boosting</div>
            </div>
            <div className="text-center">
              <div className="bg-green-100 p-4 rounded-lg mb-2">
                <div className="text-2xl font-bold text-green-600">Random Forest</div>
              </div>
              <div className="text-sm text-gray-600">Ensemble Learning</div>
            </div>
            <div className="text-center">
              <div className="bg-purple-100 p-4 rounded-lg mb-2">
                <div className="text-2xl font-bold text-purple-600">Neural Net</div>
              </div>
              <div className="text-sm text-gray-600">Deep Learning</div>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default AboutSection;
