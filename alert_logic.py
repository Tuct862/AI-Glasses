def generate_alert(caption, obj, dist):
    try:
        dist = float(dist)
    except (ValueError, TypeError):
        dist = 9999 

    caption_lower = caption.lower()
    alert_text = ""
    danger_level = "low"

    if dist < 0.5:
        alert_text = f"Warning! The {obj} is very close to you!"
        danger_level = "high"
    elif dist < 1.5:
        alert_text = f"Attention! The {obj} is about {dist:.1f} meters away."
        danger_level = "medium"
    elif "car" in caption_lower or "vehicle" in caption_lower:
        alert_text = "Caution! There is a car ahead of you!"
        danger_level = "medium"
    elif "person" in caption_lower or "people" in caption_lower:
        alert_text = "There is a person ahead of you."
    elif "road" in caption_lower or "street" in caption_lower:
        alert_text = "The road ahead is clear and safe to move."
    elif "chair" in caption_lower or "table" in caption_lower:
        alert_text = "Be careful! There is a low obstacle ahead."
        danger_level = "medium"
    else:
        alert_text = f"There is a {obj} ahead, about {dist:.1f} meters away."

    tts_text = f"{alert_text} From what I can see, {caption}."
    return {"alert_text": alert_text, "danger_level": danger_level, "tts_text": tts_text}
def generate_alert(caption, obj, dist):
    """
    Sinh cảnh báo dựa trên caption, vật thể và khoảng cách ước lượng.
    - caption: mô tả tổng quan (string)
    - obj: tên vật thể (string)
    - dist: khoảng cách (float hoặc string)
    """
    # --- Chuẩn hoá khoảng cách ---
    try:
        dist = float(dist)
    except (ValueError, TypeError):
        dist = 99.0  # nếu không đọc được khoảng cách

    caption_lower = caption.lower()
    alert_text = ""
    danger_level = "low"

    # --- Phân loại cảnh báo theo khoảng cách ---
    if dist < 0.5:
        alert_text = f"🚨 Warning! The {obj} is very close to you!"
        danger_level = "high"
    elif dist < 1.5:
        alert_text = f"⚠️ Attention! The {obj} is about {dist:.1f} meters away."
        danger_level = "medium"

    # --- Phân loại bổ sung dựa trên caption ---
    elif "car" in caption_lower or "vehicle" in caption_lower:
        alert_text = "🚗 Caution! There is a car ahead of you."
        danger_level = "medium"
    elif "person" in caption_lower or "people" in caption_lower:
        alert_text = "🚶 There is a person ahead of you."
    elif "road" in caption_lower or "street" in caption_lower:
        alert_text = "🛣️ The road ahead is clear and safe to move."
    elif "chair" in caption_lower or "table" in caption_lower:
        alert_text = "🪑 Be careful! There is a low obstacle ahead."
        danger_level = "medium"
    else:
        # Trường hợp chung
        alert_text = f"There is a {obj} ahead, approximately {dist:.1f} meters away."

    # --- Text cho Text-to-Speech ---
    if dist < 99:
        tts_text = f"{alert_text} From what I can see, {caption}."
    else:
        tts_text = f"I cannot estimate the distance. From what I can see, {caption}."

    return {
        "alert_text": alert_text,
        "danger_level": danger_level,
        "tts_text": tts_text
    }
