from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
import os

from models.caption_model import generate_caption
from models.yolo_distance import detect_object_and_distance
from utils.tts import text_to_speech
from utils.image_utils import save_uploaded_file
from utils.alert_logic import generate_alert

app = Flask(__name__)
CORS(app)

@app.route("/analyze", methods=["POST"])
def analyze_image():
    if "image" not in request.files:
        return jsonify({"error": "No image uploaded"}), 400

    file = request.files["image"]
    path = save_uploaded_file(file)

    # 1️⃣ Sinh caption
    caption = generate_caption(path)

    # 2️⃣ Nhận dạng vật thể & khoảng cách
    detection = detect_object_and_distance(path)
    obj = detection["object"]
    dist = detection["distance"]

    # 3️⃣ Sinh cảnh báo ngữ cảnh
    alert_info = generate_alert(caption, obj, dist)

    # 4️⃣ Sinh giọng nói
    audio_path = os.path.join("static", "alert.mp3")
    text_to_speech(alert_info["tts_text"], audio_path)

    # 5️⃣ Trả kết quả về frontend
    return jsonify({
        "caption": caption,
        "object": obj,
        "distance": dist,
        "alert": alert_info["alert_text"],
        "danger_level": alert_info["danger_level"],
        "audio_url": f"/static/alert.mp3"
    })

@app.route("/static/<path:filename>")
def serve_audio(filename):
    return send_from_directory("static", filename)

if __name__ == "__main__":
    os.makedirs("uploads", exist_ok=True)
    os.makedirs("static", exist_ok=True)
    app.run(host="127.0.0.1", port=8000, debug=False, threaded=True)
