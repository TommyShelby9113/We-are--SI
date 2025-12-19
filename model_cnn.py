# model_cnn.py
import tensorflow as tf
from tensorflow.keras import layers, models, callbacks
from tensorflow.keras.preprocessing.image import ImageDataGenerator
import numpy as np
import matplotlib.pyplot as plt

def create_cnn_model(input_shape=(224, 224, 3), num_classes=6):
    """
    ایجاد مدل CNN پیشرفته برای تشخیص سرطان پوست
    """
    model = models.Sequential([
        # بلوک کانولوشن اول
        layers.Conv2D(32, (3, 3), activation='relu', padding='same', input_shape=input_shape),
        layers.BatchNormalization(),
        layers.Conv2D(32, (3, 3), activation='relu', padding='same'),
        layers.BatchNormalization(),
        layers.MaxPooling2D((2, 2)),
        layers.Dropout(0.25),
        
        # بلوک کانولوشن دوم
        layers.Conv2D(64, (3, 3), activation='relu', padding='same'),
        layers.BatchNormalization(),
        layers.Conv2D(64, (3, 3), activation='relu', padding='same'),
        layers.BatchNormalization(),
        layers.MaxPooling2D((2, 2)),
        layers.Dropout(0.25),
        
        # بلوک کانولوشن سوم
        layers.Conv2D(128, (3, 3), activation='relu', padding='same'),
        layers.BatchNormalization(),
        layers.Conv2D(128, (3, 3), activation='relu', padding='same'),
        layers.BatchNormalization(),
        layers.MaxPooling2D((2, 2)),
        layers.Dropout(0.25),
        
        # بلوک کانولوشن چهارم
        layers.Conv2D(256, (3, 3), activation='relu', padding='same'),
        layers.BatchNormalization(),
        layers.Conv2D(256, (3, 3), activation='relu', padding='same'),
        layers.BatchNormalization(),
        layers.MaxPooling2D((2, 2)),
        layers.Dropout(0.25),
        
        # لایه‌های Fully Connected
        layers.Flatten(),
        layers.Dense(512, activation='relu'),
        layers.BatchNormalization(),
        layers.Dropout(0.5),
        layers.Dense(256, activation='relu'),
        layers.BatchNormalization(),
        layers.Dropout(0.3),
        layers.Dense(num_classes, activation='softmax')
    ])
    
    return model

def train_model():
    """
    آموزش مدل CNN با داده‌های سرطان پوست
    """
    # پارامترهای آموزش
    BATCH_SIZE = 32
    EPOCHS = 50
    IMG_SIZE = (224, 224)
    
    # ساخت مدل
    model = create_cnn_model()
    
    # کامپایل مدل
    model.compile(
        optimizer=tf.keras.optimizers.Adam(learning_rate=0.0001),
        loss='categorical_crossentropy',
        metrics=['accuracy', tf.keras.metrics.Precision(), tf.keras.metrics.Recall()]
    )
    
    # نمایش خلاصه مدل
    model.summary()
    
    # Image Data Generator برای Augmentation
    train_datagen = ImageDataGenerator(
        rescale=1./255,
        rotation_range=20,
        width_shift_range=0.2,
        height_shift_range=0.2,
        shear_range=0.2,
        zoom_range=0.2,
        horizontal_flip=True,
        fill_mode='nearest',
        validation_split=0.2  # 20% داده‌ها برای اعتبارسنجی
    )
    
    # بارگذاری داده‌های آموزش (فرض: داده‌ها در پوشه 'data/train' ذخیره شده‌اند)
    train_generator = train_datagen.flow_from_directory(
        'data/train',
        target_size=IMG_SIZE,
        batch_size=BATCH_SIZE,
        class_mode='categorical',
        subset='training'
    )
    
    validation_generator = train_datagen.flow_from_directory(
        'data/train',
        target_size=IMG_SIZE,
        batch_size=BATCH_SIZE,
        class_mode='categorical',
        subset='validation'
    )
    
    # Callback‌ها
    callbacks_list = [
        callbacks.EarlyStopping(
            monitor='val_accuracy',
            patience=10,
            restore_best_weights=True
        ),
        callbacks.ReduceLROnPlateau(
            monitor='val_loss',
            factor=0.5,
            patience=5,
            min_lr=0.00001
        ),
        callbacks.ModelCheckpoint(
            'models/skin_cancer_cnn_best.h5',
            monitor='val_accuracy',
            save_best_only=True
        ),
        callbacks.TensorBoard(
            log_dir='logs/cnn_model',
            histogram_freq=1
        )
    ]
    
    # آموزش مدل
    history = model.fit(
        train_generator,
        steps_per_epoch=train_generator.samples // BATCH_SIZE,
        epochs=EPOCHS,
        validation_data=validation_generator,
        validation_steps=validation_generator.samples // BATCH_SIZE,
        callbacks=callbacks_list,
        verbose=1
    )
    
    # ذخیره مدل نهایی
    model.save('models/skin_cancer_cnn.h5')
    
    # رسم نمودارهای آموزش
    plot_training_history(history)
    
    return model, history

def plot_training_history(history):
    """
    رسم نمودارهای دقت و loss آموزش
    """
    fig, axes = plt.subplots(1, 2, figsize=(15, 5))
    
    # نمودار دقت
    axes[0].plot(history.history['accuracy'], label='دقت آموزش')
    axes[0].plot(history.history['val_accuracy'], label='دقت اعتبارسنجی')
    axes[0].set_title('نمودار دقت مدل')
    axes[0].set_xlabel('دوره')
    axes[0].set_ylabel('دقت')
    axes[0].legend()
    axes[0].grid(True)
    
    # نمودار Loss
    axes[1].plot(history.history['loss'], label='Loss آموزش')
    axes[1].plot(history.history['val_loss'], label='Loss اعتبارسنجی')
    axes[1].set_title('نمودار Loss مدل')
    axes[1].set_xlabel('دوره')
    axes[1].set_ylabel('Loss')
    axes[1].legend()
    axes[1].grid(True)
    
    plt.tight_layout()
    plt.savefig('models/training_history.png', dpi=300, bbox_inches='tight')
    plt.show()

def evaluate_model(model, test_dir='data/test'):
    """
    ارزیابی مدل روی داده‌های تست
    """
    test_datagen = ImageDataGenerator(rescale=1./255)
    
    test_generator = test_datagen.flow_from_directory(
        test_dir,
        target_size=(224, 224),
        batch_size=32,
        class_mode='categorical',
        shuffle=False
    )
    
    # ارزیابی مدل
    evaluation = model.evaluate(test_generator)
    
    print("\nنتایج ارزیابی روی داده‌های تست:")
    print(f"Loss: {evaluation[0]:.4f}")
    print(f"Accuracy: {evaluation[1]*100:.2f}%")
    print(f"Precision: {evaluation[2]*100:.2f}%")
    print(f"Recall: {evaluation[3]*100:.2f}%")
    
    # پیش‌بینی روی داده‌های تست
    predictions = model.predict(test_generator)
    predicted_classes = np.argmax(predictions, axis=1)
    true_classes = test_generator.classes
    
    # گزارش طبقه‌بندی
    from sklearn.metrics import classification_report, confusion_matrix
    import seaborn as sns
    
    class_names = list(test_generator.class_indices.keys())
    
    print("\nگزارش طبقه‌بندی:")
    print(classification_report(true_classes, predicted_classes, target_names=class_names))
    
    # ماتریس درهم‌ریختگی
    cm = confusion_matrix(true_classes, predicted_classes)
    plt.figure(figsize=(10, 8))
    sns.heatmap(cm, annot=True, fmt='d', cmap='Blues', 
                xticklabels=class_names, yticklabels=class_names)
    plt.title('ماتریس درهم‌ریختگی')
    plt.ylabel('برچسب واقعی')
    plt.xlabel('برچسب پیش‌بینی‌شده')
    plt.tight_layout()
    plt.savefig('models/confusion_matrix.png', dpi=300, bbox_inches='tight')
    plt.show()

if __name__ == '__main__':
    # ایجاد پوشه‌های مورد نیاز
    import os
    os.makedirs('models', exist_ok=True)
    os.makedirs('data/train', exist_ok=True)
    os.makedirs('data/test', exist_ok=True)
    
    print("ایجاد و آموزش مدل CNN برای تشخیص سرطان پوست...")
    print("=" * 60)
    
    # آموزش مدل
    model, history = train_model()
    
    # ارزیابی مدل (اگر داده تست موجود باشد)
    if os.path.exists('data/test'):
        evaluate_model(model)