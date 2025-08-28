from flask import Flask, render_template, request
import cv2
import os
import uuid

app = Flask(__name__)

# Create uploads folder if not exist
UPLOAD_FOLDER = 'static/uploads'
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

# Image to sketch conversion
def convert_to_sketch(img_path):
    img = cv2.imread(img_path)

    if img is None:
        return None  # Handle this in route

    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    inv = 255 - gray
    blur = cv2.GaussianBlur(inv, (21, 21), 0)
    inv_blur = 255 - blur
    sketch = cv2.divide(gray, inv_blur, scale=256.0)

    sketch_filename = 'sketch_' + os.path.basename(img_path)
    sketch_path = os.path.join(UPLOAD_FOLDER, sketch_filename)
    cv2.imwrite(sketch_path, sketch)
    return sketch_path

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/capture', methods=['POST'])
def capture():
    cam = cv2.VideoCapture(-1)

    if not cam.isOpened():
        return "❌ Error: Webcam not accessible."

    ret, frame = cam.read()
    cam.release()

    if not ret:
        return "❌ Error: Failed to capture image from webcam."

    filename = f"{uuid.uuid4().hex}.jpg"
    filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)

    cv2.imwrite(filepath, frame)

    # Convert to sketch
    sketch_path = convert_to_sketch(filepath)

    if sketch_path is None:
        return "❌ Error: Failed to read saved image for sketching."

    return render_template('result.html', sketch_path=sketch_path)

if __name__ == '__main__':
    app.run(debug=True)