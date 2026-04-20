import pandas as pd
import numpy as np
from sklearn.preprocessing import StandardScaler, RobustScaler, MinMaxScaler
from sklearn.feature_selection import SelectKBest, f_classif, RFE
from sklearn.ensemble import RandomForestClassifier
from sklearn.decomposition import PCA
from sklearn.model_selection import cross_val_score
import logging
from typing import Tuple, Dict, Any
import joblib

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class DiabetesPreprocessor:
    def __init__(self):
        """Initialize the preprocessor with various scalers and feature selectors."""
        self.scalers = {
            'standard': StandardScaler(),
            'robust': RobustScaler(),
            'minmax': MinMaxScaler()
        }
        self.feature_selector = None
        self.selected_features = None
        self.scaler = None
        self.feature_importance = None
        self.pca = None
        
    def engineer_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """Engineer new features from existing ones."""
        df_engineered = df.copy()
        
        # BMI categories
        if 'bmi' in df.columns:
            df_engineered['bmi_category'] = pd.cut(
                df['bmi'], 
                bins=[0, 18.5, 25, 30, 60], 
                labels=['underweight', 'normal', 'overweight', 'obese']
            )
            df_engineered['bmi_risk'] = np.where(df['bmi'] > 30, 1, 0)
        
        # Glucose categories
        if 'glucose' in df.columns:
            df_engineered['glucose_category'] = pd.cut(
                df['glucose'],
                bins=[0, 70, 100, 126, 400],
                labels=['low', 'normal', 'prediabetes', 'diabetes']
            )
            df_engineered['glucose_risk'] = np.where(df['glucose'] > 126, 1, 0)
        
        # Age categories
        if 'age' in df.columns:
            df_engineered['age_category'] = pd.cut(
                df['age'],
                bins=[0, 30, 45, 60, 120],
                labels=['young', 'middle', 'senior', 'elderly']
            )
            df_engineered['age_risk'] = np.where(df['age'] > 45, 1, 0)
        
        # Blood pressure categories
        if 'blood_pressure' in df.columns:
            df_engineered['bp_category'] = pd.cut(
                df['blood_pressure'],
                bins=[0, 80, 90, 120, 250],
                labels=['normal', 'elevated', 'high_stage1', 'high_stage2']
            )
            df_engineered['bp_risk'] = np.where(df['blood_pressure'] > 90, 1, 0)
        
        # Interaction features
        if all(col in df.columns for col in ['glucose', 'bmi']):
            df_engineered['glucose_bmi_interaction'] = df['glucose'] * df['bmi']
            df_engineered['glucose_bmi_ratio'] = df['glucose'] / (df['bmi'] + 1e-8)
        
        if all(col in df.columns for col in ['age', 'bmi']):
            df_engineered['age_bmi_interaction'] = df['age'] * df['bmi']
        
        if all(col in df.columns for col in ['glucose', 'age']):
            df_engineered['glucose_age_interaction'] = df['glucose'] * df['age']
        
        # Polynomial features for key variables
        if 'glucose' in df.columns:
            df_engineered['glucose_squared'] = df['glucose'] ** 2
            df_engineered['glucose_log'] = np.log1p(df['glucose'])
        
        if 'bmi' in df.columns:
            df_engineered['bmi_squared'] = df['bmi'] ** 2
            df_engineered['bmi_log'] = np.log1p(df['bmi'])
        
        # Risk scores
        df_engineered['metabolic_risk_score'] = 0
        if 'glucose_risk' in df_engineered.columns:
            df_engineered['metabolic_risk_score'] += df_engineered['glucose_risk']
        if 'bmi_risk' in df_engineered.columns:
            df_engineered['metabolic_risk_score'] += df_engineered['bmi_risk']
        if 'bp_risk' in df_engineered.columns:
            df_engineered['metabolic_risk_score'] += df_engineered['bp_risk']
        if 'age_risk' in df_engineered.columns:
            df_engineered['metabolic_risk_score'] += df_engineered['age_risk']
        
        logger.info(f"Feature engineering completed. New shape: {df_engineered.shape}")
        return df_engineered
    
    def encode_categorical_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """Encode categorical features."""
        df_encoded = df.copy()
        
        # Identify categorical columns
        categorical_columns = df_encoded.select_dtypes(include=['object', 'category']).columns
        
        for col in categorical_columns:
            if col != 'source':  # Keep source column for tracking
                # One-hot encode categorical variables
                dummies = pd.get_dummies(df_encoded[col], prefix=col, drop_first=True)
                df_encoded = pd.concat([df_encoded, dummies], axis=1)
                df_encoded.drop(col, axis=1, inplace=True)
        
        logger.info(f"Categorical encoding completed. Shape: {df_encoded.shape}")
        return df_encoded
    
    def select_best_features(self, X: pd.DataFrame, y: pd.Series, method: str = 'hybrid') -> Tuple[pd.DataFrame, Any]:
        """Select the best features using multiple methods."""
        numeric_features = X.select_dtypes(include=[np.number]).columns
        X_numeric = X[numeric_features]
        
        selector = None
        
        if method == 'univariate':
            # Univariate feature selection
            selector = SelectKBest(score_func=f_classif, k=min(20, len(X_numeric.columns)))
            X_selected = selector.fit_transform(X_numeric, y)
            selected_features = X_numeric.columns[selector.get_support()]
            
        elif method == 'rfe':
            # Recursive Feature Elimination
            rf = RandomForestClassifier(n_estimators=100, random_state=42)
            selector = RFE(estimator=rf, n_features_to_select=min(15, len(X_numeric.columns)))
            X_selected = selector.fit_transform(X_numeric, y)
            selected_features = X_numeric.columns[selector.get_support()]
            
        else:  # hybrid method
            # Combine multiple methods
            # Method 1: Univariate selection
            selector_univariate = SelectKBest(score_func=f_classif, k=min(25, len(X_numeric.columns)))
            X_univariate = selector_univariate.fit_transform(X_numeric, y)
            features_univariate = X_numeric.columns[selector_univariate.get_support()]
            
            # Method 2: Feature importance from Random Forest
            rf = RandomForestClassifier(n_estimators=100, random_state=42)
            rf.fit(X_numeric, y)
            importances = pd.Series(rf.feature_importances_, index=X_numeric.columns)
            top_features = importances.nlargest(min(20, len(X_numeric.columns))).index
            
            # Take intersection of both methods
            selected_features = list(set(features_univariate) & set(top_features))
            
            if len(selected_features) < 10:  # Ensure we have enough features
                selected_features = list(set(features_univariate) | set(top_features))[:20]
            
            X_selected = X_numeric[selected_features]
            selector = selector_univariate  # Use the univariate selector as the default
            
            # Store feature importance
            self.feature_importance = importances[selected_features].sort_values(ascending=False)
        
        self.selected_features = selected_features
        logger.info(f"Feature selection completed. Selected {len(selected_features)} features: {selected_features}")
        
        return pd.DataFrame(X_selected, columns=selected_features, index=X.index), selector
    
    def scale_features(self, X: pd.DataFrame, scaler_type: str = 'robust') -> Tuple[pd.DataFrame, Any]:
        """Scale features using the specified scaler."""
        if scaler_type not in self.scalers:
            scaler_type = 'robust'
        
        self.scaler = self.scalers[scaler_type]
        X_scaled = self.scaler.fit_transform(X)
        
        logger.info(f"Feature scaling completed using {scaler_type} scaler")
        return pd.DataFrame(X_scaled, columns=X.columns, index=X.index), self.scaler
    
    def apply_pca(self, X: pd.DataFrame, variance_threshold: float = 0.95) -> Tuple[pd.DataFrame, Any]:
        """Apply PCA for dimensionality reduction."""
        pca = PCA(n_components=variance_threshold, random_state=42)
        X_pca = pca.fit_transform(X)
        
        self.pca = pca
        logger.info(f"PCA applied. Reduced from {X.shape[1]} to {X_pca.shape[1]} components")
        logger.info(f"Explained variance ratio: {pca.explained_variance_ratio_.sum():.3f}")
        
        return pd.DataFrame(X_pca, columns=[f'PC{i+1}' for i in range(X_pca.shape[1])], index=X.index), pca
    
    def preprocess_data(self, df: pd.DataFrame, is_training: bool = True) -> Tuple[pd.DataFrame, pd.Series]:
        """Complete preprocessing pipeline."""
        logger.info("Starting preprocessing pipeline...")
        
        # For prediction (is_training=False), we don't have a target column
        if is_training:
            # Separate features and target
            if 'diabetes' in df.columns:
                y = df['diabetes']
                X = df.drop(['diabetes'], axis=1)
            else:
                raise ValueError("Target column 'diabetes' not found in dataset")
        else:
            # For prediction, no target column needed
            X = df.copy()
            y = pd.Series([0] * len(X))  # Dummy target, won't be used for prediction
        
        # Store original columns for later use
        if is_training:
            self.original_columns = X.columns.tolist()
        
        # Feature engineering
        X = self.engineer_features(X)
        
        # Encode categorical features
        X = self.encode_categorical_features(X)
        
        # Remove source column if present (not needed for modeling)
        if 'source' in X.columns:
            X = X.drop('source', axis=1)
        
        if is_training:
            # Feature selection
            X, self.feature_selector = self.select_best_features(X, y)
            
            # Feature scaling
            X, self.scaler = self.scale_features(X)
            
            # Store preprocessing info
            logger.info(f"Preprocessing completed. Final shape: {X.shape}")
            
        else:
            # For prediction, use stored transformers
            if self.selected_features is None or self.scaler is None:
                raise ValueError("Preprocessor must be fitted on training data first")
            
            # Ensure all selected features are present
            missing_features = set(self.selected_features) - set(X.columns)
            if missing_features:
                logger.warning(f"Missing features in test data: {missing_features}")
                # Add missing features with zeros
                for feature in missing_features:
                    X[feature] = 0
            
            X = X[self.selected_features]
            X = pd.DataFrame(self.scaler.transform(X), columns=X.columns, index=X.index)
        
        return X, y
    
    def get_feature_importance(self) -> pd.Series:
        """Get feature importance scores."""
        return self.feature_importance if self.feature_importance is not None else pd.Series()
    
    def save_preprocessor(self, filepath: str):
        """Save the fitted preprocessor."""
        joblib.dump(self, filepath)
        logger.info(f"Preprocessor saved to {filepath}")
    
    @classmethod
    def load_preprocessor(cls, filepath: str):
        """Load a fitted preprocessor."""
        preprocessor = joblib.load(filepath)
        logger.info(f"Preprocessor loaded from {filepath}")
        return preprocessor

if __name__ == "__main__":
    # Test the preprocessor
    from data_loader import DiabetesDataLoader
    
    # Load data
    loader = DiabetesDataLoader()
    train_df, test_df = loader.load_and_combine_datasets()
    
    # Initialize and fit preprocessor
    preprocessor = DiabetesPreprocessor()
    X_train, y_train = preprocessor.preprocess_data(train_df, is_training=True)
    
    # Save preprocessor
    preprocessor.save_preprocessor('../../models/preprocessor.joblib')
    
    # Transform test data
    X_test, y_test = preprocessor.preprocess_data(test_df, is_training=False)
    
    print("Preprocessing pipeline completed successfully!")
    print(f"Training data shape: {X_train.shape}")
    print(f"Test data shape: {X_test.shape}")
    print(f"Selected features: {preprocessor.selected_features}")
    print(f"Feature importance:\n{preprocessor.get_feature_importance()}")
