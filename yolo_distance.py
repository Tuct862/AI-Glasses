from ultralytics import YOLO
import cv2
import numpy as np

# Load YOLO model
model = YOLO("yolov8n.pt")

# Thông số cơ bản
FOCAL_LENGTH = 615  # có thể tinh chỉnh bằng thực nghiệm
# Kích thước trung bình thực tế (mét)
KNOWN_WIDTHS = {
    "person": 0.5,
    "car": 1.8,
    "chair": 0.45,
    "bottle": 0.08,
    "cup": 0.07,
    "dog": 0.5,
    "cat": 0.25
}


def detect_object_and_distance(image_path):
    """
    Nhận diện vật thể và ước lượng khoảng cách từ camera tới vật thể.
    Dựa trên YOLOv8n và công thức F = (W * f) / w
    """
    img = cv2.imread(image_path)
    if img is None:
        return {"object": "Unknown", "distance": "N/A", "error": "Cannot read image"}

    # Dò vật thể
    results = model(img, verbose=False, device="cpu")
    boxes = results[0].boxes.xywh.cpu().numpy()
    labels = results[0].boxes.cls.cpu().numpy()

    # Không phát hiện thấy gì
    if len(boxes) == 0:
        return {"object": "Unknown", "distance": "N/A", "error": "No object detected"}

    # Chọn vật thể lớn nhất (gần nhất)
    largest_idx = np.argmax(boxes[:, 2] * boxes[:, 3])
    box = boxes[largest_idx]
    object_name = model.names[int(labels[largest_idx])]
    perceived_width = box[2]  # chiều rộng bounding box

    # Xác định kích thước vật thể thực tế (nếu biết)
    KNOWN_WIDTH = KNOWN_WIDTHS.get(object_name.lower(), 0.5)

    # Ước lượng khoảng cách
    distance = (KNOWN_WIDTH * FOCAL_LENGTH) / perceived_width

    return {
        "object": object_name,
        "distance": round(float(distance), 2),
        "width_px": perceived_width,
        "known_width_m": KNOWN_WIDTH
    }
