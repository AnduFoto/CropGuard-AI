import os
import sys
import json
import numpy as np
import tensorflow as tf
from tensorflow.keras.applications.efficientnet_v2 import preprocess_input
from tensorflow.keras.applications import MobileNetV2
from tensorflow.keras.applications.mobilenet_v2 import (
    preprocess_input as mobilenet_preprocess,
    decode_predictions,
)

# ============================================================
# CONFIGURATION
# ============================================================
BASE_DIR   = os.path.dirname(os.path.abspath(__file__))
SAVE_DIR   = os.path.join(BASE_DIR, "saved_models")

MODEL_PATH = os.path.join(SAVE_DIR, "crop_disease_model_final.keras")
META_PATH  = os.path.join(SAVE_DIR, "model_metadata.json")

IMG_SIZE             = 224
CONFIDENCE_THRESHOLD = 45    # minimum % to accept prediction
PLANT_THRESHOLD      = 0.08  # minimum ImageNet plant confidence

# ============================================================
# LOAD DISEASE MODEL
# ============================================================
if not os.path.exists(MODEL_PATH):
    raise FileNotFoundError(f"❌ Model not found: {MODEL_PATH}")

print("🌿 Loading CropGuard AI disease model...")
disease_model = tf.keras.models.load_model(MODEL_PATH)
print("✅ Disease model loaded")

# ============================================================
# LOAD METADATA
# ============================================================
if not os.path.exists(META_PATH):
    raise FileNotFoundError(f"❌ Metadata not found: {META_PATH}")

with open(META_PATH, "r") as f:
    metadata = json.load(f)

CLASS_NAMES     = metadata["class_names"]
DISPLAY_NAMES   = metadata["display_names"]
HEALTHY_CLASSES = set(metadata["healthy_classes"])
NUM_CLASSES     = metadata["num_classes"]

print(f"✅ Classes     : {NUM_CLASSES}")
print(f"✅ Accuracy    : {metadata['test_accuracy']}%")
print(f"✅ Top-3 Acc   : {metadata['test_top3_accuracy']}%")
print(f"✅ Trained at  : {metadata['trained_at']}")

# ============================================================
# LOAD IMAGENET VALIDATION MODEL (MobileNetV2)
# Used to check if image contains a plant/leaf
# ============================================================
print("\n🔍 Loading image validation model (MobileNetV2)...")
validation_model = MobileNetV2(weights="imagenet")
print("✅ Validation model loaded\n")

# Supported crops list
SUPPORTED_CROPS = [
    "Apple", "Blueberry", "Cherry", "Corn (Maize)", "Grape",
    "Orange", "Peach", "Bell Pepper", "Potato", "Raspberry",
    "Soybean", "Squash", "Strawberry", "Tomato",
]

# Plant-related ImageNet keywords
PLANT_KEYWORDS = [
    "leaf", "plant", "tree", "flower", "fruit", "vegetable",
    "herb", "shrub", "crop", "corn", "tomato", "potato",
    "apple", "orange", "grape", "strawberry", "cabbage",
    "broccoli", "cauliflower", "cucumber", "pepper", "squash",
    "zucchini", "pumpkin", "mushroom", "moss", "algae",
    "fern", "grass", "weed", "bush", "blossom", "petal",
    "fig", "lemon", "lime", "banana", "mango", "pineapple",
    "artichoke", "beet", "spinach", "lettuce", "kale",
]

# ============================================================
# LAYER 1 — IMAGENET PLANT VALIDATION
# ============================================================
def validate_image_is_plant(image_path: str) -> tuple:
    """
    Use MobileNetV2 (ImageNet) to check if image contains a plant/leaf.
    Returns: (is_plant: bool, detected_label: str)
    """
    img       = tf.keras.utils.load_img(image_path, target_size=(224, 224))
    img_array = tf.keras.utils.img_to_array(img)
    img_array = mobilenet_preprocess(img_array)
    img_array = np.expand_dims(img_array, axis=0)

    preds   = validation_model.predict(img_array, verbose=0)
    decoded = decode_predictions(preds, top=5)[0]

    top_label = decoded[0][1].lower().replace("_", " ")
    top_conf  = float(decoded[0][2])

    # Check if any top-5 prediction is plant-related
    for _, label, conf in decoded:
        label_lower = label.lower().replace("_", " ")
        if any(kw in label_lower for kw in PLANT_KEYWORDS):
            if conf >= PLANT_THRESHOLD:
                return True, label_lower

    return False, f"{top_label} ({top_conf*100:.1f}%)"


# ============================================================
# LAYER 2 — DISEASE MODEL PREDICTION
# ============================================================
def run_disease_model(image_path: str) -> tuple:
    """
    Run the crop disease model on an image.
    Returns: (probs: np.array, best_idx: int, best_conf: float)
    """
    img       = tf.keras.utils.load_img(image_path, target_size=(IMG_SIZE, IMG_SIZE))
    img_array = tf.keras.utils.img_to_array(img)
    img_array = preprocess_input(img_array)      # EfficientNetV2 preprocessing
    img_array = np.expand_dims(img_array, axis=0)

    probs     = disease_model.predict(img_array, verbose=0)[0]
    best_idx  = int(np.argmax(probs))
    best_conf = float(probs[best_idx]) * 100

    return probs, best_idx, best_conf


# ============================================================
# MAIN PREDICT FUNCTION
# ============================================================
def predict_disease(image_path: str, top_k: int = 3) -> dict:
    """
    Full CropGuard AI prediction pipeline with 2-layer validation.

    Args:
        image_path : path to the image file
        top_k      : number of top predictions to return (default 3)

    Returns:
        dict with full prediction + solution OR agent rejection message
    """

    # ── Validate file exists ────────────────────────────────
    if not os.path.exists(image_path):
        return {
            "is_valid_crop_image" : False,
            "agent_message"       : f"❌ Image file not found: {image_path}",
            "error"               : "File not found",
        }

    # ── LAYER 1: Plant/leaf validation ──────────────────────
    print("🔍 Layer 1: Validating image is a plant/leaf...")
    is_plant, detected_label = validate_image_is_plant(image_path)

    if not is_plant:
        supported = "\n".join([f"  • {c}" for c in SUPPORTED_CROPS])
        return {
            "is_valid_crop_image" : False,
            "agent_message"       : (
                f"🌿 Hello! I am CropGuard AI — a crop disease detection agent.\n\n"
                f"The image you uploaded appears to be '{detected_label}', not a crop leaf.\n\n"
                f"I can only analyze leaf images from these supported crops:\n{supported}\n\n"
                f"Please upload a clear photo of a crop leaf and I will identify "
                f"any disease and provide treatment advice."
            ),
            "detected_as"         : detected_label,
        }

    print(f"✅ Layer 1 passed — detected plant: {detected_label}")

    # ── LAYER 2: Disease model ──────────────────────────────
    print("🔍 Layer 2: Running disease detection model...")
    probs, best_idx, best_conf = run_disease_model(image_path)

    # Confidence too low
    if best_conf < CONFIDENCE_THRESHOLD:
        return {
            "is_valid_crop_image" : False,
            "agent_message"       : (
                f"🌿 I am CropGuard AI.\n\n"
                f"I detected a plant but I'm not confident enough ({best_conf:.1f}%) "
                f"to identify it as one of my 14 supported crop leaves.\n\n"
                f"Please upload a clearer, closer photo of a single crop leaf — "
                f"make sure the leaf fills most of the image."
            ),
            "detected_as"         : detected_label,
        }

    print(f"✅ Layer 2 passed — confidence: {best_conf:.1f}%")

    # ── LAYER 3: Build full result ───────────────────────────
    best_class   = CLASS_NAMES[best_idx]
    display_name = DISPLAY_NAMES[best_class]
    confidence   = round(best_conf, 2)
    is_healthy   = best_class in HEALTHY_CLASSES
    crop         = best_class.split("___")[0].replace("_", " ").replace(",", "").strip()

    # Top-K predictions
    top_indices = np.argsort(probs)[::-1][:top_k]
    top_predictions = [
        {
            "rank"       : i + 1,
            "class_key"  : CLASS_NAMES[idx],
            "disease"    : DISPLAY_NAMES[CLASS_NAMES[idx]],
            "confidence" : round(float(probs[idx]) * 100, 2),
        }
        for i, idx in enumerate(top_indices)
    ]

    return {
        "is_valid_crop_image" : True,
        "agent_message"       : (
            f"✅ Analysis complete! I detected a {crop} leaf with {confidence}% confidence."
            if not is_healthy else
            f"✅ Great news! Your {crop} plant looks healthy!"
        ),

        # Core prediction
        "crop"            : crop,
        "class_key"       : best_class,
        "display_name"    : display_name,
        "confidence"      : confidence,
        "is_healthy"      : is_healthy,
        "status"          : "Healthy ✅" if is_healthy else "Disease Detected ⚠️",

        # Top-K predictions
        "top_predictions" : top_predictions,
    }


# ============================================================
# CLI — python predictor.py path/to/image.jpg
# ============================================================
if __name__ == "__main__":

    if len(sys.argv) < 2:
        print("\nUsage  : python predictor.py path/to/image.jpg")
        print("Example: python predictor.py tomato_leaf.jpg\n")
        sys.exit(1)

    image_path = sys.argv[1]

    print(f"\n{'='*60}")
    print(f"  🌿 CropGuard AI — Analyzing Image")
    print(f"  Image : {image_path}")
    print(f"{'='*60}\n")

    result = predict_disease(image_path, top_k=3)

    print(f"\n{'='*60}")

    if not result["is_valid_crop_image"]:
        print("\n  ⚠️  Rejection Message:\n")
        print(f"  {result['agent_message']}")
    else:
        print(f"\n  {result['status']}")
        print(f"\n  Crop       : {result['crop']}")
        print(f"  Disease    : {result['display_name']}")
        print(f"  Confidence : {result['confidence']}%")
        print(f"\n  Top {len(result['top_predictions'])} Predictions:")
        for p in result["top_predictions"]:
            bar = "█" * int(p["confidence"] / 4)
            print(f"  {p['rank']}. {p['disease']:<45} {p['confidence']:>6.2f}%  {bar}")

    print(f"\n{'='*60}\n")