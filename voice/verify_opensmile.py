import opensmile
import numpy as np

def test_opensmile():
    try:
        # Initialize smile with a standard config
        smile = opensmile.Smile(
            feature_set=opensmile.FeatureSet.eGeMAPSv02,
            feature_level=opensmile.FeatureLevel.Functionals,
        )
        print("OpenSMILE initialized successfully.")
        
        # Create a dummy signal: 1 second of random noise at 16kHz
        # standard opensmile expects float32 array or file
        signal = np.random.random(16000).astype(np.float32)
        
        # Process
        result = smile.process_signal(signal, 16000)
        print(f"Feature extraction successful. Output shape: {result.shape}")
        print("Columns:", result.columns)
        
    except Exception as e:
        print(f"OpenSMILE test failed: {e}")

if __name__ == "__main__":
    test_opensmile()
