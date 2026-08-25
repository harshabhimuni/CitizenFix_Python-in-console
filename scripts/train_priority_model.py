import sys
import os

# Add root directory to sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app.ai.priority_predict import train_and_save_priority_model

if __name__ == '__main__':
    print("[+] Training Scikit-Learn Priority Prediction Model for CitizenFix...")
    model = train_and_save_priority_model()
    print("[+] Priority prediction model successfully trained & saved!")
