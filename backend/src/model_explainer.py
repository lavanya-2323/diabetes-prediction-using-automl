import pandas as pd
import numpy as np
import shap
import lime
import lime.lime_tabular
import matplotlib.pyplot as plt
import seaborn as sns
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
import joblib
import logging
from typing import Dict, List, Tuple, Any, Optional
from sklearn.inspection import permutation_importance
import warnings
warnings.filterwarnings('ignore')

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class ModelExplainer:
    def __init__(self, model, preprocessor, feature_names: List[str]):
        """Initialize the model explainer."""
        self.model = model
        self.preprocessor = preprocessor
        self.feature_names = feature_names
        self.shap_explainer = None
        self.lime_explainer = None
        
        # Initialize explainers
        self._initialize_explainers()
    
    def _initialize_explainers(self):
        """Initialize SHAP and LIME explainers."""
        try:
            # Initialize SHAP explainer based on model type
            if hasattr(self.model, 'feature_importances_'):
                # Tree-based models
                self.shap_explainer = shap.TreeExplainer(self.model)
            elif hasattr(self.model, 'coef_'):
                # Linear models
                self.shap_explainer = shap.LinearExplainer(self.model)
            else:
                # Use KernelExplainer as fallback
                self.shap_explainer = shap.KernelExplainer(self.model, shap.sample(np.zeros((1, len(self.feature_names))), 100))
            
            logger.info("SHAP explainer initialized successfully")
        except Exception as e:
            logger.warning(f"Failed to initialize SHAP explainer: {str(e)}")
        
        try:
            # Initialize LIME explainer
            self.lime_explainer = lime.lime_tabular.LimeTabularExplainer(
                training_data=np.zeros((100, len(self.feature_names))),
                feature_names=self.feature_names,
                mode='classification',
                discretize_continuous=True
            )
            logger.info("LIME explainer initialized successfully")
        except Exception as e:
            logger.warning(f"Failed to initialize LIME explainer: {str(e)}")
    
    def get_feature_importance(self, X: pd.DataFrame, y: pd.Series = None) -> Dict[str, Any]:
        """Get comprehensive feature importance analysis."""
        importance_results = {}
        
        # 1. Model built-in feature importance
        if hasattr(self.model, 'feature_importances_'):
            builtin_importance = pd.Series(
                self.model.feature_importances_, 
                index=self.feature_names
            ).sort_values(ascending=False)
            importance_results['builtin'] = builtin_importance
        
        # 2. Permutation importance
        try:
            perm_importance = permutation_importance(
                self.model, X, y, n_repeats=10, random_state=42, n_jobs=-1
            )
            perm_importance_df = pd.DataFrame({
                'feature': self.feature_names,
                'importance': perm_importance.importances_mean,
                'std': perm_importance.importances_std
            }).sort_values('importance', ascending=False)
            
            importance_results['permutation'] = perm_importance_df.set_index('feature')['importance']
            logger.info("Permutation importance calculated successfully")
        except Exception as e:
            logger.warning(f"Failed to calculate permutation importance: {str(e)}")
        
        # 3. SHAP feature importance
        try:
            shap_values = self.get_shap_values(X)
            if shap_values is not None:
                shap_importance = np.abs(shap_values).mean(0)
                shap_importance_df = pd.Series(
                    shap_importance, 
                    index=self.feature_names
                ).sort_values(ascending=False)
                importance_results['shap'] = shap_importance_df
                logger.info("SHAP importance calculated successfully")
        except Exception as e:
            logger.warning(f"Failed to calculate SHAP importance: {str(e)}")
        
        return importance_results
    
    def get_shap_values(self, X: pd.DataFrame, nsamples: int = 100) -> Optional[np.ndarray]:
        """Calculate SHAP values for the given data."""
        if self.shap_explainer is None:
            return None
        
        try:
            # Sample data if too large
            if len(X) > nsamples:
                X_sample = X.sample(nsamples, random_state=42)
            else:
                X_sample = X
            
            shap_values = self.shap_explainer.shap_values(X_sample)
            
            # For classification, take the positive class
            if isinstance(shap_values, list):
                shap_values = shap_values[1]
            
            return shap_values
        except Exception as e:
            logger.error(f"Error calculating SHAP values: {str(e)}")
            return None
    
    def explain_single_prediction(self, instance: pd.Series, method: str = 'shap') -> Dict[str, Any]:
        """Explain a single prediction using SHAP or LIME."""
        explanation = {}
        
        if method.lower() == 'shap':
            explanation = self._explain_with_shap(instance)
        elif method.lower() == 'lime':
            explanation = self._explain_with_lime(instance)
        else:
            explanation = self._explain_with_shap(instance)
            lime_explanation = self._explain_with_lime(instance)
            explanation['lime'] = lime_explanation.get('lime', {})
        
        return explanation
    
    def _explain_with_shap(self, instance: pd.Series) -> Dict[str, Any]:
        """Explain prediction using SHAP."""
        try:
            if self.shap_explainer is None:
                return {'error': 'SHAP explainer not available'}
            
            # Convert instance to DataFrame if needed
            if isinstance(instance, pd.Series):
                instance_df = instance.to_frame().T
            else:
                instance_df = instance
            
            # Calculate SHAP values
            shap_values = self.shap_explainer.shap_values(instance_df)
            
            # For classification, take the positive class
            if isinstance(shap_values, list):
                shap_values = shap_values[1]
            
            # Get base value (expected value)
            if hasattr(self.shap_explainer, 'expected_value'):
                if isinstance(self.shap_explainer.expected_value, list):
                    base_value = self.shap_explainer.expected_value[1]
                else:
                    base_value = self.shap_explainer.expected_value
            else:
                base_value = 0
            
            # Create explanation
            feature_contributions = {}
            for i, feature in enumerate(self.feature_names):
                if i < len(shap_values[0]):
                    feature_contributions[feature] = float(shap_values[0][i])
            
            # Get prediction
            prediction = self.model.predict(instance_df)[0]
            prediction_proba = None
            if hasattr(self.model, 'predict_proba'):
                prediction_proba = self.model.predict_proba(instance_df)[0].tolist()
            
            return {
                'method': 'shap',
                'base_value': float(base_value),
                'prediction': int(prediction),
                'prediction_proba': prediction_proba,
                'feature_contributions': feature_contributions,
                'top_positive_features': dict(sorted(
                    feature_contributions.items(), 
                    key=lambda x: x[1], 
                    reverse=True
                )[:5]),
                'top_negative_features': dict(sorted(
                    feature_contributions.items(), 
                    key=lambda x: x[1]
                )[:5])
            }
            
        except Exception as e:
            logger.error(f"Error in SHAP explanation: {str(e)}")
            return {'error': f'SHAP explanation failed: {str(e)}'}
    
    def _explain_with_lime(self, instance: pd.Series) -> Dict[str, Any]:
        """Explain prediction using LIME."""
        try:
            if self.lime_explainer is None:
                return {'error': 'LIME explainer not available'}
            
            # Convert instance to numpy array
            if isinstance(instance, pd.Series):
                instance_array = instance.values.reshape(1, -1)
            else:
                instance_array = instance.reshape(1, -1)
            
            # Get prediction
            prediction = self.model.predict(instance_array)[0]
            prediction_proba = None
            if hasattr(self.model, 'predict_proba'):
                prediction_proba = self.model.predict_proba(instance_array)[0].tolist()
            
            # Explain with LIME
            exp = self.lime_explainer.explain_instance(
                data_row=instance_array[0],
                predict_fn=self.model.predict_proba,
                num_features=10
            )
            
            # Extract feature contributions
            feature_contributions = {}
            for feature, contribution in exp.as_list():
                feature_contributions[feature] = contribution
            
            return {
                'method': 'lime',
                'prediction': int(prediction),
                'prediction_proba': prediction_proba,
                'feature_contributions': feature_contributions,
                'score': exp.score,
                'intercept': exp.intercept[1] if len(exp.intercept) > 1 else exp.intercept[0],
                'local_pred': exp.local_pred[1] if len(exp.local_pred) > 1 else exp.local_pred[0]
            }
            
        except Exception as e:
            logger.error(f"Error in LIME explanation: {str(e)}")
            return {'error': f'LIME explanation failed: {str(e)}'}
    
    def create_feature_importance_plot(self, importance_data: Dict[str, pd.Series], plot_type: str = 'bar') -> go.Figure:
        """Create interactive feature importance plot."""
        fig = make_subplots(
            rows=2, cols=2,
            subplot_titles=('Built-in Importance', 'Permutation Importance', 'SHAP Importance', 'Combined'),
            specs=[[{"type": "bar"}, {"type": "bar"}],
                   [{"type": "bar"}, {"type": "scatter"}]]
        )
        
        colors = ['#1f77b4', '#ff7f0e', '#2ca02c', '#d62728']
        
        for i, (method, data) in enumerate(importance_data.items()):
            if data is None or len(data) == 0:
                continue
                
            row = i // 2 + 1
            col = i % 2 + 1
            
            if method == 'permutation' and isinstance(data, pd.DataFrame):
                # Handle permutation importance with error bars
                fig.add_trace(
                    go.Bar(
                        x=data.index,
                        y=data['importance'],
                        error_y=dict(type='data', array=data['std']),
                        name=method.title(),
                        marker_color=colors[i]
                    ),
                    row=row, col=col
                )
            else:
                # Handle regular importance
                fig.add_trace(
                    go.Bar(
                        x=data.index[:15],  # Top 15 features
                        y=data.values[:15],
                        name=method.title(),
                        marker_color=colors[i]
                    ),
                    row=row, col=col
                )
        
        # Combined plot
        if len(importance_data) > 1:
            combined_data = {}
            for method, data in importance_data.items():
                if data is not None:
                    if isinstance(data, pd.DataFrame):
                        data = data['importance']
                    for feature, importance in data.head(10).items():
                        if feature not in combined_data:
                            combined_data[feature] = {}
                        combined_data[feature][method] = importance
            
            # Create combined scatter plot
            for i, (feature, methods) in enumerate(list(combined_data.items())[:10]):
                x_vals = list(methods.values())
                y_vals = [i] * len(x_vals)
                
                fig.add_trace(
                    go.Scatter(
                        x=x_vals,
                        y=y_vals,
                        mode='markers+lines',
                        name=feature,
                        text=list(methods.keys()),
                        hovertemplate='<b>%{text}</b><br>Importance: %{x}<extra></extra>'
                    ),
                    row=2, col=2
                )
        
        fig.update_layout(
            height=800,
            title_text="Feature Importance Analysis",
            showlegend=False
        )
        
        # Update x-axis for each subplot
        for i in range(1, 3):
            for j in range(1, 3):
                fig.update_xaxes(tickangle=45, row=i, col=j)
        
        return fig
    
    def create_shap_summary_plot(self, X: pd.DataFrame, nsamples: int = 100) -> Optional[go.Figure]:
        """Create SHAP summary plot."""
        try:
            shap_values = self.get_shap_values(X, nsamples)
            if shap_values is None:
                return None
            
            # Create summary plot data
            feature_importance = np.abs(shap_values).mean(0)
            feature_order = np.argsort(feature_importance)[::-1]
            
            fig = go.Figure()
            
            for i, feature_idx in enumerate(feature_order[:15]):
                feature_name = self.feature_names[feature_idx]
                feature_shap = shap_values[:, feature_idx]
                
                fig.add_trace(go.Violin(
                    y=feature_shap,
                    name=feature_name,
                    box_visible=True,
                    meanline_visible=True
                ))
            
            fig.update_layout(
                title="SHAP Summary Plot - Feature Impact on Predictions",
                xaxis_title="SHAP Value",
                yaxis_title="Features",
                height=600,
                showlegend=False
            )
            
            return fig
            
        except Exception as e:
            logger.error(f"Error creating SHAP summary plot: {str(e)}")
            return None
    
    def create_prediction_explanation_plot(self, instance: pd.Series, method: str = 'shap') -> Optional[go.Figure]:
        """Create prediction explanation waterfall plot."""
        explanation = self.explain_single_prediction(instance, method)
        
        if 'error' in explanation:
            return None
        
        fig = go.Figure()
        
        if method == 'shap':
            # Create waterfall plot for SHAP
            base_value = explanation['base_value']
            contributions = explanation['feature_contributions']
            
            # Sort features by contribution magnitude
            sorted_features = sorted(contributions.items(), key=lambda x: abs(x[1]), reverse=True)
            
            # Calculate cumulative values
            cumulative = base_value
            x_values = [base_value]
            y_labels = ['Base Value']
            
            for feature, contribution in sorted_features[:10]:  # Top 10 features
                cumulative += contribution
                x_values.append(cumulative)
                y_labels.append(f"{feature}: {contribution:.3f}")
            
            # Create waterfall
            fig.add_trace(go.Scatter(
                x=x_values,
                y=y_labels,
                mode='markers+lines',
                marker=dict(size=8, color=['blue'] + ['red' if x < 0 else 'green' for x in [c for f, c in sorted_features[:10]]]),
                line=dict(color='black', width=2)
            ))
            
            fig.add_vline(x=explanation['prediction'], line_dash="dash", line_color="red", 
                         annotation_text=f"Prediction: {explanation['prediction']}")
            
        fig.update_layout(
            title=f"Prediction Explanation ({method.upper()})",
            xaxis_title="Prediction Value",
            height=600,
            showlegend=False
        )
        
        return fig
    
    def generate_explanation_report(self, X: pd.DataFrame, y: pd.Series, instance: pd.Series = None) -> Dict[str, Any]:
        """Generate comprehensive explanation report."""
        report = {
            'model_info': {
                'model_type': type(self.model).__name__,
                'num_features': len(self.feature_names),
                'feature_names': self.feature_names
            },
            'feature_importance': self.get_feature_importance(X, y),
            'model_performance': self._calculate_model_performance(X, y)
        }
        
        if instance is not None:
            report['single_prediction_explanation'] = {
                'shap': self.explain_single_prediction(instance, 'shap'),
                'lime': self.explain_single_prediction(instance, 'lime')
            }
        
        return report
    
    def _calculate_model_performance(self, X: pd.DataFrame, y: pd.Series) -> Dict[str, float]:
        """Calculate basic model performance metrics."""
        try:
            from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, roc_auc_score
            
            y_pred = self.model.predict(X)
            y_pred_proba = None
            if hasattr(self.model, 'predict_proba'):
                y_pred_proba = self.model.predict_proba(X)[:, 1]
            
            metrics = {
                'accuracy': accuracy_score(y, y_pred),
                'precision': precision_score(y, y_pred, average='weighted'),
                'recall': recall_score(y, y_pred, average='weighted'),
                'f1_score': f1_score(y, y_pred, average='weighted')
            }
            
            if y_pred_proba is not None:
                metrics['roc_auc'] = roc_auc_score(y, y_pred_proba)
            
            return metrics
            
        except Exception as e:
            logger.error(f"Error calculating model performance: {str(e)}")
            return {}
    
    def save_explainer(self, filepath: str):
        """Save the explainer object."""
        joblib.dump(self, filepath)
        logger.info(f"Explainer saved to {filepath}")
    
    @classmethod
    def load_explainer(cls, filepath: str):
        """Load a saved explainer object."""
        explainer = joblib.load(filepath)
        logger.info(f"Explainer loaded from {filepath}")
        return explainer

if __name__ == "__main__":
    # Test the model explainer
    from data_loader import DiabetesDataLoader
    from preprocessor import DiabetesPreprocessor
    from automl_trainer import AutoMLTrainer
    
    # Load data and models
    loader = DiabetesDataLoader()
    train_df, test_df = loader.load_and_combine_datasets()
    
    preprocessor = DiabetesPreprocessor.load_preprocessor('../../models/preprocessor.joblib')
    X_train, y_train = preprocessor.preprocess_data(train_df, is_training=False)
    X_test, y_test = preprocessor.preprocess_data(test_df, is_training=False)
    
    # Load trained model
    trainer = AutoMLTrainer()
    trainer.load_models('../../models/')
    
    # Create explainer
    explainer = ModelExplainer(
        trainer.best_model, 
        preprocessor, 
        preprocessor.selected_features
    )
    
    # Generate explanations
    importance_report = explainer.get_feature_importance(X_test, y_test)
    
    # Explain a single prediction
    sample_instance = X_test.iloc[0]
    single_explanation = explainer.explain_single_prediction(sample_instance)
    
    print("Model explainer test completed successfully!")
    print(f"Feature importance methods available: {list(importance_report.keys())}")
    print(f"Single prediction explanation method: {single_explanation.get('method', 'Unknown')}")
    
    # Save explainer
    explainer.save_explainer('../../models/explainer.joblib')
