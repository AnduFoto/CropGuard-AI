import os
import json
import numpy as np
import tempfile
from PIL import Image

from django.core.files.storage import default_storage
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status

import tensorflow as tf
from tensorflow.keras.models import load_model
from tensorflow.keras.applications.efficientnet_v2 import preprocess_input
from tensorflow.keras.applications import MobileNetV2
from tensorflow.keras.applications.mobilenet_v2 import (
    preprocess_input as mobilenet_preprocess,
    decode_predictions,
)

from .models import PredictionHistory
from .serializers import PredictionHistorySerializer

# ============================================================
# PATHS — update SAVE_DIR to where your model is saved
# ============================================================
BASE_DIR  = os.path.dirname(os.path.abspath(__file__))
SAVE_DIR  = os.path.join(BASE_DIR, "saved_models")

MODEL_PATH = os.path.join(SAVE_DIR, "crop_disease_model_final.keras")
META_PATH  = os.path.join(SAVE_DIR, "model_metadata.json")

IMG_SIZE             = 224
CONFIDENCE_THRESHOLD = 45   # minimum % to accept prediction

# ============================================================
# LOAD DISEASE MODEL
# ============================================================
if not os.path.exists(MODEL_PATH):
    raise FileNotFoundError(f"❌ Model not found: {MODEL_PATH}")

print("🌿 Loading CropGuard AI model...")
model = load_model(MODEL_PATH)
print("✅ CropGuard AI model loaded")

# ============================================================
# LOAD METADATA (class names, display names, etc.)
# ============================================================
with open(META_PATH, "r") as f:
    metadata = json.load(f)

CLASS_NAMES     = metadata["class_names"]       # 38 folder names
DISPLAY_NAMES   = metadata["display_names"]     # human readable names
HEALTHY_CLASSES = set(metadata["healthy_classes"])
NUM_CLASSES     = metadata["num_classes"]

print(f"✅ Classes loaded: {NUM_CLASSES} classes")
print(f"✅ Model accuracy: {metadata['test_accuracy']}%")

# ============================================================
# LOAD IMAGENET VALIDATION MODEL (MobileNetV2)
# Used to check if uploaded image is a plant/leaf
# ============================================================
print("🔍 Loading image validation model...")
validation_model = MobileNetV2(weights="imagenet")
print("✅ Validation model loaded")

# Plant-related keywords from ImageNet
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

SUPPORTED_CROPS = [
    "Apple", "Blueberry", "Cherry", "Corn (Maize)", "Grape",
    "Orange", "Peach", "Bell Pepper", "Potato", "Raspberry",
    "Soybean", "Squash", "Strawberry", "Tomato",
]

PLANT_DETECTION_THRESHOLD = 0.08

# ============================================================
# DISEASE SOLUTIONS DATABASE (all 38 classes)
# ============================================================
DISEASE_SOLUTIONS = {
    "Apple___Apple_scab": {
        "severity": "Moderate",
        "description": "Apple Scab is a fungal disease caused by Venturia inaequalis. It appears as olive-green to brown spots on leaves and fruit.",
        "symptoms": ["Olive-green or brown spots on leaves", "Dark scabby lesions on fruit", "Distorted or cracked fruit", "Premature leaf drop"],
        "immediate_actions": ["Remove and destroy infected leaves", "Avoid overhead irrigation", "Improve air circulation by pruning"],
        "chemical_treatment": ["Apply Captan fungicide every 7–10 days", "Use Myclobutanil or Mancozeb as alternatives", "Begin spraying at bud break"],
        "organic_treatment": ["Spray sulfur-based fungicide early", "Apply neem oil (2%) every 7 days", "Use copper-based fungicide"],
        "prevention": ["Plant scab-resistant apple varieties", "Rake and destroy fallen leaves in autumn", "Maintain proper tree spacing"],
        "fertilizer_advice": "Apply balanced NPK in spring. Avoid excess nitrogen.",
    },
    "Apple___Black_rot": {
        "severity": "High",
        "description": "Black Rot is caused by Botryosphaeria obtusa. It causes frogeye leaf spots, fruit rot, and branch cankers.",
        "symptoms": ["Small purple spots on leaves", "Black rotting lesions on fruit", "Mummified black fruit", "Reddish-brown cankers on branches"],
        "immediate_actions": ["Remove all infected fruit and mummified apples", "Prune all cankered wood", "Disinfect pruning tools"],
        "chemical_treatment": ["Apply Captan or Thiophanate-methyl", "Spray every 10–14 days from pink bud stage", "Use Ziram or Mancozeb in wet seasons"],
        "organic_treatment": ["Apply copper hydroxide spray at bud break", "Use neem oil (3%) weekly", "Bordeaux mixture as preventive"],
        "prevention": ["Remove mummified fruit each season", "Prune to improve air circulation", "Apply dormant copper sprays"],
        "fertilizer_advice": "Maintain balanced potassium. Avoid excess nitrogen.",
    },
    "Apple___Cedar_apple_rust": {
        "severity": "Moderate",
        "description": "Cedar Apple Rust is caused by Gymnosporangium juniperi-virginianae, requiring both cedar and apple trees to complete its lifecycle.",
        "symptoms": ["Bright yellow-orange spots on upper leaves", "Tube-like structures on lower leaf surface", "Orange lesions on fruit and twigs"],
        "immediate_actions": ["Remove nearby cedar trees if possible", "Pick off heavily infected leaves", "Apply fungicide immediately"],
        "chemical_treatment": ["Apply Myclobutanil fungicide — most effective", "Spray from pink bud stage through 2nd cover", "Use Propiconazole as alternative"],
        "organic_treatment": ["Sulfur-based fungicide every 7 days", "Neem oil spray as preventive"],
        "prevention": ["Plant rust-resistant apple varieties", "Remove galls from cedar trees in late winter"],
        "fertilizer_advice": "Standard balanced NPK. Healthy trees recover better from rust.",
    },
    "Apple___healthy": {
        "severity": "None",
        "description": "Your apple plant looks healthy! No disease detected.",
        "symptoms": [],
        "immediate_actions": ["Continue regular monitoring", "Maintain good orchard hygiene"],
        "chemical_treatment": [],
        "organic_treatment": [],
        "prevention": ["Inspect leaves weekly", "Maintain proper pruning", "Apply preventive dormant oil each spring"],
        "fertilizer_advice": "Apply balanced NPK (10-10-10) in early spring.",
    },
    "Blueberry___healthy": {
        "severity": "None",
        "description": "Your blueberry plant is healthy!",
        "symptoms": [],
        "immediate_actions": ["Continue regular care"],
        "chemical_treatment": [],
        "organic_treatment": [],
        "prevention": ["Maintain soil pH 4.5–5.5", "Mulch with pine bark", "Prune old canes every 3 years"],
        "fertilizer_advice": "Use acid-forming fertilizer. Apply in early spring.",
    },
    "Cherry_(including_sour)___healthy": {
        "severity": "None",
        "description": "Your cherry plant is healthy!",
        "symptoms": [],
        "immediate_actions": ["Continue regular care and monitoring"],
        "chemical_treatment": [],
        "organic_treatment": [],
        "prevention": ["Prune annually", "Avoid overhead irrigation", "Clean up fallen leaves"],
        "fertilizer_advice": "Apply nitrogen in early spring.",
    },
    "Cherry_(including_sour)___Powdery_mildew": {
        "severity": "Moderate",
        "description": "Powdery Mildew on cherry is caused by Podosphaera clandestina, producing a white powdery coating on young leaves.",
        "symptoms": ["White powdery coating on leaves", "Curling of young leaves", "Stunted shoot growth", "Rusty patches on fruit"],
        "immediate_actions": ["Remove infected shoots", "Increase air circulation", "Avoid excess nitrogen"],
        "chemical_treatment": ["Apply Myclobutanil or Trifloxystrobin", "Spray every 10–14 days", "Rotate fungicide classes"],
        "organic_treatment": ["Potassium bicarbonate spray", "Neem oil (2%) every 7 days", "Diluted milk spray weekly"],
        "prevention": ["Plant mildew-resistant varieties", "Ensure good spacing", "Prune infected shoots in winter"],
        "fertilizer_advice": "Reduce nitrogen — excess promotes susceptible growth.",
    },
    "Corn_(maize)___Cercospora_leaf_spot Gray_leaf_spot": {
        "severity": "High",
        "description": "Gray Leaf Spot is caused by Cercospora zeae-maydis, one of the most yield-limiting corn diseases worldwide.",
        "symptoms": ["Rectangular gray-tan lesions parallel to veins", "Lesions with yellow halo", "Premature leaf death from bottom upward"],
        "immediate_actions": ["Scout fields early", "Improve field drainage", "Avoid corn residue from last season"],
        "chemical_treatment": ["Apply Azoxystrobin + Propiconazole at VT/R1 stage", "Use Pyraclostrobin or Trifloxystrobin"],
        "organic_treatment": ["Copper-based fungicide spray", "Bacillus subtilis bio-fungicide"],
        "prevention": ["Plant resistant hybrids", "Rotate crops", "Till residue to reduce inoculum"],
        "fertilizer_advice": "Ensure adequate potassium. Apply balanced NPK based on soil test.",
    },
    "Corn_(maize)___Common_rust_": {
        "severity": "Moderate",
        "description": "Common Rust is caused by Puccinia sorghi, producing brick-red pustules on both leaf surfaces.",
        "symptoms": ["Brick-red oval pustules on both surfaces", "Pustules releasing powdery spores", "Yellowing around pustules"],
        "immediate_actions": ["Scout fields early", "Apply fungicide if rust appears before silking"],
        "chemical_treatment": ["Apply Azoxystrobin, Propiconazole, or Tebuconazole", "Repeat in 14 days if severe"],
        "organic_treatment": ["Sulfur dust spray", "Neem oil (3%) every 7 days"],
        "prevention": ["Plant rust-resistant hybrids", "Early planting", "Monitor during cool wet conditions"],
        "fertilizer_advice": "Phosphorus and potassium improve immunity against rust.",
    },
    "Corn_(maize)___healthy": {
        "severity": "None",
        "description": "Your corn plant is healthy!",
        "symptoms": [],
        "immediate_actions": ["Continue regular field scouting"],
        "chemical_treatment": [],
        "organic_treatment": [],
        "prevention": ["Rotate crops annually", "Use certified seeds", "Scout fields every 7 days"],
        "fertilizer_advice": "Apply nitrogen in split doses: 30% at planting, 70% at V6 stage.",
    },
    "Corn_(maize)___Northern_Leaf_Blight": {
        "severity": "High",
        "description": "Northern Leaf Blight caused by Exserohilum turcicum can cause 30–50% yield loss in severe infections.",
        "symptoms": ["Long cigar-shaped gray-green lesions", "Lesions running parallel to leaf veins", "Lesions first appear on lower leaves"],
        "immediate_actions": ["Apply fungicide when lesions appear below ear leaf", "Avoid overhead irrigation"],
        "chemical_treatment": ["Apply Propiconazole, Azoxystrobin, or Pyraclostrobin", "Spray at VT stage", "Repeat every 14 days if severe"],
        "organic_treatment": ["Copper-based fungicide", "Bacillus subtilis bio-fungicide"],
        "prevention": ["Plant NLB-resistant hybrids", "Crop rotation", "Deep plow to bury infected residue"],
        "fertilizer_advice": "Balanced NPK. Adequate potassium strengthens cell walls.",
    },
    "Grape___Black_rot": {
        "severity": "High",
        "description": "Grape Black Rot caused by Guignardia bidwellii can destroy 80% of a crop in a wet season.",
        "symptoms": ["Small brown spots with dark border on leaves", "Black shriveled mummified berries", "Brown lesions on shoots"],
        "immediate_actions": ["Remove all mummified berries immediately", "Prune and destroy infected shoots", "Apply fungicide"],
        "chemical_treatment": ["Apply Mancozeb or Myclobutanil from bud break", "Spray every 7–10 days in wet weather"],
        "organic_treatment": ["Bordeaux mixture spray", "Neem oil every 7 days"],
        "prevention": ["Remove mummified fruit at end of season", "Prune for maximum air circulation", "Apply preventive fungicide"],
        "fertilizer_advice": "Avoid over-fertilization with nitrogen. Potassium improves berry skin strength.",
    },
    "Grape___Esca_(Black_Measles)": {
        "severity": "High",
        "description": "Esca is a complex wood disease causing internal wood decay and can kill vines suddenly.",
        "symptoms": ["Tiger-stripe yellowing on leaves", "Dark spots on berries", "Sudden vine collapse in hot weather", "Brown-black wood streaking when cut"],
        "immediate_actions": ["Remove and destroy severely infected vines", "Prune infected wood to healthy tissue", "Paint all wounds with fungicide paste"],
        "chemical_treatment": ["No curative treatment available", "Apply Thiophanate-methyl paste to pruning wounds"],
        "organic_treatment": ["Trichoderma harzianum paste on pruning cuts"],
        "prevention": ["Prune during dry weather", "Protect all pruning wounds immediately", "Plant certified disease-free rootstock"],
        "fertilizer_advice": "Maintain vine vigor with balanced nutrition.",
    },
    "Grape___healthy": {
        "severity": "None",
        "description": "Your grape plant is healthy!",
        "symptoms": [],
        "immediate_actions": ["Continue regular monitoring"],
        "chemical_treatment": [],
        "organic_treatment": [],
        "prevention": ["Prune annually", "Apply preventive Bordeaux mix at bud break", "Remove fallen leaves"],
        "fertilizer_advice": "Apply balanced NPK in early spring.",
    },
    "Grape___Leaf_blight_(Isariopsis_Leaf_Spot)": {
        "severity": "Moderate",
        "description": "Grape Leaf Blight causes dark brown lesions and early defoliation, weakening the vine.",
        "symptoms": ["Irregular dark brown lesions on leaves", "Yellow halo surrounding spots", "Premature defoliation"],
        "immediate_actions": ["Remove infected leaves", "Improve canopy airflow", "Apply fungicide"],
        "chemical_treatment": ["Apply Mancozeb or Copper oxychloride", "Spray every 10–14 days"],
        "organic_treatment": ["Bordeaux mixture spray", "Neem oil (2%) weekly"],
        "prevention": ["Good canopy ventilation through pruning", "Avoid overhead irrigation"],
        "fertilizer_advice": "Balanced nutrition. Good potassium improves leaf resistance.",
    },
    "Orange___Haunglongbing_(Citrus_greening)": {
        "severity": "Critical — No Cure",
        "description": "HLB is the world's most destructive citrus disease. Spread by the Asian citrus psyllid. No cure exists.",
        "symptoms": ["Asymmetric yellowing of leaves", "Small lopsided bitter fruit", "Premature fruit drop", "Stunted growth and twig dieback"],
        "immediate_actions": ["Report to local agricultural authority immediately", "Isolate infected tree", "Control Asian citrus psyllid aggressively"],
        "chemical_treatment": ["No curative treatment exists", "Apply Imidacloprid to control psyllid vector", "Foliar nutritional sprays may slow progression"],
        "organic_treatment": ["Kaolin clay spray to deter psyllid", "Release Tamarixia radiata as biological control", "Neem oil to reduce psyllid populations"],
        "prevention": ["Buy certified disease-free trees only", "Install fine mesh screens", "Control psyllid populations aggressively", "Remove and destroy infected trees"],
        "fertilizer_advice": "Foliar micronutrient sprays can help maintain productivity temporarily but do not cure the disease.",
    },
    "Peach___Bacterial_spot": {
        "severity": "High",
        "description": "Bacterial Spot caused by Xanthomonas arboricola pv. pruni causes significant quality loss in warm wet weather.",
        "symptoms": ["Small water-soaked spots on leaves", "Shot-hole appearance as tissue falls out", "Sunken dark spots on fruit"],
        "immediate_actions": ["Prune infected twigs during dry weather", "Apply copper spray at petal fall", "Avoid overhead irrigation"],
        "chemical_treatment": ["Apply copper hydroxide at bud swell", "Use Oxytetracycline during bloom", "Spray every 5–7 days in wet weather"],
        "organic_treatment": ["Bordeaux mixture spray at bud break", "Copper-based organic bactericide"],
        "prevention": ["Plant resistant peach varieties", "Avoid sites with frequent strong winds", "Apply copper sprays preventively"],
        "fertilizer_advice": "Avoid excess nitrogen. Adequate calcium strengthens fruit skin.",
    },
    "Peach___healthy": {
        "severity": "None",
        "description": "Your peach plant is healthy!",
        "symptoms": [],
        "immediate_actions": ["Continue regular monitoring"],
        "chemical_treatment": [],
        "organic_treatment": [],
        "prevention": ["Apply dormant copper spray every year", "Thin fruit for better air circulation"],
        "fertilizer_advice": "Apply nitrogen in early spring. Supplement with calcium foliar spray.",
    },
    "Pepper,_bell___Bacterial_spot": {
        "severity": "High",
        "description": "Bacterial Spot caused by Xanthomonas euvesicatoria causes severe defoliation in warm wet weather.",
        "symptoms": ["Small water-soaked spots with yellow halo", "Shot-hole lesions as spots dry out", "Raised scabby spots on fruit", "Severe defoliation"],
        "immediate_actions": ["Remove heavily infected parts", "Apply copper bactericide immediately", "Switch to drip irrigation"],
        "chemical_treatment": ["Apply copper hydroxide + Mancozeb", "Spray every 5–7 days in wet weather"],
        "organic_treatment": ["Copper-based bactericide", "Bacillus subtilis bio-bactericide"],
        "prevention": ["Use certified disease-free seeds", "Plant resistant varieties", "Rotate crops for 2 years"],
        "fertilizer_advice": "Balanced NPK with adequate calcium and potassium.",
    },
    "Pepper,_bell___healthy": {
        "severity": "None",
        "description": "Your bell pepper plant is healthy!",
        "symptoms": [],
        "immediate_actions": ["Continue regular scouting"],
        "chemical_treatment": [],
        "organic_treatment": [],
        "prevention": ["Use disease-free transplants", "Rotate crops annually", "Use drip irrigation"],
        "fertilizer_advice": "Apply calcium nitrate foliar spray during fruiting.",
    },
    "Potato___Early_blight": {
        "severity": "Moderate",
        "description": "Early Blight caused by Alternaria solani primarily attacks older stressed leaves producing concentric ring lesions.",
        "symptoms": ["Dark brown spots with concentric rings (target pattern)", "Yellow halo around spots", "Lesions start on lower leaves", "Dark sunken lesions on tubers"],
        "immediate_actions": ["Remove infected lower leaves", "Apply fungicide at first sign", "Avoid overhead irrigation in evening"],
        "chemical_treatment": ["Apply Chlorothalonil or Mancozeb", "Spray every 7–10 days", "Use Azoxystrobin for systemic control"],
        "organic_treatment": ["Copper-based fungicide spray", "Neem oil (3%) every 7 days"],
        "prevention": ["Use certified disease-free seed potatoes", "Rotate crops for 3 years", "Avoid water stress"],
        "fertilizer_advice": "Ensure adequate potassium. Apply balanced NPK at planting.",
    },
    "Potato___healthy": {
        "severity": "None",
        "description": "Your potato plant is healthy!",
        "symptoms": [],
        "immediate_actions": ["Continue regular scouting for late blight"],
        "chemical_treatment": [],
        "organic_treatment": [],
        "prevention": ["Use certified seed potatoes", "Hill plants regularly", "Rotate crops every 3 years"],
        "fertilizer_advice": "Apply NPK (12-12-17) at planting. Potassium is critical for tuber development.",
    },
    "Potato___Late_blight": {
        "severity": "Critical",
        "description": "Late Blight caused by Phytophthora infestans can destroy an entire field within days. Act immediately.",
        "symptoms": ["Large dark water-soaked lesions on leaves", "White fuzzy mold under leaves in humid conditions", "Dark brown lesions on stems", "Reddish-brown rot inside tubers"],
        "immediate_actions": ["⚠️ Act immediately — spreads very rapidly", "Apply systemic fungicide within 24 hours", "Alert neighboring farms — spores spread by wind"],
        "chemical_treatment": ["Apply Metalaxyl + Mancozeb (Ridomil Gold) immediately", "Use Cymoxanil or Dimethomorph", "Spray every 5–7 days", "Rotate fungicide modes of action"],
        "organic_treatment": ["Copper hydroxide spray immediately", "Bordeaux mixture every 5–7 days"],
        "prevention": ["Plant late blight resistant varieties", "Apply preventive copper spray before disease season", "Avoid overhead irrigation"],
        "fertilizer_advice": "Pause fertilization during active outbreak. After recovery restore balanced NPK.",
    },
    "Raspberry___healthy": {
        "severity": "None",
        "description": "Your raspberry plant is healthy!",
        "symptoms": [],
        "immediate_actions": ["Continue regular care"],
        "chemical_treatment": [],
        "organic_treatment": [],
        "prevention": ["Prune out old canes after harvest", "Keep rows narrow for airflow", "Mulch to prevent soil splash"],
        "fertilizer_advice": "Apply balanced fertilizer in early spring.",
    },
    "Soybean___healthy": {
        "severity": "None",
        "description": "Your soybean plant is healthy!",
        "symptoms": [],
        "immediate_actions": ["Continue regular field scouting"],
        "chemical_treatment": [],
        "organic_treatment": [],
        "prevention": ["Rotate with non-legume crops", "Use certified seeds", "Scout for aphids and soybean rust"],
        "fertilizer_advice": "Inoculate seed with Bradyrhizobium. Apply phosphorus and potassium based on soil test.",
    },
    "Squash___Powdery_mildew": {
        "severity": "Moderate",
        "description": "Powdery Mildew on squash caused by Podosphaera xanthii coats leaves with white powder reducing yield.",
        "symptoms": ["White powdery coating on upper leaf surface", "Yellowing and curling leaves", "Premature leaf death", "Reduced fruit size"],
        "immediate_actions": ["Remove severely infected leaves", "Improve air circulation", "Apply fungicide immediately"],
        "chemical_treatment": ["Apply Myclobutanil or Trifloxystrobin", "Spray every 7–14 days"],
        "organic_treatment": ["Potassium bicarbonate spray", "Neem oil (2%) every 7 days", "Diluted milk spray weekly"],
        "prevention": ["Plant mildew-resistant varieties", "Space plants well", "Apply preventive sulfur spray"],
        "fertilizer_advice": "Reduce nitrogen. Ensure adequate potassium and phosphorus.",
    },
    "Strawberry___healthy": {
        "severity": "None",
        "description": "Your strawberry plant is healthy!",
        "symptoms": [],
        "immediate_actions": ["Continue regular care"],
        "chemical_treatment": [],
        "organic_treatment": [],
        "prevention": ["Renovate beds after harvest", "Use raised beds or plastic mulch", "Apply preventive fungicide before wet season"],
        "fertilizer_advice": "Apply balanced fertilizer after renovation.",
    },
    "Strawberry___Leaf_scorch": {
        "severity": "Moderate",
        "description": "Leaf Scorch caused by Diplocarpon earlianum produces dark purple spots giving leaves a scorched appearance.",
        "symptoms": ["Small dark purple spots on upper leaf surface", "Spots enlarge giving a scorched look", "Leaf margins dry out and turn brown", "Premature leaf death"],
        "immediate_actions": ["Remove infected leaves immediately", "Apply fungicide", "Avoid wetting foliage"],
        "chemical_treatment": ["Apply Captan or Myclobutanil", "Spray every 10–14 days", "Use Azoxystrobin for systemic protection"],
        "organic_treatment": ["Copper-based fungicide spray", "Neem oil (2%) every 7 days"],
        "prevention": ["Plant certified disease-free runners", "Renovate beds annually", "Use drip irrigation"],
        "fertilizer_advice": "Balanced NPK. Adequate potassium improves leaf resistance.",
    },
    "Tomato___Bacterial_spot": {
        "severity": "High",
        "description": "Bacterial Spot caused by Xanthomonas vesicatoria causes severe defoliation in warm wet conditions.",
        "symptoms": ["Small water-soaked spots with yellow halo", "Spots turn dark brown with shot-hole appearance", "Raised scabby spots on green fruit", "Severe defoliation"],
        "immediate_actions": ["Remove infected parts", "Apply copper bactericide immediately", "Switch to drip irrigation"],
        "chemical_treatment": ["Apply Copper hydroxide + Mancozeb", "Spray every 5–7 days in wet conditions"],
        "organic_treatment": ["Copper octanoate spray", "Bacillus subtilis bio-bactericide"],
        "prevention": ["Use certified seeds", "Use resistant varieties", "Rotate crops for 2 years"],
        "fertilizer_advice": "Calcium foliar spray during fruiting. Balanced NPK.",
    },
    "Tomato___Early_blight": {
        "severity": "Moderate",
        "description": "Early Blight caused by Alternaria solani causes target-shaped spots on older leaves.",
        "symptoms": ["Dark brown lesions with concentric target rings", "Yellow halo around spots", "Defoliation from bottom of plant"],
        "immediate_actions": ["Remove infected lower leaves", "Apply fungicide", "Mulch around plants"],
        "chemical_treatment": ["Apply Chlorothalonil or Mancozeb", "Spray every 7 days in wet weather"],
        "organic_treatment": ["Copper-based fungicide", "Neem oil (3%) every 7 days"],
        "prevention": ["Use certified transplants", "Mulch to prevent soil splash", "Stake and tie plants", "Rotate crops"],
        "fertilizer_advice": "Balanced NPK. Adequate calcium reduces cracking.",
    },
    "Tomato___healthy": {
        "severity": "None",
        "description": "Your tomato plant is healthy!",
        "symptoms": [],
        "immediate_actions": ["Continue regular monitoring"],
        "chemical_treatment": [],
        "organic_treatment": [],
        "prevention": ["Stake all plants for good air circulation", "Use drip irrigation", "Inspect plants weekly"],
        "fertilizer_advice": "Apply calcium nitrate at flowering. Balanced NPK with low nitrogen after fruit set.",
    },
    "Tomato___Late_blight": {
        "severity": "Critical",
        "description": "Late Blight caused by Phytophthora infestans is the most destructive tomato disease. Can destroy an entire crop within a week.",
        "symptoms": ["Large dark water-soaked lesions on leaves", "White fuzzy mold under leaves", "Brown-black lesions on stems spreading fast", "Firm dark brown rot on fruit"],
        "immediate_actions": ["⚠️ Act within 24 hours", "Apply systemic fungicide immediately", "Remove and bag severely infected plants", "Alert neighboring growers"],
        "chemical_treatment": ["Apply Metalaxyl + Mancozeb immediately", "Use Cymoxanil or Fluopicolide", "Spray every 5 days", "Rotate fungicide classes"],
        "organic_treatment": ["Copper hydroxide spray immediately", "Bordeaux mixture spray"],
        "prevention": ["Plant late blight resistant varieties", "Apply preventive copper spray", "Avoid overhead irrigation"],
        "fertilizer_advice": "Pause fertilization during outbreak. After recovery restore balanced NPK.",
    },
    "Tomato___Leaf_Mold": {
        "severity": "Moderate",
        "description": "Leaf Mold caused by Passalora fulva mainly affects greenhouse tomatoes in high humidity.",
        "symptoms": ["Pale green to yellow spots on upper leaf surface", "Olive-green velvety mold on lower surface", "Leaves curl and die in severe cases"],
        "immediate_actions": ["Reduce humidity — improve ventilation immediately", "Remove infected leaves", "Avoid overhead irrigation"],
        "chemical_treatment": ["Apply Chlorothalonil, Mancozeb, or Copper fungicide", "Spray every 7–10 days while humidity is high"],
        "organic_treatment": ["Sulfur-based fungicide spray", "Neem oil (2%) every 7 days"],
        "prevention": ["Maintain humidity below 85%", "Prune lower leaves", "Space plants adequately"],
        "fertilizer_advice": "Balanced nutrition. Potassium strengthens cell walls.",
    },
    "Tomato___Septoria_leaf_spot": {
        "severity": "Moderate to High",
        "description": "Septoria Leaf Spot caused by Septoria lycopersici is one of the most common tomato diseases, spreading rapidly in wet conditions.",
        "symptoms": ["Small circular spots with dark border and white center", "Tiny black dots visible in center of spots", "Spots start on lower leaves", "Heavy defoliation"],
        "immediate_actions": ["Remove infected lower leaves immediately", "Apply fungicide — do not delay", "Mulch to prevent soil splash"],
        "chemical_treatment": ["Apply Chlorothalonil or Mancozeb", "Spray every 7 days in wet weather", "Use Azoxystrobin for systemic control"],
        "organic_treatment": ["Copper-based fungicide every 7 days", "Bacillus subtilis spray", "Neem oil (2–3%)"],
        "prevention": ["Use certified transplants", "Stake plants to keep foliage off ground", "Rotate crops for 2–3 years"],
        "fertilizer_advice": "Balanced NPK. Avoid overhead irrigation.",
    },
    "Tomato___Spider_mites Two-spotted_spider_mite": {
        "severity": "Moderate to High",
        "description": "Two-spotted Spider Mite (Tetranychus urticae) is a pest that thrives in hot dry conditions, causing stippling and bronzing of leaves.",
        "symptoms": ["Tiny yellow stippling spots on upper leaf surface", "Bronze or silvery sheen on infested leaves", "Fine webbing on underside of leaves", "Leaves curl and drop"],
        "immediate_actions": ["Spray plants with strong water stream", "Apply miticide or insecticidal soap immediately", "Increase humidity"],
        "chemical_treatment": ["Apply Abamectin, Bifenazate, or Hexythiazox", "Spray every 5–7 days", "Rotate between different miticide classes"],
        "organic_treatment": ["Insecticidal soap (2%) every 3–5 days", "Neem oil (2%) spray", "Release predatory mites as biological control"],
        "prevention": ["Maintain adequate soil moisture", "Introduce predatory mites in greenhouse", "Monitor leaf undersides weekly"],
        "fertilizer_advice": "Balanced nutrition maintains plant vigor. Avoid excess nitrogen.",
    },
    "Tomato___Target_Spot": {
        "severity": "Moderate",
        "description": "Target Spot caused by Corynespora cassiicola produces distinctive concentric ring lesions on leaves and fruit.",
        "symptoms": ["Brown lesions with concentric rings (target pattern)", "Yellow halo surrounding lesions", "Circular brown spots on fruit", "Defoliation in severe cases"],
        "immediate_actions": ["Remove infected leaves", "Apply fungicide at first detection", "Improve air circulation"],
        "chemical_treatment": ["Apply Azoxystrobin, Pyraclostrobin, or Boscalid", "Spray every 7–14 days", "Use Difenoconazole as alternative"],
        "organic_treatment": ["Copper-based fungicide", "Neem oil (2%) every 7 days"],
        "prevention": ["Use resistant varieties", "Stake and prune for good air circulation", "Rotate crops every 2 years"],
        "fertilizer_advice": "Balanced NPK. Adequate potassium improves resistance.",
    },
    "Tomato___Tomato_mosaic_virus": {
        "severity": "High — No Cure",
        "description": "Tomato Mosaic Virus (ToMV) is highly contagious, spread by mechanical contact. No cure exists.",
        "symptoms": ["Mosaic pattern of light and dark green on leaves", "Leaf distortion and curling", "Stunted plant growth", "Mottled discoloration on fruit"],
        "immediate_actions": ["Remove and destroy infected plants immediately", "Disinfect all tools with 10% bleach", "Wash hands thoroughly after handling infected plants"],
        "chemical_treatment": ["No chemical cure exists", "Control aphids with Imidacloprid to reduce spread"],
        "organic_treatment": ["Neem oil to control insect vectors", "Reflective silver mulch to repel aphids"],
        "prevention": ["Use TMV-resistant varieties", "Use certified virus-free seeds", "Disinfect tools between plants", "Control aphids and thrips"],
        "fertilizer_advice": "Maintain excellent nutrition to reduce plant stress.",
    },
    "Tomato___Tomato_Yellow_Leaf_Curl_Virus": {
        "severity": "Critical — No Cure",
        "description": "TYLCV is one of the most devastating tomato viruses, transmitted exclusively by the whitefly Bemisia tabaci. No cure exists.",
        "symptoms": ["Upward curling and cupping of young leaves", "Severe yellowing of leaf margins", "Stunted bushy plant", "Flower drop and very low fruit set"],
        "immediate_actions": ["⚠️ Remove and destroy infected plants immediately", "Apply systemic insecticide to kill whitefly urgently", "Install yellow sticky traps", "Cover healthy plants with insect-proof mesh"],
        "chemical_treatment": ["Apply Imidacloprid or Thiamethoxam to control whitefly", "Rotate insecticide classes — whitefly develops resistance quickly"],
        "organic_treatment": ["Yellow sticky traps", "Neem oil (3%) every 5 days", "Release Encarsia formosa as biological control"],
        "prevention": ["Plant TYLCV-resistant varieties", "Use insect-proof net houses", "Control weeds that harbor whitefly", "Use reflective silver mulch"],
        "fertilizer_advice": "Balanced nutrition to keep healthy plants productive longer.",
    },
}


def get_disease_solution(class_name):
    return DISEASE_SOLUTIONS.get(class_name, {
        "severity": "Unknown",
        "description": "Consult a local agricultural extension officer for advice.",
        "symptoms": [],
        "immediate_actions": ["Consult a local agricultural expert"],
        "chemical_treatment": [],
        "organic_treatment": [],
        "prevention": ["Regular monitoring and good agronomic practices"],
        "fertilizer_advice": "Follow soil test recommendations.",
    })


# ============================================================
# LAYER 1: IMAGENET PLANT VALIDATION
# ============================================================
def validate_image_is_plant(image_path):
    """
    Use MobileNetV2 (ImageNet) to check if the image contains a plant or leaf.
    Returns: (is_plant: bool, detected_label: str)
    """
    img = tf.keras.utils.load_img(image_path, target_size=(224, 224))
    img_array = tf.keras.utils.img_to_array(img)
    img_array = mobilenet_preprocess(img_array)
    img_array = np.expand_dims(img_array, axis=0)

    preds   = validation_model.predict(img_array, verbose=0)
    decoded = decode_predictions(preds, top=5)[0]

    top_label      = decoded[0][1].lower().replace("_", " ")
    top_confidence = float(decoded[0][2])

    for _, label, conf in decoded:
        label_lower = label.lower().replace("_", " ")
        if any(kw in label_lower for kw in PLANT_KEYWORDS):
            if conf >= PLANT_DETECTION_THRESHOLD:
                return True, label_lower

    return False, f"{top_label} ({top_confidence*100:.1f}%)"


# ============================================================
# LAYER 2: DISEASE MODEL CONFIDENCE CHECK
# ============================================================
def check_disease_confidence(image_path):
    img       = tf.keras.utils.load_img(image_path, target_size=(IMG_SIZE, IMG_SIZE))
    img_array = tf.keras.utils.img_to_array(img)
    img_array = preprocess_input(img_array)
    img_array = np.expand_dims(img_array, axis=0)

    probs     = model.predict(img_array, verbose=0)[0]
    best_idx  = int(np.argmax(probs))
    best_conf = float(probs[best_idx]) * 100

    return best_conf >= CONFIDENCE_THRESHOLD, best_conf, best_idx, probs


# ============================================================
# PREDICTION API
# ============================================================
class PredictDisease(APIView):

    ALLOWED_TYPES = ["image/jpeg", "image/png", "image/jpg", "image/webp"]

    def post(self, request, format=None):

        img_file = request.FILES.get("image")

        if not img_file:
            return Response({
                "is_valid_crop_image": False,
                "agent_message": "🌿 Hello! I am CropGuard AI. Please upload a crop leaf image to get started.",
                "error": "No image provided."
            }, status=status.HTTP_400_BAD_REQUEST)

        # File type check
        if img_file.content_type not in self.ALLOWED_TYPES:
            return Response({
                "is_valid_crop_image": False,
                "agent_message": "🌿 I am CropGuard AI. Please upload a valid image (JPG, PNG, or WEBP).",
                "error": f"Invalid file type: {img_file.content_type}"
            }, status=status.HTTP_400_BAD_REQUEST)

        # File size check (max 10MB)
        if img_file.size > 10 * 1024 * 1024:
            return Response({
                "is_valid_crop_image": False,
                "agent_message": "🌿 I am CropGuard AI. Please upload an image smaller than 10MB.",
                "error": "File too large."
            }, status=status.HTTP_400_BAD_REQUEST)

        # Save file
        path     = default_storage.save(f"predictions/{img_file.name}", img_file)
        img_path = default_storage.path(path)

        try:

            # ── LAYER 1: ImageNet plant validation ──────────────
            is_plant, detected_label = validate_image_is_plant(img_path)

            if not is_plant:
                supported = "\n".join([f"  • {c}" for c in SUPPORTED_CROPS])
                return Response({
                    "is_valid_crop_image": False,
                    "agent_message": (
                        f"🌿 Hello! I am CropGuard AI — a crop disease detection agent.\n\n"
                        f"The image you uploaded appears to be '{detected_label}', not a crop leaf.\n\n"
                        f"I can only analyze leaf images from these crops:\n{supported}\n\n"
                        f"Please upload a clear photo of a crop leaf and I will identify any disease."
                    ),
                    "detected_as": detected_label,
                }, status=status.HTTP_200_OK)

            # ── LAYER 2: Disease model confidence ───────────────
            is_confident, best_conf, best_idx, probs = check_disease_confidence(img_path)

            if not is_confident:
                return Response({
                    "is_valid_crop_image": False,
                    "agent_message": (
                        f"🌿 I am CropGuard AI.\n\n"
                        f"I detected a plant but I'm not confident enough ({best_conf:.1f}%) "
                        f"to identify it as one of my supported crop leaves.\n\n"
                        f"Please upload a clearer, closer photo of a single crop leaf."
                    ),
                }, status=status.HTTP_200_OK)

            # ── LAYER 3: Full prediction ─────────────────────────
            best_class   = CLASS_NAMES[best_idx]
            confidence   = round(best_conf, 2)
            is_healthy   = best_class in HEALTHY_CLASSES
            display_name = DISPLAY_NAMES[best_class]
            crop         = best_class.split("___")[0].replace("_", " ").replace(",", "").strip()

            # Top-3 predictions
            top_indices = np.argsort(probs)[::-1][:3]
            top_predictions = [
                {
                    "class_key"  : CLASS_NAMES[i],
                    "disease"    : DISPLAY_NAMES[CLASS_NAMES[i]],
                    "confidence" : round(float(probs[i]) * 100, 2),
                }
                for i in top_indices
            ]

            # Get disease solution
            sol = get_disease_solution(best_class)

            # Save to history
            solution_text = (
                f"Severity: {sol['severity']}\n\n"
                f"{sol['description']}\n\n"
                + (f"Symptoms: {', '.join(sol['symptoms'])}\n\n" if sol['symptoms'] else "")
                + (f"Immediate Actions: {', '.join(sol['immediate_actions'])}\n\n" if sol['immediate_actions'] else "")
                + (f"Chemical Treatment: {', '.join(sol['chemical_treatment'])}\n\n" if sol['chemical_treatment'] else "")
                + (f"Organic Treatment: {', '.join(sol['organic_treatment'])}\n\n" if sol['organic_treatment'] else "")
                + (f"Prevention: {', '.join(sol['prevention'])}\n\n" if sol['prevention'] else "")
                + f"Fertilizer: {sol['fertilizer_advice']}"
            )

            record = PredictionHistory.objects.create(
                image=path,
                disease=best_class,
                confidence=confidence,
                solution=solution_text,
            )

            serializer = PredictionHistorySerializer(record)
            data = serializer.data

            # Add extra fields for frontend
            data["is_valid_crop_image"] = True
            data["agent_message"] = (
                f"✅ Analysis complete! I detected a {crop} leaf with {confidence}% confidence."
                if not is_healthy else
                f"✅ Great news! Your {crop} plant looks healthy!"
            )
            data["crop"]             = crop
            data["display_name"]     = display_name
            data["is_healthy"]       = is_healthy
            data["top_predictions"]  = top_predictions
            data["solution_detail"]  = {
                "severity"           : sol["severity"],
                "description"        : sol["description"],
                "symptoms"           : sol["symptoms"],
                "immediate_actions"  : sol["immediate_actions"],
                "chemical_treatment" : sol["chemical_treatment"],
                "organic_treatment"  : sol["organic_treatment"],
                "prevention"         : sol["prevention"],
                "fertilizer_advice"  : sol["fertilizer_advice"],
            }

            print(f"✅ Predicted: {display_name} ({confidence}%)")
            return Response(data, status=status.HTTP_201_CREATED)

        except Exception as e:
            print("❌ Prediction Error:", str(e))
            return Response({
                "is_valid_crop_image": False,
                "agent_message": "Something went wrong during analysis. Please try again.",
                "error": str(e)
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


# ============================================================
# HISTORY API
# ============================================================
class PredictionHistoryView(APIView):

    def get(self, request):
        history    = PredictionHistory.objects.all().order_by("-created_at")
        serializer = PredictionHistorySerializer(history, many=True)
        return Response(serializer.data)


# ============================================================
# TOGGLE IMPORTANT
# ============================================================
class ToggleImportantView(APIView):

    def patch(self, request, pk):
        try:
            record = PredictionHistory.objects.get(pk=pk)
        except PredictionHistory.DoesNotExist:
            return Response({"error": "Not found"}, status=status.HTTP_404_NOT_FOUND)

        record.important = not record.important
        record.save()
        serializer = PredictionHistorySerializer(record)
        return Response(serializer.data)


# ============================================================
# DELETE PREDICTION
# ============================================================
class DeletePredictionView(APIView):

    def delete(self, request, pk):
        try:
            record = PredictionHistory.objects.get(pk=pk)
        except PredictionHistory.DoesNotExist:
            return Response({"error": "Not found"}, status=status.HTTP_404_NOT_FOUND)

        record.image.delete(save=False)
        record.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)