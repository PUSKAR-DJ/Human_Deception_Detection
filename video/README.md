# Video Emotion Detection - Lie Detection

This module uses facial expression analysis for deception detection. It processes video input through a TensorFlow model (`emotion_model.h5`) to detect emotional states in real-time.

## Key Capabilities

- **Real-Time Facial Analysis**: Detects faces and analyzes facial expressions
- **Emotion Classification**: Uses a pre-trained model to classify emotions
- **Deception Indicators**: Derived from emotional states and micro-expressions
- **Server Integration**: Can transmit results to a central server

> [!NOTE]
> **This module does NOT record or save video.** Frames are processed in memory and discarded.

## Infrastructure

- **Language**: Python 3.11.9
- **ML Framework**: TensorFlow / Keras
- **Computer Vision**: OpenCV
- **Data Processing**: NumPy, Pandas

---

## Setup Guide (Windows)

### Step 1: Install Python 3.11.9

If you don't have Python 3.11.9:

1. Download from [python.org](https://www.python.org/ftp/python/3.11.9/python-3.11.9-amd64.exe)
2. Run the installer
3. Check "Add Python to PATH"
4. Click "Install Now"

Verify:
```powershell
py -3.11 --version
```
Output: `Python 3.11.9`

---

### Step 2: Create Virtual Environment

Open PowerShell in `D:\GIT\Human_Deception_Detection\video`:

```powershell
py -3.11 -m venv lie_detection
```

This creates a venv named `lie_detection` with Python 3.11.9.

---

### Step 3: Activate the Virtual Environment

```powershell
# PowerShell
.\lie_detection\Scripts\Activate.ps1

# CMD
lie_detection\Scripts\activate.bat
```

You'll see `(.venv)` or `(lie_detection)` in your prompt when active.

---

### Step 4: Install Dependencies

The notebook will auto-install dependencies when you run the first cell. But you can install manually:

```powershell
pip install --only-binary=:all: opencv-python numpy pandas tensorflow requests
```

---

### Step 5: Add Kernel to Jupyter

With the venv activated:

```powershell
pip install ipykernel
python -m ipykernel install --name=lie_detection --display-name="lie_detection"
```

This adds a kernel named "lie_detection" to Jupyter.

---

### Step 6: Run the Notebook

1. Open Jupyter:
   ```powershell
   jupyter notebook
   ```

2. Open `emotion_detection.ipynb`

3. In the notebook toolbar, click **Kernel** → **Change kernel** → **lie_detection**

4. Run the cells (Cell → Run All, or Shift+Enter each cell)

---

## Quick Commands Reference

```powershell
# Create venv
py -3.11 -m venv lie_detection

# Activate (PowerShell)
.\lie_detection\Scripts\Activate.ps1

# Activate (CMD)
lie_detection\Scripts\activate.bat

# Install dependencies
pip install --only-binary=:all: opencv-python numpy pandas tensorflow requests

# Add Jupyter kernel
pip install ipykernel
python -m ipykernel install --name=lie_detection --display-name="lie_detection"

# Run Jupyter
jupyter notebook

# Deactivate
deactivate
```

---

## Files

```
video/
├── lie_detection/           # Python 3.11.9 venv
├── emotion_detection.ipynb   # Main notebook
├── emotion_model.h5         # Pre-trained TensorFlow model
└── README.md                 # This file
```

---

## Troubleshooting

### "Kernel not showing in Jupyter"

- Make sure you installed ipykernel: `pip install ipykernel`
- Restart Jupyter after installing the kernel

### TensorFlow not loading

- Ensure venv is activated
- Use `--only-binary=:all:` to avoid compilation issues

### Webcam not working

- Check Windows camera permissions
- Close other apps using the camera

### Model not loading

- Ensure `emotion_model.h5` is in the same folder as the notebook