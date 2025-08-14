#test 5
import tensorflow as tf
import pytesseract
from PIL import Image
import fitz  
import io
import sys
import os
import re
from fuzzywuzzy import fuzz
from spacy import load as load_spacy 
import numpy as np


nlp = load_spacy("en_core_web_sm")

# ------------ BANK NAME PATTERNS ------------ #
BANK_NAME_PATTERNS = [
    r"\b([a-z0-9&.,'\s]{2,100}?)\s+(bank|banking corporation|national association|trust|federal credit union|credit union|n\.a\.|plc|corp(?:oration)?)\b",
    r"\b(bank of\s+[a-z\s]{2,50})\b",
    r"\b([a-z\s]{2,50})\s+financial\b",
    r"\b([a-z\s]{2,50})\s+capital\b",
    r"\b([a-z\s]{2,50})\s+savings\b"
]

def load_teachable_model(model_path="keras_model.h5", labels_path="labels.txt"):
    model = tf.keras.models.load_model(model_path)
    with open(labels_path, "r") as f:
        labels = [line.strip() for line in f.readlines()]
    return model, labels

def classify_bank_logo(pil_img, model, labels, threshold=0.80):
    img = pil_img.resize((224, 224)).convert("RGB")
    img_array = np.expand_dims(np.array(img) / 255.0, axis=0)
    prediction = model.predict(img_array)[0]
    best_idx = np.argmax(prediction)
    confidence = prediction[best_idx]
    if confidence >= threshold:
        return labels[best_idx], confidence
    return None, None

# ------------ PREPROCESS IMAGE ---------- #
def preprocess_image(img):
    return img.convert("L") 

# ------------ OCR FROM IMAGE ------------ #
def extract_text_from_image(img):
    config = "--psm 6 -c tessedit_char_whitelist=ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789"
    return pytesseract.image_to_string(img, config=config).lower()

# ------------ TEXT FROM PDF ------------ #
def extract_text_from_pdf(pdf_path):
    doc = fitz.open(pdf_path)
    text = ""
    for page in doc:
        text += page.get_text().lower()
    return text

# ------------ IMAGES FROM PDF ------------ #
def extract_images_from_pdf(pdf_path):
    doc = fitz.open(pdf_path)
    images = []
    for page in doc:
        for img_index, img in enumerate(page.get_images(full=True)):
            base_image = doc.extract_image(img[0])
            img_bytes = base_image["image"]
            image = Image.open(io.BytesIO(img_bytes))
            images.append(image)
    return images

# ------------ SUPPORT FUNCTION ------------------- #

def extract_potential_acronyms(text):
    return set(re.findall(r"\b[a-z]{2,5}\b", text.lower()))

# ------------ EXTRACT CLEAN BANK NAMES ------------ #

def extract_bank_names(text):
    potential_names = set()
    if "chase bank" in text.lower():
        print("Chase Bank detected explicitly!")
    # Named Entity Recognition using spaCy
    doc = nlp(text)
    for ent in doc.ents:
        if ent.label_ == "ORG":
            name = ent.text.strip()
            # Accept only if it contains relevant keywords
            if any(word in name.lower() for word in ["bank", "credit union", "corporation", "association", "trust"]):
                if 5 < len(name) < 100:
                    potential_names.add(name.lower())

    # Fuzzy deduplication and final clean-up
    cleaned = []
    for name in potential_names:
        if not any(fuzz.ratio(name, existing) > 90 for existing in cleaned):
            cleaned.append(name)
    print(f"Potential bank names found: {cleaned}")
    return sorted([name.title() for name in cleaned])


# ------------ MAIN FUNCTION ------------ #
def validate_bank_logo(file_path, top_match_only=False):
    if not os.path.exists(file_path):
        print("❌ File does not exist.")
        return

    full_text = ""
    images = []

    if file_path.endswith(".pdf"):
        print("📄 Extracting text and images from PDF...")
        full_text += extract_text_from_pdf(file_path)
        images = extract_images_from_pdf(file_path)
    else:
        try:
            images = [Image.open(file_path)]
            print("🖼️ Loaded image.")
        except Exception as e:
            print(f"❌ Error loading image: {e}")
            return

    # --- Run OCR on images to extract text --- #
    for i, img in enumerate(images):
        print(f"🔍 Running OCR on image {i + 1}...")
        full_text += "\n" + extract_text_from_image(img)

    # --- Extract bank names from text --- #
    detected_names = extract_bank_names(full_text)

    # --- Run visual classification using teachable machine --- #
    try:
        model, labels = load_teachable_model()
        for i, img in enumerate(images):
            print(f"🖼️ Running visual logo classifier on image {i + 1}...")
            name, conf = classify_bank_logo(img, model, labels)
            if name:
                print(f"🔍 Visual Match: {name} ({conf:.2%})")
                detected_names.append(name)
                break  # stop after first confident match
    except Exception as e:
        print(f"⚠️ Could not run logo classifier: {e}")

    # --- Deduplicate --- #
    final_names = []
    for name in detected_names:
        if not any(fuzz.ratio(name, existing) > 90 for existing in final_names):
            final_names.append(name)

    # --- Output --- #
    if final_names:
        if top_match_only:
            print("✅ Detected Bank Name:")
            print(f" - {final_names[0].title()}")
        else:
            print("✅ Detected Bank Name(s):")
            for name in final_names:
                print(f" - {name.title()}")
    else:
        print("❗No bank name detected.")

# ------------ ENTRY POINT ------------ #
if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python bank_logo_validator.py <path_to_pdf_or_image> [--top]")
    else:
        file_path = sys.argv[1]
        top_only = "--top" in sys.argv
        validate_bank_logo(file_path, top_match_only=top_only)

