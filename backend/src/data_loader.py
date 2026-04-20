import os
import pandas as pd
import numpy as np
from kaggle.api.kaggle_api_extended import KaggleApi
from typing import List, Tuple
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class DiabetesDataLoader:
    def __init__(self, kaggle_json_path: str = None):
        """Initialize the data loader with Kaggle API credentials."""
        if kaggle_json_path is None:
            kaggle_json_path = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), 'kaggle.json')
        
        self.api = KaggleApi()
        self.api.authenticate()
        self.data_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), 'data')
        os.makedirs(self.data_dir, exist_ok=True)
    
    def download_datasets(self) -> List[str]:
        """Download multiple diabetes datasets from Kaggle."""
        datasets = [
            {
                'name': 'PIMA Indians Diabetes',
                'dataset': 'uciml/pima-indians-diabetes-database',
                'file': 'diabetes.csv'
            },
            {
                'name': 'CDC Diabetes Health Indicators',
                'dataset': 'cdc/diabetes-health-indicators-b505cd7d',
                'file': 'diabetes_binary_5050split_health_indicators_BRFSS2015.csv'
            },
            {
                'name': 'Diabetes 130 US Hospitals',
                'dataset': 'brandao/diabetes',
                'file': 'dataset_diabetes/diabetic_data.csv'
            },
            {
                'name': 'Early Stage Diabetes Risk Prediction',
                'dataset': 'iammustafatz/diabetes-prediction-dataset',
                'file': 'diabetes_prediction_dataset.csv'
            }
        ]
        
        downloaded_files = []
        
        for dataset_info in datasets:
            try:
                logger.info(f"Downloading {dataset_info['name']}...")
                self.api.dataset_download_files(
                    dataset_info['dataset'],
                    path=self.data_dir,
                    unzip=True
                )
                downloaded_files.append(dataset_info['file'])
                logger.info(f"Successfully downloaded {dataset_info['name']}")
            except Exception as e:
                logger.error(f"Failed to download {dataset_info['name']}: {str(e)}")
        
        return downloaded_files
    
    def load_and_combine_datasets(self) -> Tuple[pd.DataFrame, pd.DataFrame]:
        """Load and combine multiple diabetes datasets."""
        datasets = []
        
        # Load PIMA Indians Diabetes Dataset
        try:
            pima_path = os.path.join(self.data_dir, 'diabetes.csv')
            if os.path.exists(pima_path):
                pima_df = pd.read_csv(pima_path)
                # Standardize column names
                pima_df.columns = [col.lower().replace(' ', '_') for col in pima_df.columns]
                datasets.append(('PIMA', pima_df))
                logger.info(f"Loaded PIMA dataset: {pima_df.shape}")
        except Exception as e:
            logger.error(f"Failed to load PIMA dataset: {str(e)}")
        
        # Load CDC Diabetes Dataset
        try:
            cdc_path = os.path.join(self.data_dir, 'diabetes_binary_5050split_health_indicators_BRFSS2015.csv')
            if os.path.exists(cdc_path):
                cdc_df = pd.read_csv(cdc_path)
                cdc_df.columns = [col.lower().replace(' ', '_') for col in cdc_df.columns]
                datasets.append(('CDC', cdc_df))
                logger.info(f"Loaded CDC dataset: {cdc_df.shape}")
        except Exception as e:
            logger.error(f"Failed to load CDC dataset: {str(e)}")
        
        # Load Early Stage Diabetes Dataset
        try:
            early_path = os.path.join(self.data_dir, 'diabetes_prediction_dataset.csv')
            if os.path.exists(early_path):
                early_df = pd.read_csv(early_path)
                early_df.columns = [col.lower().replace(' ', '_') for col in early_df.columns]
                datasets.append(('Early', early_df))
                logger.info(f"Loaded Early Stage dataset: {early_df.shape}")
        except Exception as e:
            logger.error(f"Failed to load Early Stage dataset: {str(e)}")
        
        if not datasets:
            raise ValueError("No datasets could be loaded!")
        
        # Combine datasets with common features
        combined_df = self._combine_datasets_with_common_features(datasets)
        
        # Split into train and test sets (80-20 split)
        from sklearn.model_selection import train_test_split
        train_df, test_df = train_test_split(combined_df, test_size=0.2, random_state=42, stratify=combined_df['diabetes'])
        
        logger.info(f"Combined dataset shape: {combined_df.shape}")
        logger.info(f"Training set shape: {train_df.shape}")
        logger.info(f"Test set shape: {test_df.shape}")
        
        return train_df, test_df
    
    def _combine_datasets_with_common_features(self, datasets: List[Tuple[str, pd.DataFrame]]) -> pd.DataFrame:
        """Combine datasets focusing on common features."""
        # Define common feature mapping
        common_features = {
            'glucose': ['glucose', 'fasting_blood_sugar', 'blood_glucose_level'],
            'bmi': ['bmi', 'body_mass_index'],
            'age': ['age'],
            'blood_pressure': ['blood_pressure', 'bp', 'systolic_bp'],
            'insulin': ['insulin'],
            'skin_thickness': ['skin_thickness', 'skin_fold_thickness'],
            'pregnancies': ['pregnancies', 'pregnant'],
            'diabetes': ['diabetes', 'outcome', 'diabetes_binary', 'class']
        }
        
        combined_data = []
        
        for name, df in datasets:
            # Create a standardized version of the dataset
            standardized_df = pd.DataFrame()
            
            for standard_feature, possible_names in common_features.items():
                for col in df.columns:
                    if any(possible_name.lower() in col.lower() for possible_name in possible_names):
                        standardized_df[standard_feature] = df[col]
                        break
            
            # Only keep datasets that have essential features
            if 'glucose' in standardized_df.columns and 'diabetes' in standardized_df.columns:
                standardized_df['source'] = name
                combined_data.append(standardized_df)
                logger.info(f"Added {name} dataset with {len(standardized_df)} samples")
        
        if not combined_data:
            raise ValueError("No datasets could be standardized with common features!")
        
        # Combine all datasets
        final_df = pd.concat(combined_data, ignore_index=True)
        
        # Clean and preprocess the combined dataset
        final_df = self._clean_combined_dataset(final_df)
        
        return final_df
    
    def _clean_combined_dataset(self, df: pd.DataFrame) -> pd.DataFrame:
        """Clean the combined dataset."""
        # Remove duplicates
        df = df.drop_duplicates()
        
        # Handle missing values
        numeric_columns = df.select_dtypes(include=[np.number]).columns
        for col in numeric_columns:
            if col != 'diabetes':
                df[col] = df[col].fillna(df[col].median())
        
        # Remove impossible values
        if 'glucose' in df.columns:
            df = df[df['glucose'] > 0]
        if 'bmi' in df.columns:
            df = df[(df['bmi'] > 10) & (df['bmi'] < 60)]
        if 'age' in df.columns:
            df = df[(df['age'] > 0) & (df['age'] < 120)]
        if 'blood_pressure' in df.columns:
            df = df[(df['blood_pressure'] > 30) & (df['blood_pressure'] < 250)]
        
        # Ensure diabetes is binary
        if 'diabetes' in df.columns:
            df['diabetes'] = (df['diabetes'] > 0).astype(int)
        
        logger.info(f"Final cleaned dataset shape: {df.shape}")
        logger.info(f"Diabetes distribution: {df['diabetes'].value_counts().to_dict()}")
        
        return df

if __name__ == "__main__":
    loader = DiabetesDataLoader()
    
    # Download datasets
    downloaded = loader.download_datasets()
    print(f"Downloaded {len(downloaded)} datasets")
    
    # Load and combine datasets
    train_df, test_df = loader.load_and_combine_datasets()
    
    # Save the processed datasets
    train_df.to_csv(os.path.join(loader.data_dir, 'train_data.csv'), index=False)
    test_df.to_csv(os.path.join(loader.data_dir, 'test_data.csv'), index=False)
    
    print("Data loading and preprocessing completed!")
