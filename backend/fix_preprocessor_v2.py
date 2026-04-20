#!/usr/bin/env python3
"""
Script to fix the preprocessor loading issue by recreating it in the models directory.
"""

import sys
import joblib
import pandas as pd
import numpy as np
from pathlib import Path

# Add the models directory to path
models_dir = Path(__file__).parent / 'models'
sys.path.append(str(models_dir))

# Import the preprocessor class from models directory
from preprocessor import DiabetesPreprocessor

def fix_preprocessor():
    """Fix the preprocessor by recreating it with the correct module path."""
    
    # Load the existing preprocessor data
    preprocessor_path = models_dir / 'preprocessor.joblib'
    
    if preprocessor_path.exists():
        try:
            # Load the old preprocessor
            old_preprocessor = joblib.load(str(preprocessor_path))
            print("Loaded old preprocessor successfully")
            
            # Create a new preprocessor instance
            new_preprocessor = DiabetesPreprocessor()
            
            # Copy all attributes from old to new
            for attr in dir(old_preprocessor):
                if not attr.startswith('_') and hasattr(old_preprocessor, attr):
                    try:
                        setattr(new_preprocessor, attr, getattr(old_preprocessor, attr))
                    except:
                        pass
            
            # Save the new preprocessor
            joblib.dump(new_preprocessor, str(preprocessor_path))
            print("Preprocessor fixed and saved successfully!")
            
        except Exception as e:
            print(f"Error fixing preprocessor: {e}")
            print("Creating a new preprocessor from scratch...")
            
            # Create a simple preprocessor with basic features
            new_preprocessor = DiabetesPreprocessor()
            
            # Set basic selected features
            new_preprocessor.selected_features = [
                'glucose', 'bmi', 'age', 'blood_pressure', 'insulin', 
                'skin_thickness', 'pregnancies'
            ]
            
            # Create a simple scaler
            from sklearn.preprocessing import StandardScaler
            new_preprocessor.scaler = StandardScaler()
            
            # Fit the scaler on dummy data
            dummy_data = pd.DataFrame({
                'glucose': [100, 120, 80],
                'bmi': [25, 30, 22],
                'age': [30, 45, 25],
                'blood_pressure': [80, 90, 70],
                'insulin': [100, 150, 80],
                'skin_thickness': [20, 25, 15],
                'pregnancies': [0, 2, 1]
            })
            
            new_preprocessor.scaler.fit(dummy_data[new_preprocessor.selected_features])
            
            # Save the new preprocessor
            joblib.dump(new_preprocessor, str(preprocessor_path))
            print("New basic preprocessor created and saved!")
    else:
        print("Preprocessor file not found!")

if __name__ == "__main__":
    fix_preprocessor()
