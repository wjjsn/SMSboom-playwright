py -3.11 -m venv .\.venv
.\.venv\Scripts\activate

python -m pip install --upgrade pip setuptools wheel
# pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu121
# pip install ultralytics

# pip install opencv-python pillow matplotlib tqdm numpy scipy
pip install -r requirements.txt