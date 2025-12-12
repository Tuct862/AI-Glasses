from transformers import VisionEncoderDecoderModel, ViTImageProcessor, AutoTokenizer
import torch
from PIL import Image

device = torch.device("cuda" if torch.cuda.is_available() else "cpu")

print("🔁 Loading Caption Model...")
model = VisionEncoderDecoderModel.from_pretrained(test/img_captionv3/model_weights.h5)
feature_extractor = ViTImageProcessor.from_pretrained(test/img_captionv3/model_weights.h5)
tokenizer = AutoTokenizer.from_pretrained(test/img_captionv3/model_weights.h5)
model.to(device)
print("✅ Caption model ready!")

def generate_caption(image_path):
    image = Image.open(image_path)
    if image.mode != "RGB":
        image = image.convert("RGB")
    pixel_values = feature_extractor(images=image, return_tensors="pt").pixel_values.to(device)
    output_ids = model.generate(pixel_values, max_length=20, num_beams=4)
    preds = tokenizer.batch_decode(output_ids, skip_special_tokens=True)
    return preds[0].strip()

