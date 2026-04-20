export interface PatientData {
  glucose: number;
  bmi: number;
  age: number;
  blood_pressure?: number;
  insulin?: number;
  skin_thickness?: number;
  pregnancies?: number;
}

export interface FormErrors {
  glucose?: string;
  bmi?: string;
  age?: string;
  blood_pressure?: string;
}

export interface PredictionResponse {
  prediction: number;
  probability: number;
  confidence: string;
  risk_level: string;
  recommendations: string[];
}

export interface ExplanationResponse {
  feature_importance: Record<string, number>;
  shap_values: Record<string, number>;
  top_positive_features: Record<string, number>;
  top_negative_features: Record<string, number>;
  explanation_text: string;
}

export interface ModelInfo {
  model_type: string;
  accuracy: number;
  features_used: string[];
  training_samples: number;
  last_updated: string;
}

export interface HealthMetrics {
  status: string;
  model_loaded: boolean;
  total_predictions: number;
  uptime: string;
}
