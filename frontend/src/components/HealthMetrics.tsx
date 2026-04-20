import React, { useState, useEffect } from 'react';
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer, AreaChart, Area, ScatterChart, Scatter } from 'recharts';
import { TrendingUp, Activity, Heart, AlertTriangle, CheckCircle } from 'lucide-react';

interface HealthMetricsProps {
  className?: string;
}

const HealthMetrics: React.FC<HealthMetricsProps> = ({ className = '' }) => {
  const [selectedTimeRange, setSelectedTimeRange] = useState('7d');
  
  // Simulated real-time health metrics
  const [realTimeData, setRealTimeData] = useState([
    { time: '00:00', glucose: 95, heartRate: 72, bloodPressure: 120, risk: 0.15 },
    { time: '04:00', glucose: 92, heartRate: 68, bloodPressure: 118, risk: 0.12 },
    { time: '08:00', glucose: 110, heartRate: 75, bloodPressure: 125, risk: 0.18 },
    { time: '12:00', glucose: 125, heartRate: 80, bloodPressure: 130, risk: 0.25 },
    { time: '16:00', glucose: 115, heartRate: 78, bloodPressure: 128, risk: 0.22 },
    { time: '20:00', glucose: 105, heartRate: 74, bloodPressure: 122, risk: 0.16 },
    { time: '23:59', glucose: 98, heartRate: 70, bloodPressure: 119, risk: 0.14 }
  ]);

  // Risk trend data
  const riskTrendData = [
    { date: 'Mon', risk: 0.15, prediction: 0.18 },
    { date: 'Tue', risk: 0.18, prediction: 0.20 },
    { date: 'Wed', risk: 0.22, prediction: 0.21 },
    { date: 'Thu', risk: 0.20, prediction: 0.19 },
    { date: 'Fri', risk: 0.25, prediction: 0.24 },
    { date: 'Sat', risk: 0.21, prediction: 0.22 },
    { date: 'Sun', risk: 0.19, prediction: 0.20 }
  ];

  // Correlation data
  const correlationData = [
    { glucose: 80, bmi: 22, age: 25, risk: 0.05 },
    { glucose: 95, bmi: 24, age: 32, risk: 0.12 },
    { glucose: 110, bmi: 26, age: 38, risk: 0.18 },
    { glucose: 125, bmi: 28, age: 45, risk: 0.25 },
    { glucose: 140, bmi: 30, age: 52, risk: 0.35 },
    { glucose: 155, bmi: 32, age: 58, risk: 0.45 },
    { glucose: 170, bmi: 35, age: 65, risk: 0.58 }
  ];

  // Health alerts
  const healthAlerts = [
    { type: 'warning', message: 'Glucose levels slightly elevated after meals', time: '2 hours ago' },
    { type: 'info', message: 'Blood pressure within normal range', time: '4 hours ago' },
    { type: 'success', message: 'Risk assessment improved by 5%', time: '1 day ago' },
    { type: 'warning', message: 'Consider increasing physical activity', time: '2 days ago' }
  ];

  // Simulate real-time updates
  useEffect(() => {
    const interval = setInterval(() => {
      setRealTimeData(prev => {
        const newData = [...prev];
        const lastEntry = newData[newData.length - 1];
        const newGlucose = Math.max(80, Math.min(180, lastEntry.glucose + (Math.random() - 0.5) * 10));
        const newHeartRate = Math.max(60, Math.min(100, lastEntry.heartRate + (Math.random() - 0.5) * 5));
        const newBloodPressure = Math.max(110, Math.min(140, lastEntry.bloodPressure + (Math.random() - 0.5) * 8));
        const newRisk = Math.max(0, Math.min(1, (newGlucose - 80) / 100 + (newBloodPressure - 110) / 200));
        
        return newData.slice(1).concat({
          time: new Date().toLocaleTimeString('en-US', { hour: '2-digit', minute: '2-digit' }),
          glucose: Math.round(newGlucose),
          heartRate: Math.round(newHeartRate),
          bloodPressure: Math.round(newBloodPressure),
          risk: Math.round(newRisk * 100) / 100
        });
      });
    }, 5000);

    return () => clearInterval(interval);
  }, []);

  const getAlertIcon = (type: string) => {
    switch (type) {
      case 'warning':
        return <AlertTriangle className="w-5 h-5 text-yellow-500" />;
      case 'success':
        return <CheckCircle className="w-5 h-5 text-green-500" />;
      default:
        return <Activity className="w-5 h-5 text-blue-500" />;
    }
  };

  const getAlertBgColor = (type: string) => {
    switch (type) {
      case 'warning':
        return 'bg-yellow-50 border-yellow-200';
      case 'success':
        return 'bg-green-50 border-green-200';
      default:
        return 'bg-blue-50 border-blue-200';
    }
  };

  return (
    <div className={`space-y-8 ${className}`}>
      {/* Header */}
      <div className="text-center">
        <h2 className="text-3xl font-bold text-gray-900 mb-4">Health Metrics Dashboard</h2>
        <p className="text-gray-600 max-w-3xl mx-auto">
          Real-time monitoring of key health indicators and risk trends with predictive analytics
        </p>
      </div>

      {/* Time Range Selector */}
      <div className="flex justify-center">
        <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-1 inline-flex">
          {['24h', '7d', '30d', '90d'].map((range) => (
            <button
              key={range}
              onClick={() => setSelectedTimeRange(range)}
              className={`px-4 py-2 rounded-md text-sm font-medium transition-colors ${
                selectedTimeRange === range
                  ? 'bg-blue-500 text-white'
                  : 'text-gray-600 hover:text-gray-900'
              }`}
            >
              {range}
            </button>
          ))}
        </div>
      </div>

      {/* Real-time Metrics */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
        <div className="bg-white p-6 rounded-xl shadow-lg border border-gray-100">
          <h3 className="text-xl font-semibold text-gray-900 mb-6">Real-time Health Monitoring</h3>
          <ResponsiveContainer width="100%" height={300}>
            <LineChart data={realTimeData}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis dataKey="time" />
              <YAxis />
              <Tooltip />
              <Legend />
              <Line type="monotone" dataKey="glucose" stroke="#3b82f6" name="Glucose (mg/dL)" strokeWidth={2} />
              <Line type="monotone" dataKey="bloodPressure" stroke="#ef4444" name="Blood Pressure" strokeWidth={2} />
              <Line type="monotone" dataKey="heartRate" stroke="#10b981" name="Heart Rate" strokeWidth={2} />
            </LineChart>
          </ResponsiveContainer>
        </div>

        <div className="bg-white p-6 rounded-xl shadow-lg border border-gray-100">
          <h3 className="text-xl font-semibold text-gray-900 mb-6">Risk Score Trend</h3>
          <ResponsiveContainer width="100%" height={300}>
            <AreaChart data={riskTrendData}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis dataKey="date" />
              <YAxis />
              <Tooltip />
              <Legend />
              <Area type="monotone" dataKey="risk" stroke="#f59e0b" fill="#fbbf24" fillOpacity={0.6} name="Actual Risk" />
              <Area type="monotone" dataKey="prediction" stroke="#8b5cf6" fill="#a78bfa" fillOpacity={0.6} name="Predicted Risk" />
            </AreaChart>
          </ResponsiveContainer>
        </div>
      </div>

      {/* Correlation Analysis */}
      <div className="bg-white p-6 rounded-xl shadow-lg border border-gray-100">
        <h3 className="text-xl font-semibold text-gray-900 mb-6">Health Parameter Correlations</h3>
        <ResponsiveContainer width="100%" height={400}>
          <ScatterChart>
            <CartesianGrid strokeDasharray="3 3" />
            <XAxis dataKey="glucose" name="Glucose" unit=" mg/dL" />
            <YAxis dataKey="risk" name="Risk Score" />
            <Tooltip cursor={{ strokeDasharray: '3 3' }} />
            <Scatter name="Patients" data={correlationData} fill="#3b82f6" />
          </ScatterChart>
        </ResponsiveContainer>
        <div className="mt-4 text-center text-sm text-gray-600">
          Glucose levels vs. Diabetes Risk Score correlation analysis
        </div>
      </div>

      {/* Health Alerts */}
      <div className="bg-white p-6 rounded-xl shadow-lg border border-gray-100">
        <h3 className="text-xl font-semibold text-gray-900 mb-6">Health Alerts & Recommendations</h3>
        <div className="space-y-4">
          {healthAlerts.map((alert, index) => (
            <div key={index} className={`p-4 rounded-lg border ${getAlertBgColor(alert.type)}`}>
              <div className="flex items-start">
                <div className="flex-shrink-0 mr-3">
                  {getAlertIcon(alert.type)}
                </div>
                <div className="flex-1">
                  <p className="text-gray-900 font-medium">{alert.message}</p>
                  <p className="text-gray-600 text-sm mt-1">{alert.time}</p>
                </div>
              </div>
            </div>
          ))}
        </div>
      </div>

      {/* Key Metrics Cards */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-6">
        <div className="bg-gradient-to-r from-blue-500 to-blue-600 p-6 rounded-xl text-white">
          <div className="flex items-center justify-between mb-2">
            <Heart className="w-8 h-8" />
            <span className="text-2xl font-bold">105</span>
          </div>
          <div className="text-blue-100">Avg Glucose (mg/dL)</div>
          <div className="text-xs text-blue-200 mt-1">Normal: 70-100</div>
        </div>

        <div className="bg-gradient-to-r from-green-500 to-green-600 p-6 rounded-xl text-white">
          <div className="flex items-center justify-between mb-2">
            <Activity className="w-8 h-8" />
            <span className="text-2xl font-bold">74</span>
          </div>
          <div className="text-green-100">Heart Rate (bpm)</div>
          <div className="text-xs text-green-200 mt-1">Normal: 60-100</div>
        </div>

        <div className="bg-gradient-to-r from-purple-500 to-purple-600 p-6 rounded-xl text-white">
          <div className="flex items-center justify-between mb-2">
            <TrendingUp className="w-8 h-8" />
            <span className="text-2xl font-bold">0.19</span>
          </div>
          <div className="text-purple-100">Risk Score</div>
          <div className="text-xs text-purple-200 mt-1">Low Risk</div>
        </div>

        <div className="bg-gradient-to-r from-orange-500 to-orange-600 p-6 rounded-xl text-white">
          <div className="flex items-center justify-between mb-2">
            <AlertTriangle className="w-8 h-8" />
            <span className="text-2xl font-bold">2</span>
          </div>
          <div className="text-orange-100">Active Alerts</div>
          <div className="text-xs text-orange-200 mt-1">Requires attention</div>
        </div>
      </div>
    </div>
  );
};

export default HealthMetrics;
