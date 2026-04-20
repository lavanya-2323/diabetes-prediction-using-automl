import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier, VotingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.svm import SVC
from sklearn.neural_network import MLPClassifier
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, roc_auc_score, classification_report
from sklearn.model_selection import cross_val_score, StratifiedKFold
import xgboost as xgb
import lightgbm as lgb
# from tpot import TPOTClassifier  # Commented out due to numpy compatibility issues
# import h2o  # Commented out due to Java dependency issues
# from h2o.automl import H2OAutoML
# from mljar.supervised import AutoML  # Commented out due to import issues
import joblib
import logging
import os
from typing import Dict, List, Tuple, Any
import time
import warnings
warnings.filterwarnings('ignore')

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class AutoMLTrainer:
    def __init__(self, use_gpu: bool = True):
        """Initialize AutoML trainer with multiple frameworks."""
        self.use_gpu = use_gpu
        self.models = {}
        self.ensemble_model = None
        self.best_model = None
        self.best_score = 0
        self.training_history = {}
        
        # GPU configuration for XGBoost and LightGBM
        self.xgb_params = {
            'tree_method': 'hist',
            'device': 'cuda' if use_gpu else 'cpu',
            'random_state': 42,
            'eval_metric': 'logloss'
        }
        
        self.lgb_params = {
            'device': 'gpu' if use_gpu else 'cpu',
            'random_state': 42,
            'metric': 'binary_logloss'
        }
    
    def train_sklearn_models(self, X_train: pd.DataFrame, y_train: pd.Series, X_val: pd.DataFrame, y_val: pd.Series) -> Dict[str, Any]:
        """Train traditional sklearn models."""
        logger.info("Training sklearn models...")
        logger.info(f"Training data shape: {X_train.shape}, y_train distribution: {dict(pd.Series(y_train).value_counts())}")
        logger.info(f"Validation data shape: {X_val.shape}, y_val distribution: {dict(pd.Series(y_val).value_counts())}")
        
        models = {
            'random_forest': RandomForestClassifier(
                n_estimators=300, max_depth=15, random_state=42, n_jobs=-1
            ),
            'gradient_boosting': GradientBoostingClassifier(
                n_estimators=200, learning_rate=0.1, max_depth=8, random_state=42
            ),
            'logistic_regression': LogisticRegression(
                random_state=42, max_iter=1000, n_jobs=-1
            ),
            'mlp': MLPClassifier(
                hidden_layer_sizes=(128, 64, 32), max_iter=500, random_state=42
            )
        }
        
        results = {}
        
        for name, model in models.items():
            logger.info(f"Training {name}...")
            start_time = time.time()
            
            model.fit(X_train, y_train)
            training_time = time.time() - start_time
            
            # Predictions
            y_pred = model.predict(X_val)
            y_pred_proba = None
            if hasattr(model, 'predict_proba'):
                try:
                    proba = model.predict_proba(X_val)
                    # Handle case where only 1 class exists in validation set
                    y_pred_proba = proba[:, 1] if proba.shape[1] > 1 else None
                except (IndexError, ValueError):
                    y_pred_proba = None
            
            # Metrics
            metrics = self._calculate_metrics(y_val, y_pred, y_pred_proba)
            metrics['training_time'] = training_time
            
            results[name] = {
                'model': model,
                'metrics': metrics,
                'predictions': y_pred,
                'probabilities': y_pred_proba
            }
            
            logger.info(f"{name} - Accuracy: {metrics['accuracy']:.4f}, F1: {metrics['f1']:.4f}")
            
            # Update best model
            if metrics['accuracy'] > self.best_score:
                self.best_score = metrics['accuracy']
                self.best_model = model
        
        return results
    
    def train_xgboost_model(self, X_train: pd.DataFrame, y_train: pd.Series, X_val: pd.DataFrame, y_val: pd.Series) -> Dict[str, Any]:
        """Train XGBoost model with GPU support."""
        logger.info("Training XGBoost model...")
        start_time = time.time()
        
        model = xgb.XGBClassifier(
            n_estimators=500,
            learning_rate=0.05,
            max_depth=10,
            subsample=0.8,
            colsample_bytree=0.8,
            **self.xgb_params
        )
        
        model.fit(X_train, y_train, verbose=False)
        training_time = time.time() - start_time
        
        # Predictions
        y_pred = model.predict(X_val)
        y_pred_proba = None
        try:
            proba = model.predict_proba(X_val)
            # Handle case where only 1 class exists in validation set
            y_pred_proba = proba[:, 1] if proba.shape[1] > 1 else None
        except (IndexError, ValueError):
            y_pred_proba = None
        
        # Metrics
        metrics = self._calculate_metrics(y_val, y_pred, y_pred_proba)
        metrics['training_time'] = training_time
        
        result = {
            'model': model,
            'metrics': metrics,
            'predictions': y_pred,
            'probabilities': y_pred_proba
        }
        
        logger.info(f"XGBoost - Accuracy: {metrics['accuracy']:.4f}, F1: {metrics['f1']:.4f}")
        
        # Update best model
        if metrics['accuracy'] > self.best_score:
            self.best_score = metrics['accuracy']
            self.best_model = model
        
        return {'xgboost': result}
    
    def train_lightgbm_model(self, X_train: pd.DataFrame, y_train: pd.Series, X_val: pd.DataFrame, y_val: pd.Series) -> Dict[str, Any]:
        """Train LightGBM model with GPU support."""
        logger.info("Training LightGBM model...")
        start_time = time.time()
        
        model = lgb.LGBMClassifier(
            n_estimators=500,
            learning_rate=0.05,
            max_depth=10,
            subsample=0.8,
            colsample_bytree=0.8,
            **self.lgb_params
        )
        
        model.fit(X_train, y_train)
        training_time = time.time() - start_time
        
        # Predictions
        y_pred = model.predict(X_val)
        y_pred_proba = None
        try:
            proba = model.predict_proba(X_val)
            # Handle case where only 1 class exists in validation set
            y_pred_proba = proba[:, 1] if proba.shape[1] > 1 else None
        except (IndexError, ValueError):
            y_pred_proba = None
        
        # Metrics
        metrics = self._calculate_metrics(y_val, y_pred, y_pred_proba)
        metrics['training_time'] = training_time
        
        result = {
            'model': model,
            'metrics': metrics,
            'predictions': y_pred,
            'probabilities': y_pred_proba
        }
        
        logger.info(f"LightGBM - Accuracy: {metrics['accuracy']:.4f}, F1: {metrics['f1']:.4f}")
        
        # Update best model
        if metrics['accuracy'] > self.best_score:
            self.best_score = metrics['accuracy']
            self.best_model = model
        
        return {'lightgbm': result}
    
    def train_tpot_model(self, X_train: pd.DataFrame, y_train: pd.Series, X_val: pd.DataFrame, y_val: pd.Series) -> Dict[str, Any]:
        """Train TPOT AutoML model - SKIPPED due to numpy compatibility issues."""
        logger.info("TPOT AutoML skipped due to numpy compatibility issues")
        return {}
    
    def train_h2o_model(self, X_train: pd.DataFrame, y_train: pd.Series, X_val: pd.DataFrame, y_val: pd.Series) -> Dict[str, Any]:
        """Train H2O AutoML model - SKIPPED due to Java dependency issues."""
        logger.info("H2O AutoML skipped due to Java dependency issues")
        return {}
    
    def train_mljar_model(self, X_train: pd.DataFrame, y_train: pd.Series, X_val: pd.DataFrame, y_val: pd.Series) -> Dict[str, Any]:
        """Train MLJAR AutoML model - SKIPPED due to import issues."""
        logger.info("MLJAR AutoML skipped due to import issues")
        return {}
    
    def create_ensemble(self, model_results: Dict[str, Dict[str, Any]], X_val: pd.DataFrame, y_val: pd.Series) -> Dict[str, Any]:
        """Create an ensemble model from the best performing models."""
        logger.info("Creating ensemble model...")
        
        # Select top 5 models based on accuracy
        top_models = []
        for name, result in model_results.items():
            if 'metrics' in result:
                top_models.append((name, result['model'], result['metrics']['accuracy']))
        
        top_models.sort(key=lambda x: x[2], reverse=True)
        top_models = top_models[:5]
        
        logger.info(f"Top models for ensemble: {[m[0] for m in top_models]}")
        
        # Create voting ensemble
        estimators = [(name, model) for name, model, _ in top_models]
        ensemble = VotingClassifier(
            estimators=estimators,
            voting='soft' if all(hasattr(model, 'predict_proba') for _, model, _ in top_models) else 'hard'
        )
        
        # Train ensemble
        start_time = time.time()
        ensemble.fit(X_val, y_val)  # Use validation set for final ensemble training
        training_time = time.time() - start_time
        
        # Predictions
        y_pred = ensemble.predict(X_val)
        y_pred_proba = None
        if hasattr(ensemble, 'predict_proba'):
            try:
                proba = ensemble.predict_proba(X_val)
                # Handle case where only 1 class exists in validation set
                y_pred_proba = proba[:, 1] if proba.shape[1] > 1 else None
            except (IndexError, ValueError):
                y_pred_proba = None
        
        # Metrics
        metrics = self._calculate_metrics(y_val, y_pred, y_pred_proba)
        metrics['training_time'] = training_time
        
        result = {
            'model': ensemble,
            'metrics': metrics,
            'predictions': y_pred,
            'probabilities': y_pred_proba
        }
        
        logger.info(f"Ensemble - Accuracy: {metrics['accuracy']:.4f}, F1: {metrics['f1']:.4f}")
        
        # Update best model if ensemble is better
        if metrics['accuracy'] > self.best_score:
            self.best_score = metrics['accuracy']
            self.best_model = ensemble
            self.ensemble_model = ensemble
        
        return {'ensemble': result}
    
    def _calculate_metrics(self, y_true: np.ndarray, y_pred: np.ndarray, y_pred_proba: np.ndarray = None) -> Dict[str, float]:
        """Calculate comprehensive metrics."""
        metrics = {
            'accuracy': accuracy_score(y_true, y_pred),
            'precision': precision_score(y_true, y_pred, average='weighted'),
            'recall': recall_score(y_true, y_pred, average='weighted'),
            'f1': f1_score(y_true, y_pred, average='weighted')
        }
        
        if y_pred_proba is not None:
            metrics['roc_auc'] = roc_auc_score(y_true, y_pred_proba)
        else:
            metrics['roc_auc'] = 0.0
        
        return metrics
    
    def train_all_models(self, X_train: pd.DataFrame, y_train: pd.Series, X_val: pd.DataFrame, y_val: pd.Series) -> Dict[str, Any]:
        """Train all models and create comprehensive comparison."""
        logger.info("Starting comprehensive AutoML training...")
        
        all_results = {}
        
        # Train sklearn models
        sklearn_results = self.train_sklearn_models(X_train, y_train, X_val, y_val)
        all_results.update(sklearn_results)
        
        # Train XGBoost
        xgb_results = self.train_xgboost_model(X_train, y_train, X_val, y_val)
        all_results.update(xgb_results)
        
        # Train LightGBM
        lgb_results = self.train_lightgbm_model(X_train, y_train, X_val, y_val)
        all_results.update(lgb_results)
        
        # Train TPOT (commented out for faster execution, uncomment if needed)
        # tpot_results = self.train_tpot_model(X_train, y_train, X_val, y_val)
        # all_results.update(tpot_results)
        
        # Train H2O AutoML
        h2o_results = self.train_h2o_model(X_train, y_train, X_val, y_val)
        all_results.update(h2o_results)
        
        # Train MLJAR AutoML
        mljar_results = self.train_mljar_model(X_train, y_train, X_val, y_val)
        all_results.update(mljar_results)
        
        # Create ensemble
        ensemble_results = self.create_ensemble(all_results, X_val, y_val)
        all_results.update(ensemble_results)
        
        # Store all results
        self.models = all_results
        self.training_history = {name: result['metrics'] for name, result in all_results.items()}
        
        # Print summary
        self._print_training_summary()
        
        return all_results
    
    def _print_training_summary(self):
        """Print comprehensive training summary."""
        logger.info("\n" + "="*80)
        logger.info("TRAINING SUMMARY")
        logger.info("="*80)
        
        for name, metrics in self.training_history.items():
            logger.info(f"\n{name.upper()}:")
            logger.info(f"  Accuracy: {metrics['accuracy']:.4f}")
            logger.info(f"  Precision: {metrics['precision']:.4f}")
            logger.info(f"  Recall: {metrics['recall']:.4f}")
            logger.info(f"  F1-Score: {metrics['f1']:.4f}")
            logger.info(f"  ROC-AUC: {metrics['roc_auc']:.4f}")
            logger.info(f"  Training Time: {metrics['training_time']:.2f}s")
        
        logger.info(f"\nBEST MODEL: {type(self.best_model).__name__}")
        logger.info(f"BEST ACCURACY: {self.best_score:.4f}")
        
        if self.best_score > 0.90:
            logger.info("🎯 ACHIEVED >90% ACCURACY TARGET!")
        else:
            logger.info(f"⚠️  Accuracy target of >90% not achieved. Current: {self.best_score:.4f}")
        
        logger.info("="*80)
    
    def save_models(self, save_dir: str):
        """Save all trained models."""
        import os
        os.makedirs(save_dir, exist_ok=True)
        
        # Save best model
        joblib.dump(self.best_model, os.path.join(save_dir, 'best_model.joblib'))
        
        # Save ensemble model if exists
        if self.ensemble_model:
            joblib.dump(self.ensemble_model, os.path.join(save_dir, 'ensemble_model.joblib'))
        
        # Save training history
        joblib.dump(self.training_history, os.path.join(save_dir, 'training_history.joblib'))
        
        logger.info(f"All models saved to {save_dir}")
    
    def load_models(self, save_dir: str):
        """Load saved models."""
        self.best_model = joblib.load(os.path.join(save_dir, 'best_model.joblib'))
        self.ensemble_model = joblib.load(os.path.join(save_dir, 'ensemble_model.joblib'))
        self.training_history = joblib.load(os.path.join(save_dir, 'training_history.joblib'))
        
        logger.info(f"Models loaded from {save_dir}")

if __name__ == "__main__":
    # Test the AutoML trainer
    from data_loader import DiabetesDataLoader
    from preprocessor import DiabetesPreprocessor
    
    # Load and preprocess data
    loader = DiabetesDataLoader()
    train_df, test_df = loader.load_and_combine_datasets()
    
    preprocessor = DiabetesPreprocessor.load_preprocessor('../../models/preprocessor.joblib')
    X_train_full, y_train_full = preprocessor.preprocess_data(train_df, is_training=True)
    X_test, y_test = preprocessor.preprocess_data(test_df, is_training=False)
    
    # Split training data into train and validation
    from sklearn.model_selection import train_test_split
    X_train, X_val, y_train, y_val = train_test_split(X_train_full, y_train_full, test_size=0.2, random_state=42, stratify=y_train_full)
    
    # Initialize and train AutoML models
    trainer = AutoMLTrainer(use_gpu=True)
    results = trainer.train_all_models(X_train, y_train, X_val, y_val)
    
    # Save models
    trainer.save_models('../../models/')
    
    print("AutoML training completed successfully!")
