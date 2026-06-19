# import tensorflow as tf

# # 1️⃣ Dataset path (updated)
# dataset_path = r"D:\Machine Learning\PotatoDiseasePredictorProject\Dataset"

# # 2️⃣ Load dataset
# train_data = tf.keras.utils.image_dataset_from_directory(
#     dataset_path,
#     image_size=(224, 224),
#     batch_size=32,
#     validation_split=0.2,
#     subset="training",
#     seed=123
# )

# val_data = tf.keras.utils.image_dataset_from_directory(
#     dataset_path,
#     image_size=(224, 224),
#     batch_size=32,
#     validation_split=0.2,
#     subset="validation",
#     seed=123
# )

# class_names = train_data.class_names
# print("Classes:", class_names)

# # 3️⃣ Normalize images
# normalization_layer = tf.keras.layers.Rescaling(1./255)
# train_data = train_data.map(lambda x, y: (normalization_layer(x), y))
# val_data = val_data.map(lambda x, y: (normalization_layer(x), y))

# # 4️⃣ Build simple CNN
# model = tf.keras.Sequential([
#     tf.keras.layers.Conv2D(32, (3,3), activation='relu', input_shape=(224,224,3)),
#     tf.keras.layers.MaxPooling2D(),

#     tf.keras.layers.Conv2D(64, (3,3), activation='relu'),
#     tf.keras.layers.MaxPooling2D(),

#     tf.keras.layers.Conv2D(128, (3,3), activation='relu'),
#     tf.keras.layers.MaxPooling2D(),

#     tf.keras.layers.Flatten(),
#     tf.keras.layers.Dense(128, activation='relu'),
#     tf.keras.layers.Dense(len(class_names), activation='softmax')
# ])

# # 5️⃣ Compile
# model.compile(
#     optimizer='adam',
#     loss='sparse_categorical_crossentropy',
#     metrics=['accuracy']
# )

# # 6️⃣ Train
# model.fit(
#     train_data,
#     validation_data=val_data,
#     epochs=10
# )

# # 7️⃣ Save model
# model.save("potato_model.h5")
# print("Model saved successfully!")





# import tensorflow as tf
# import numpy as np
# import matplotlib.pyplot as plt
# from PIL import Image
# import os
# from sklearn.utils.class_weight import compute_class_weight
# import warnings
# import json
# warnings.filterwarnings('ignore')

# # ==================== PART 1: MODEL TRAINING WITH ROBUST ARCHITECTURE ====================

# class RobustPotatoDiseaseModel:
#     def __init__(self, dataset_path, img_size=224):
#         self.dataset_path = dataset_path
#         self.img_size = img_size
#         self.class_names = None
#         self.model = None
        
#     def prepare_dataset(self):
#         """Prepare dataset with robust preprocessing"""
        
#         # Load datasets
#         train_data = tf.keras.utils.image_dataset_from_directory(
#             self.dataset_path,
#             image_size=(self.img_size, self.img_size),
#             batch_size=32,
#             validation_split=0.2,
#             subset="training",
#             seed=42,
#             label_mode='int'
#         )
        
#         val_data = tf.keras.utils.image_dataset_from_directory(
#             self.dataset_path,
#             image_size=(self.img_size, self.img_size),
#             batch_size=32,
#             validation_split=0.2,
#             subset="validation",
#             seed=42,
#             label_mode='int'
#         )
        
#         self.class_names = train_data.class_names
#         print(f"Classes: {self.class_names}")
#         print(f"Number of classes: {len(self.class_names)}")
        
#         # Calculate class weights for imbalanced datasets
#         all_labels = []
#         for _, labels in train_data:
#             all_labels.extend(labels.numpy())
        
#         if len(all_labels) > 0:
#             class_weights = compute_class_weight(
#                 'balanced',
#                 classes=np.unique(all_labels),
#                 y=all_labels
#             )
#             class_weight_dict = dict(enumerate(class_weights))
#             print(f"Class weights: {class_weight_dict}")
#         else:
#             class_weight_dict = None
        
#         # Normalize data
#         normalization_layer = tf.keras.layers.Rescaling(1./255)
#         train_data = train_data.map(lambda x, y: (normalization_layer(x), y))
#         val_data = val_data.map(lambda x, y: (normalization_layer(x), y))
        
#         # Optimize dataset performance
#         train_data = train_data.cache().shuffle(1000).prefetch(buffer_size=tf.data.AUTOTUNE)
#         val_data = val_data.cache().prefetch(buffer_size=tf.data.AUTOTUNE)
        
#         return train_data, val_data, class_weight_dict
    
#     def create_robust_augmentation(self):
#         """Create data augmentation pipeline"""
#         return tf.keras.Sequential([
#             tf.keras.layers.RandomFlip("horizontal"),
#             tf.keras.layers.RandomRotation(0.1),
#             tf.keras.layers.RandomZoom(0.1),
#             tf.keras.layers.RandomContrast(0.1),
#         ])
    
#     def build_model(self):
#         """Build robust model with transfer learning"""
        
#         # Use MobileNetV2 as base
#         base_model = tf.keras.applications.MobileNetV2(
#             input_shape=(self.img_size, self.img_size, 3),
#             include_top=False,
#             weights='imagenet'
#         )
        
#         # Freeze base model layers
#         base_model.trainable = False
        
#         # Build model
#         inputs = tf.keras.Input(shape=(self.img_size, self.img_size, 3))
        
#         # Data augmentation (only during training)
#         augmentation = self.create_robust_augmentation()
#         x = augmentation(inputs)
        
#         # Base model
#         x = base_model(x, training=False)
        
#         # Custom head
#         x = tf.keras.layers.GlobalAveragePooling2D()(x)
#         x = tf.keras.layers.BatchNormalization()(x)
#         x = tf.keras.layers.Dropout(0.3)(x)
        
#         x = tf.keras.layers.Dense(256, activation='relu')(x)
#         x = tf.keras.layers.BatchNormalization()(x)
#         x = tf.keras.layers.Dropout(0.4)(x)
        
#         x = tf.keras.layers.Dense(128, activation='relu')(x)
#         x = tf.keras.layers.BatchNormalization()(x)
#         x = tf.keras.layers.Dropout(0.4)(x)
        
#         # Output layer
#         outputs = tf.keras.layers.Dense(len(self.class_names), activation='softmax')(x)
        
#         model = tf.keras.Model(inputs=inputs, outputs=outputs)
        
#         return model
    
#     def train(self, epochs=50):
#         """Train the model with advanced callbacks"""
        
#         # Prepare data
#         train_data, val_data, class_weights = self.prepare_dataset()
        
#         # Build model
#         self.model = self.build_model()
#         self.model.summary()
        
#         # Compile with basic metrics (remove Precision and Recall to avoid errors)
#         self.model.compile(
#             optimizer=tf.keras.optimizers.Adam(learning_rate=0.001),
#             loss='sparse_categorical_crossentropy',
#             metrics=['accuracy']  # Only use accuracy to avoid compatibility issues
#         )
        
#         # Advanced callbacks
#         callbacks = [
#             tf.keras.callbacks.EarlyStopping(
#                 monitor='val_loss',
#                 patience=5,
#                 restore_best_weights=True,
#                 verbose=1
#             ),
            
#             tf.keras.callbacks.ReduceLROnPlateau(
#                 monitor='val_loss',
#                 factor=0.5,
#                 patience=3,
#                 min_lr=1e-7,
#                 verbose=1
#             ),
            
#             tf.keras.callbacks.ModelCheckpoint(
#                 'best_potato_model.keras',
#                 monitor='val_accuracy',
#                 save_best_only=True,
#                 verbose=1
#             )
#         ]
        
#         # Train
#         history = self.model.fit(
#             train_data,
#             validation_data=val_data,
#             epochs=epochs,
#             callbacks=callbacks,
#             class_weight=class_weights,
#             verbose=1
#         )
        
#         return history
    
#     def plot_training_history(self, history):
#         """Plot training history"""
#         fig, axes = plt.subplots(1, 2, figsize=(12, 4))
        
#         # Plot accuracy
#         axes[0].plot(history.history['accuracy'], label='Train Accuracy')
#         axes[0].plot(history.history['val_accuracy'], label='Val Accuracy')
#         axes[0].set_title('Model Accuracy')
#         axes[0].set_xlabel('Epoch')
#         axes[0].set_ylabel('Accuracy')
#         axes[0].legend()
#         axes[0].grid(True)
        
#         # Plot loss
#         axes[1].plot(history.history['loss'], label='Train Loss')
#         axes[1].plot(history.history['val_loss'], label='Val Loss')
#         axes[1].set_title('Model Loss')
#         axes[1].set_xlabel('Epoch')
#         axes[1].set_ylabel('Loss')
#         axes[1].legend()
#         axes[1].grid(True)
        
#         plt.tight_layout()
#         plt.savefig('training_history.png', dpi=300, bbox_inches='tight')
#         plt.show()
    
#     def save_model(self, path='potato_disease_model_final.keras'):
#         """Save the trained model"""
#         self.model.save(path)
#         print(f"Model saved to {path}")
        
#         # Also save in H5 format
#         self.model.save('potato_disease_model_final.h5')
#         print(f"Model also saved as H5 format: potato_disease_model_final.h5")
        
#         # Save class names
#         with open('class_names.json', 'w') as f:
#             json.dump(self.class_names, f)
#         print(f"Class names saved to class_names.json")

# # ==================== PART 2: MAIN TRAINING SCRIPT ====================

# def main():
#     """Main training function"""
    
#     print("=" * 60)
#     print("🌿 POTATO DISEASE DETECTION MODEL TRAINING")
#     print("=" * 60)
    
#     # Configure paths
#     DATASET_PATH = r"D:\Machine Learning\PotatoDiseasePredictorProject\Dataset"
#     IMG_SIZE = 224
#     EPOCHS = 30  # Reduced epochs for faster training
    
#     # Check if dataset exists
#     if not os.path.exists(DATASET_PATH):
#         print(f"❌ Dataset path not found: {DATASET_PATH}")
#         print("Please update the DATASET_PATH variable with correct path")
#         return
    
#     print(f"\n📂 Dataset path: {DATASET_PATH}")
#     print(f"🖼️  Image size: {IMG_SIZE}x{IMG_SIZE}")
#     print(f"🔄 Epochs: {EPOCHS}")
    
#     # Initialize trainer
#     print("\n🚀 Initializing model trainer...")
#     trainer = RobustPotatoDiseaseModel(
#         dataset_path=DATASET_PATH,
#         img_size=IMG_SIZE
#     )
    
#     # Train model
#     print("\n🎯 Starting training...")
#     print("=" * 60)
#     history = trainer.train(epochs=EPOCHS)
    
#     # Plot training history
#     print("\n📊 Plotting training history...")
#     trainer.plot_training_history(history)
    
#     # Save model
#     print("\n💾 Saving model...")
#     trainer.save_model('potato_disease_model_final.keras')
    
#     # Print final metrics
#     print("\n" + "=" * 60)
#     print("✅ TRAINING COMPLETED SUCCESSFULLY!")
#     print("=" * 60)
#     print(f"Final Training Accuracy: {history.history['accuracy'][-1]:.4f}")
#     print(f"Final Validation Accuracy: {history.history['val_accuracy'][-1]:.4f}")
#     print(f"Best Validation Accuracy: {max(history.history['val_accuracy']):.4f}")
#     print("=" * 60)
#     print("\n📁 Model files saved:")
#     print("   - potato_disease_model_final.keras")
#     print("   - potato_disease_model_final.h5")
#     print("   - class_names.json")
#     print("   - training_history.png")
#     print("\n✨ You can now use this model for predictions!")

# # ==================== RUN TRAINING ====================

# if __name__ == "__main__":
#     main()


import tensorflow as tf
import numpy as np
import matplotlib.pyplot as plt
from PIL import Image
import os
from sklearn.utils.class_weight import compute_class_weight
import warnings
import json
warnings.filterwarnings('ignore')

# ==================== PART 1: MODEL TRAINING ====================

class RobustPotatoDiseaseModel:
    def __init__(self, dataset_path, img_size=224):
        self.dataset_path = dataset_path
        self.img_size = img_size
        self.class_names = None
        self.model = None
        
    def prepare_dataset(self):
        """Prepare dataset with robust preprocessing"""
        
        # Load datasets
        train_data = tf.keras.utils.image_dataset_from_directory(
            self.dataset_path,
            image_size=(self.img_size, self.img_size),
            batch_size=32,
            validation_split=0.2,
            subset="training",
            seed=42,
            label_mode='int'
        )
        
        val_data = tf.keras.utils.image_dataset_from_directory(
            self.dataset_path,
            image_size=(self.img_size, self.img_size),
            batch_size=32,
            validation_split=0.2,
            subset="validation",
            seed=42,
            label_mode='int'
        )
        
        self.class_names = train_data.class_names
        print(f"Classes: {self.class_names}")
        print(f"Number of classes: {len(self.class_names)}")
        
        # Calculate class weights for imbalanced datasets
        all_labels = []
        for _, labels in train_data:
            all_labels.extend(labels.numpy())
        
        if len(all_labels) > 0:
            class_weights = compute_class_weight(
                'balanced',
                classes=np.unique(all_labels),
                y=all_labels
            )
            class_weight_dict = dict(enumerate(class_weights))
            print(f"Class weights: {class_weight_dict}")
        else:
            class_weight_dict = None
        
        # Normalize data
        normalization_layer = tf.keras.layers.Rescaling(1./255)
        train_data = train_data.map(lambda x, y: (normalization_layer(x), y))
        val_data = val_data.map(lambda x, y: (normalization_layer(x), y))
        
        # Optimize dataset performance
        train_data = train_data.cache().shuffle(1000).prefetch(buffer_size=tf.data.AUTOTUNE)
        val_data = val_data.cache().prefetch(buffer_size=tf.data.AUTOTUNE)
        
        return train_data, val_data, class_weight_dict
    
    def create_robust_augmentation(self):
        """Create data augmentation pipeline"""
        return tf.keras.Sequential([
            tf.keras.layers.RandomFlip("horizontal"),
            tf.keras.layers.RandomRotation(0.1),
            tf.keras.layers.RandomZoom(0.1),
            tf.keras.layers.RandomContrast(0.1),
        ])
    
    def build_model(self):
        """Build robust model with transfer learning"""
        
        # Use MobileNetV2 as base
        base_model = tf.keras.applications.MobileNetV2(
            input_shape=(self.img_size, self.img_size, 3),
            include_top=False,
            weights='imagenet'
        )
        
        # Freeze base model layers
        base_model.trainable = False
        
        # Build model
        inputs = tf.keras.Input(shape=(self.img_size, self.img_size, 3))
        
        # Data augmentation (only during training)
        augmentation = self.create_robust_augmentation()
        x = augmentation(inputs)
        
        # Base model
        x = base_model(x, training=False)
        
        # Custom head
        x = tf.keras.layers.GlobalAveragePooling2D()(x)
        x = tf.keras.layers.BatchNormalization()(x)
        x = tf.keras.layers.Dropout(0.3)(x)
        
        x = tf.keras.layers.Dense(256, activation='relu')(x)
        x = tf.keras.layers.BatchNormalization()(x)
        x = tf.keras.layers.Dropout(0.4)(x)
        
        x = tf.keras.layers.Dense(128, activation='relu')(x)
        x = tf.keras.layers.BatchNormalization()(x)
        x = tf.keras.layers.Dropout(0.4)(x)
        
        # Output layer
        outputs = tf.keras.layers.Dense(len(self.class_names), activation='softmax')(x)
        
        model = tf.keras.Model(inputs=inputs, outputs=outputs)
        
        return model
    
    def train(self, epochs=30):
        """Train the model with advanced callbacks"""
        
        # Prepare data
        train_data, val_data, class_weights = self.prepare_dataset()
        
        # Build model
        self.model = self.build_model()
        self.model.summary()
        
        # Compile
        self.model.compile(
            optimizer=tf.keras.optimizers.Adam(learning_rate=0.001),
            loss='sparse_categorical_crossentropy',
            metrics=['accuracy']
        )
        
        # Advanced callbacks
        callbacks = [
            tf.keras.callbacks.EarlyStopping(
                monitor='val_loss',
                patience=5,
                restore_best_weights=True,
                verbose=1
            ),
            
            tf.keras.callbacks.ReduceLROnPlateau(
                monitor='val_loss',
                factor=0.5,
                patience=3,
                min_lr=1e-7,
                verbose=1
            ),
            
            tf.keras.callbacks.ModelCheckpoint(
                'best_potato_model.keras',
                monitor='val_accuracy',
                save_best_only=True,
                verbose=1
            )
        ]
        
        # Train
        history = self.model.fit(
            train_data,
            validation_data=val_data,
            epochs=epochs,
            callbacks=callbacks,
            class_weight=class_weights,
            verbose=1
        )
        
        return history
    
    def plot_training_history(self, history):
        """Plot training history"""
        fig, axes = plt.subplots(1, 2, figsize=(12, 4))
        
        # Plot accuracy
        axes[0].plot(history.history['accuracy'], label='Train Accuracy')
        axes[0].plot(history.history['val_accuracy'], label='Val Accuracy')
        axes[0].set_title('Model Accuracy')
        axes[0].set_xlabel('Epoch')
        axes[0].set_ylabel('Accuracy')
        axes[0].legend()
        axes[0].grid(True)
        
        # Plot loss
        axes[1].plot(history.history['loss'], label='Train Loss')
        axes[1].plot(history.history['val_loss'], label='Val Loss')
        axes[1].set_title('Model Loss')
        axes[1].set_xlabel('Epoch')
        axes[1].set_ylabel('Loss')
        axes[1].legend()
        axes[1].grid(True)
        
        plt.tight_layout()
        plt.savefig('training_history.png', dpi=300, bbox_inches='tight')
        plt.show()
    
    def save_model(self, path='potato_disease_model_final.keras'):
        """Save the trained model"""
        self.model.save(path)
        print(f"Model saved to {path}")
        
        # Also save in H5 format
        self.model.save('potato_disease_model_final.h5')
        print(f"Model also saved as H5 format: potato_disease_model_final.h5")
        
        # Save class names
        with open('class_names.json', 'w') as f:
            json.dump(self.class_names, f)
        print(f"Class names saved to class_names.json")

# ==================== PART 2: MAIN TRAINING SCRIPT ====================

def main():
    """Main training function"""
    
    print("=" * 60)
    print("🌿 POTATO DISEASE DETECTION MODEL TRAINING")
    print("=" * 60)
    
    # Configure paths
    DATASET_PATH = r"D:\Machine Learning\PotatoDiseasePredictorProject\Dataset"
    IMG_SIZE = 224
    EPOCHS = 30
    
    # Check if dataset exists
    if not os.path.exists(DATASET_PATH):
        print(f"❌ Dataset path not found: {DATASET_PATH}")
        print("Please update the DATASET_PATH variable with correct path")
        return
    
    print(f"\n📂 Dataset path: {DATASET_PATH}")
    print(f"🖼️  Image size: {IMG_SIZE}x{IMG_SIZE}")
    print(f"🔄 Epochs: {EPOCHS}")
    
    # Initialize trainer
    print("\n🚀 Initializing model trainer...")
    trainer = RobustPotatoDiseaseModel(
        dataset_path=DATASET_PATH,
        img_size=IMG_SIZE
    )
    
    # Train model
    print("\n🎯 Starting training...")
    print("=" * 60)
    history = trainer.train(epochs=EPOCHS)
    
    # Plot training history
    print("\n📊 Plotting training history...")
    trainer.plot_training_history(history)
    
    # Save model
    print("\n💾 Saving model...")
    trainer.save_model('potato_disease_model_final.keras')
    
    # Print final metrics
    print("\n" + "=" * 60)
    print("✅ TRAINING COMPLETED SUCCESSFULLY!")
    print("=" * 60)
    print(f"Final Training Accuracy: {history.history['accuracy'][-1]:.4f}")
    print(f"Final Validation Accuracy: {history.history['val_accuracy'][-1]:.4f}")
    print(f"Best Validation Accuracy: {max(history.history['val_accuracy']):.4f}")
    print("=" * 60)
    print("\n📁 Model files saved:")
    print("   - best_potato_model.keras")
    print("   - potato_disease_model_final.keras")
    print("   - potato_disease_model_final.h5")
    print("   - class_names.json")
    print("   - training_history.png")
    print("\n✨ You can now use this model for predictions!")

if __name__ == "__main__":
    main()