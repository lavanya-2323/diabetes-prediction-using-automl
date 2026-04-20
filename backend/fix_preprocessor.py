#!/usr/bin/env python3
"""
Script to retrain and save the preprocessor properly.
"""

import sys
from pathlib import Path
import pandas as pd
import numpy as np

# Add src to path
sys.path.append(str(Path(__file__).parent / 'src'))

from preprocessor import DiabetesPreprocessor
from data_loader import DiabetesDataLoader

def main():
    print("Retraining preprocessor...")
    
    # Load data
    loader = DiabetesDataLoader()
    try:
        train_df, test_df = loader.load_and_combine_datasets()
        print(f"Data loaded successfully. Train shape: {train_df.shape}")
    except Exception as e:
        print(f"Error loading data: {e}")
        # Create dummy data for testing
        print("Creating dummy data...")
        train_df = pd.DataFrame({
            'glucose': np.random.normal(100, 30, 1000),
            'bmi': np.random.normal(25, 5, 1000),
            'age': np.random.randint(18, 80, 1000),
            'blood_pressure': np.random.normal(80, 15, 1000),
            'insulin': np.random.normal(100, 50, 1000),
            'skin_thickness': np.random.normal(20, 10, 1000),
            'pregnancies': np.random.randint(0, 10, 1000),
            'diabetes': np.random.randint(0, 2, 1000)
        })
        test_df = train_df.sample(200)
    
    # Initialize and fit preprocessor
    preprocessor = DiabetesPreprocessor()
    try:
        X_train, y_train = preprocessor.preprocess_data(train_df, is_training=True)
        print(f"Preprocessor fitted successfully. Final shape: {X_train.shape}")
        print(f"Selected features: {preprocessor.selected_features}")
        
        # Save preprocessor
        models_dir = Path(__file__).parent / 'models'
        models_dir.mkdir(exist_ok=True)
        preprocessor.save_preprocessor(str(models_dir / 'preprocessor.joblib'))
        print("Preprocessor saved successfully!")
        
    except Exception as e:
        print(f"Error fitting preprocessor: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()
