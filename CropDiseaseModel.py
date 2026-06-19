import tensorflow as tf
import numpy as np
import matplotlib.pyplot as plt
import os
import json
from sklearn.utils.class_weight import compute_class_weight
from datetime import datetime

# ============================================================
# CONFIGURATION — Optimized for CPU Training
# ============================================================
DATASET_PATH  = r"D:\ML_Project\CropDiseasePredictorProject\Dataset"
IMG_SIZE      = 224
BATCH_SIZE    = 16       
EPOCHS_STAGE1 = 10       
EPOCHS_STAGE2 = 15        
SEED          = 42
SAVE_DIR      = "saved_models"
MODEL_NAME    = "crop_disease_model"

os.makedirs(SAVE_DIR, exist_ok=True)

# ============================================================
# ALL 38 CLASSES — PlantVillage (exact folder names)
# ============================================================
CLASS_NAMES = [
    "Apple___Apple_scab",
    "Apple___Black_rot",
    "Apple___Cedar_apple_rust",
    "Apple___healthy",
    "Blueberry___healthy",
    "Cherry_(including_sour)___healthy",
    "Cherry_(including_sour)___Powdery_mildew",
    "Corn_(maize)___Cercospora_leaf_spot Gray_leaf_spot",
    "Corn_(maize)___Common_rust_",
    "Corn_(maize)___healthy",
    "Corn_(maize)___Northern_Leaf_Blight",
    "Grape___Black_rot",
    "Grape___Esca_(Black_Measles)",
    "Grape___healthy",
    "Grape___Leaf_blight_(Isariopsis_Leaf_Spot)",
    "Orange___Haunglongbing_(Citrus_greening)",
    "Peach___Bacterial_spot",
    "Peach___healthy",
    "Pepper,_bell___Bacterial_spot",
    "Pepper,_bell___healthy",
    "Potato___Early_blight",
    "Potato___healthy",
    "Potato___Late_blight",
    "Raspberry___healthy",
    "Soybean___healthy",
    "Squash___Powdery_mildew",
    "Strawberry___healthy",
    "Strawberry___Leaf_scorch",
    "Tomato___Bacterial_spot",
    "Tomato___Early_blight",
    "Tomato___healthy",
    "Tomato___Late_blight",
    "Tomato___Leaf_Mold",
    "Tomato___Septoria_leaf_spot",
    "Tomato___Spider_mites Two-spotted_spider_mite",
    "Tomato___Target_Spot",
    "Tomato___Tomato_mosaic_virus",
    "Tomato___Tomato_Yellow_Leaf_Curl_Virus",
]

NUM_CLASSES = len(CLASS_NAMES)  # 38

# Human-readable display names (for API response)
DISPLAY_NAMES = {
    "Apple___Apple_scab"                                    : "Apple — Apple Scab",
    "Apple___Black_rot"                                     : "Apple — Black Rot",
    "Apple___Cedar_apple_rust"                              : "Apple — Cedar Apple Rust",
    "Apple___healthy"                                       : "Apple — Healthy",
    "Blueberry___healthy"                                   : "Blueberry — Healthy",
    "Cherry_(including_sour)___healthy"                     : "Cherry — Healthy",
    "Cherry_(including_sour)___Powdery_mildew"              : "Cherry — Powdery Mildew",
    "Corn_(maize)___Cercospora_leaf_spot Gray_leaf_spot"    : "Corn — Cercospora / Gray Leaf Spot",
    "Corn_(maize)___Common_rust_"                           : "Corn — Common Rust",
    "Corn_(maize)___healthy"                                : "Corn — Healthy",
    "Corn_(maize)___Northern_Leaf_Blight"                   : "Corn — Northern Leaf Blight",
    "Grape___Black_rot"                                     : "Grape — Black Rot",
    "Grape___Esca_(Black_Measles)"                          : "Grape — Esca (Black Measles)",
    "Grape___healthy"                                       : "Grape — Healthy",
    "Grape___Leaf_blight_(Isariopsis_Leaf_Spot)"            : "Grape — Leaf Blight",
    "Orange___Haunglongbing_(Citrus_greening)"              : "Orange — Citrus Greening (HLB)",
    "Peach___Bacterial_spot"                                : "Peach — Bacterial Spot",
    "Peach___healthy"                                       : "Peach — Healthy",
    "Pepper,_bell___Bacterial_spot"                         : "Bell Pepper — Bacterial Spot",
    "Pepper,_bell___healthy"                                : "Bell Pepper — Healthy",
    "Potato___Early_blight"                                 : "Potato — Early Blight",
    "Potato___healthy"                                      : "Potato — Healthy",
    "Potato___Late_blight"                                  : "Potato — Late Blight",
    "Raspberry___healthy"                                   : "Raspberry — Healthy",
    "Soybean___healthy"                                     : "Soybean — Healthy",
    "Squash___Powdery_mildew"                               : "Squash — Powdery Mildew",
    "Strawberry___healthy"                                  : "Strawberry — Healthy",
    "Strawberry___Leaf_scorch"                              : "Strawberry — Leaf Scorch",
    "Tomato___Bacterial_spot"                               : "Tomato — Bacterial Spot",
    "Tomato___Early_blight"                                 : "Tomato — Early Blight",
    "Tomato___healthy"                                      : "Tomato — Healthy",
    "Tomato___Late_blight"                                  : "Tomato — Late Blight",
    "Tomato___Leaf_Mold"                                    : "Tomato — Leaf Mold",
    "Tomato___Septoria_leaf_spot"                           : "Tomato — Septoria Leaf Spot",
    "Tomato___Spider_mites Two-spotted_spider_mite"         : "Tomato — Spider Mites",
    "Tomato___Target_Spot"                                  : "Tomato — Target Spot",
    "Tomato___Tomato_mosaic_virus"                          : "Tomato — Mosaic Virus",
    "Tomato___Tomato_Yellow_Leaf_Curl_Virus"                : "Tomato — Yellow Leaf Curl Virus",
}

# Healthy classes set
HEALTHY_CLASSES = {cls for cls in CLASS_NAMES if "healthy" in cls.lower()}

print("\n" + "="*60)
print("   CROP DISEASE PREDICTOR — 38 CLASS PLANTVILLAGE")
print("="*60)
print(f"   Classes  : {NUM_CLASSES}")
print(f"   IMG Size : {IMG_SIZE}x{IMG_SIZE}")
print(f"   Batch    : {BATCH_SIZE}")
print(f"   Mode     : CPU Optimized")
print(f"   Time     : {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
print("="*60 + "\n")

# ============================================================
# GPU SETUP
# ============================================================
gpus = tf.config.list_physical_devices('GPU')
if gpus:
    for gpu in gpus:
        tf.config.experimental.set_memory_growth(gpu, True)
    print(f"✅ GPU detected: {len(gpus)} GPU(s)")
else:
    print("⚠️  No GPU — training on CPU")
    print("⚠️  Estimated time: 5–7 hours — consider running overnight\n")

# ============================================================
# LOAD DATASET  (80% train | 10% val | 10% test)
# ============================================================
print("📂 Loading dataset...")

train_ds = tf.keras.utils.image_dataset_from_directory(
    DATASET_PATH,
    validation_split=0.2,
    subset="training",
    seed=SEED,
    image_size=(IMG_SIZE, IMG_SIZE),
    batch_size=BATCH_SIZE,
    label_mode="int",
    shuffle=True,
    class_names=CLASS_NAMES,
)

val_test_ds = tf.keras.utils.image_dataset_from_directory(
    DATASET_PATH,
    validation_split=0.2,
    subset="validation",
    seed=SEED,
    image_size=(IMG_SIZE, IMG_SIZE),
    batch_size=BATCH_SIZE,
    label_mode="int",
    class_names=CLASS_NAMES,
)

# Verify class order
assert train_ds.class_names == CLASS_NAMES, "❌ Class order mismatch!"
print(f"✅ Class order verified — {NUM_CLASSES} classes")

# Split val_test → 50% val, 50% test
val_batches = tf.data.experimental.cardinality(val_test_ds)
val_ds      = val_test_ds.take(val_batches // 2)
test_ds     = val_test_ds.skip(val_batches // 2)

train_count = tf.data.experimental.cardinality(train_ds).numpy() * BATCH_SIZE
print(f"✅ ~Train images : {train_count:,}")
print(f"✅ Val batches   : {tf.data.experimental.cardinality(val_ds).numpy()}")
print(f"✅ Test batches  : {tf.data.experimental.cardinality(test_ds).numpy()}")

# ============================================================
# CLASS WEIGHTS
# ============================================================
print("\n⚖️  Computing class weights...")
labels = []
for _, y in train_ds:
    labels.extend(y.numpy())
labels = np.array(labels)

class_weights_array = compute_class_weight(
    class_weight="balanced",
    classes=np.arange(NUM_CLASSES),
    y=labels
)
class_weight_dict = {i: min(float(w), 4.0) for i, w in enumerate(class_weights_array)}

print("✅ Top 5 highest weighted classes:")
sorted_weights = sorted(class_weight_dict.items(), key=lambda x: x[1], reverse=True)
for idx, weight in sorted_weights[:5]:
    print(f"   [{idx:02d}] {CLASS_NAMES[idx]:<55} → weight: {weight:.3f}")

# ============================================================
# DATA AUGMENTATION
# ============================================================
data_augmentation = tf.keras.Sequential([
    tf.keras.layers.RandomFlip("horizontal_and_vertical"),
    tf.keras.layers.RandomRotation(0.15),
    tf.keras.layers.RandomZoom(0.1),
    tf.keras.layers.RandomBrightness(0.1),
    tf.keras.layers.RandomContrast(0.15),
], name="augmentation")

# ============================================================
# PREPROCESSING
# ============================================================
preprocess = tf.keras.applications.efficientnet_v2.preprocess_input

def augment_train(x, y):
    x = data_augmentation(x, training=True)
    x = preprocess(x)
    return x, y

def preprocess_only(x, y):
    x = preprocess(x)
    return x, y

AUTOTUNE = tf.data.AUTOTUNE

# ✅ FIX: removed .cache() and reduced shuffle to 500 for CPU
train_ds = (
    train_ds
    .map(augment_train, num_parallel_calls=AUTOTUNE)
    .shuffle(500, seed=SEED)   # ✅ was 3000 — reduced for CPU
    .prefetch(AUTOTUNE)        # ✅ no cache() — saves RAM
)

val_ds = (
    val_ds
    .map(preprocess_only, num_parallel_calls=AUTOTUNE)
    .prefetch(AUTOTUNE)       
)

test_ds = (
    test_ds
    .map(preprocess_only, num_parallel_calls=AUTOTUNE)
    .prefetch(AUTOTUNE)
)

# ============================================================
# BUILD MODEL — EfficientNetV2S
# ============================================================
print("\n🏗️  Building EfficientNetV2S model...")

base_model = tf.keras.applications.EfficientNetV2S(
    input_shape=(IMG_SIZE, IMG_SIZE, 3),
    include_top=False,
    weights="imagenet"
)
base_model.trainable = False

inputs = tf.keras.Input(shape=(IMG_SIZE, IMG_SIZE, 3), name="input_image")

x = base_model(inputs, training=False)
x = tf.keras.layers.GlobalAveragePooling2D(name="gap")(x)
x = tf.keras.layers.BatchNormalization(name="bn_1")(x)

x = tf.keras.layers.Dense(
    512, activation="relu",
    kernel_regularizer=tf.keras.regularizers.l2(0.001),
    name="dense_1"
)(x)
x = tf.keras.layers.BatchNormalization(name="bn_2")(x)
x = tf.keras.layers.Dropout(0.4, name="drop_1")(x)

x = tf.keras.layers.Dense(
    256, activation="relu",
    kernel_regularizer=tf.keras.regularizers.l2(0.001),
    name="dense_2"
)(x)
x = tf.keras.layers.Dropout(0.3, name="drop_2")(x)

outputs = tf.keras.layers.Dense(
    NUM_CLASSES,
    activation="softmax",
    name="output"
)(x)

model = tf.keras.Model(inputs, outputs, name="CropDiseasePredictor_38cls")
print(f"✅ Model ready — {model.count_params():,} total parameters")

# ============================================================
# STAGE 1 — Train classifier head only (base frozen)
# ============================================================
print("\n" + "="*55)
print("📌 STAGE 1: Training classifier head (base frozen)")
print("="*55)

model.compile(
    optimizer=tf.keras.optimizers.Adam(learning_rate=1e-3),
    loss="sparse_categorical_crossentropy",
    metrics=[
        "accuracy",
        tf.keras.metrics.SparseTopKCategoricalAccuracy(k=3, name="top3_acc"),
        tf.keras.metrics.SparseTopKCategoricalAccuracy(k=5, name="top5_acc"),
    ]
)

callbacks_s1 = [
    tf.keras.callbacks.EarlyStopping(
        monitor="val_accuracy",
        patience=5,
        restore_best_weights=True,
        verbose=1   
    ),
    tf.keras.callbacks.ReduceLROnPlateau(
        monitor="val_loss",
        factor=0.3,
        patience=3,
        min_lr=1e-7,
        verbose=1
    ),
    tf.keras.callbacks.ModelCheckpoint(
        filepath=os.path.join(SAVE_DIR, "stage1_best.keras"),
        monitor="val_accuracy",
        save_best_only=True,
        verbose=1
    ),
    # ✅ Removed TensorBoard to save CPU/memory overhead
]

print("⏳ Stage 1 starting — this will take a few hours on CPU...")
print("   You can safely leave this running overnight.\n")

history1 = model.fit(
    train_ds,
    validation_data=val_ds,
    epochs=EPOCHS_STAGE1,
    class_weight=class_weight_dict,
    callbacks=callbacks_s1,
)

s1_best = max(history1.history["val_accuracy"])
print(f"\n✅ Stage 1 Complete!")
print(f"✅ Best Val Accuracy : {s1_best*100:.2f}%")
print(f"✅ Time              : {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

# ============================================================
# STAGE 2 — Fine-tune top layers
# ============================================================
print("\n" + "="*55)
print("📌 STAGE 2: Fine-tuning top 100 layers")
print("="*55)

base_model.trainable = True
for layer in base_model.layers[:-100]:
    layer.trainable = False

trainable = sum(1 for l in base_model.layers if l.trainable)
print(f"✅ Trainable base layers: {trainable} / {len(base_model.layers)}")

model.compile(
    optimizer=tf.keras.optimizers.Adam(learning_rate=5e-5),
    loss="sparse_categorical_crossentropy",
    metrics=[
        "accuracy",
        tf.keras.metrics.SparseTopKCategoricalAccuracy(k=3, name="top3_acc"),
        tf.keras.metrics.SparseTopKCategoricalAccuracy(k=5, name="top5_acc"),
    ]
)

callbacks_s2 = [
    tf.keras.callbacks.EarlyStopping(
        monitor="val_accuracy",
        patience=7,
        restore_best_weights=True,
        verbose=1
    ),
    tf.keras.callbacks.ReduceLROnPlateau(
        monitor="val_loss",
        factor=0.2,
        patience=4,
        min_lr=1e-8,
        verbose=1
    ),
    tf.keras.callbacks.ModelCheckpoint(
        filepath=os.path.join(SAVE_DIR, "stage2_best.keras"),
        monitor="val_accuracy",
        save_best_only=True,
        verbose=1
    ),
]

print("⏳ Stage 2 starting — fine-tuning in progress...\n")

history2 = model.fit(
    train_ds,
    validation_data=val_ds,
    epochs=EPOCHS_STAGE2,
    class_weight=class_weight_dict,
    callbacks=callbacks_s2,
)

s2_best = max(history2.history["val_accuracy"])
print(f"\n✅ Stage 2 Complete!")
print(f"✅ Best Val Accuracy : {s2_best*100:.2f}%")
print(f"✅ Time              : {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

# ============================================================
# EVALUATE ON TEST SET
# ============================================================
print("\n📊 Final evaluation on unseen test set...")
results = model.evaluate(test_ds, verbose=1)
test_loss, test_acc, test_top3, test_top5 = results

print(f"\n{'='*45}")
print(f"  Test Accuracy     : {test_acc*100:.2f}%")
print(f"  Test Top-3 Acc    : {test_top3*100:.2f}%")
print(f"  Test Top-5 Acc    : {test_top5*100:.2f}%")
print(f"  Test Loss         : {test_loss:.4f}")
print(f"{'='*45}")

# ============================================================
# SAVE FINAL MODEL + METADATA
# ============================================================
print("\n💾 Saving model and metadata...")

model_path = os.path.join(SAVE_DIR, f"{MODEL_NAME}_final.keras")
model.save(model_path)

metadata = {
    "model_name"         : MODEL_NAME,
    "class_names"        : CLASS_NAMES,
    "display_names"      : DISPLAY_NAMES,
    "healthy_classes"    : list(HEALTHY_CLASSES),
    "num_classes"        : NUM_CLASSES,
    "img_size"           : IMG_SIZE,
    "base_model"         : "EfficientNetV2S",
    "preprocessing"      : "efficientnet_v2",
    "test_accuracy"      : round(test_acc  * 100, 2),
    "test_top3_accuracy" : round(test_top3 * 100, 2),
    "test_top5_accuracy" : round(test_top5 * 100, 2),
    "test_loss"          : round(test_loss, 4),
    "trained_at"         : datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
}

meta_path = os.path.join(SAVE_DIR, "model_metadata.json")
with open(meta_path, "w") as f:
    json.dump(metadata, f, indent=2)

print(f"✅ Model saved    → {model_path}")
print(f"✅ Metadata saved → {meta_path}")

# ============================================================
# PLOT TRAINING HISTORY
# ============================================================
def join(h1, h2, key):
    return h1.history[key] + h2.history[key]

e1 = len(history1.history["accuracy"])

fig, axes = plt.subplots(1, 3, figsize=(20, 5))
fig.suptitle(
    f"Crop Disease Model (38 classes) — Test Acc: {test_acc*100:.2f}%",
    fontsize=14, fontweight="bold"
)

ax = axes[0]
ax.plot(join(history1, history2, "accuracy"),     label="Train", color="#2ecc71")
ax.plot(join(history1, history2, "val_accuracy"), label="Val",   color="#3498db")
ax.axvline(x=e1, color="red", linestyle="--", alpha=0.6, label="Fine-tune ▶")
ax.set_title("Accuracy")
ax.set_xlabel("Epoch")
ax.legend()
ax.grid(alpha=0.3)

ax = axes[1]
ax.plot(join(history1, history2, "loss"),     label="Train", color="#e74c3c")
ax.plot(join(history1, history2, "val_loss"), label="Val",   color="#f39c12")
ax.axvline(x=e1, color="red", linestyle="--", alpha=0.6, label="Fine-tune ▶")
ax.set_title("Loss")
ax.set_xlabel("Epoch")
ax.legend()
ax.grid(alpha=0.3)

ax = axes[2]
ax.plot(join(history1, history2, "top3_acc"),     label="Train Top-3", color="#9b59b6")
ax.plot(join(history1, history2, "val_top3_acc"), label="Val Top-3",   color="#1abc9c")
ax.axvline(x=e1, color="red", linestyle="--", alpha=0.6, label="Fine-tune ▶")
ax.set_title("Top-3 Accuracy")
ax.set_xlabel("Epoch")
ax.legend()
ax.grid(alpha=0.3)

plt.tight_layout()
plot_path = os.path.join(SAVE_DIR, "training_history.png")
plt.savefig(plot_path, dpi=150, bbox_inches="tight")
plt.show()
print(f"✅ Plot saved → {plot_path}")

# ============================================================
# FINAL SUMMARY
# ============================================================
print("\n" + "="*60)
print("   ✅ TRAINING COMPLETE!")
print(f"   Classes        : {NUM_CLASSES}")
print(f"   Test Accuracy  : {test_acc*100:.2f}%")
print(f"   Top-3 Accuracy : {test_top3*100:.2f}%")
print(f"   Top-5 Accuracy : {test_top5*100:.2f}%")
print(f"   Model saved to : {model_path}")
print(f"   Finished at    : {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
print("="*60 + "\n")