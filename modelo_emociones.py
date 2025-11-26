import os
import matplotlib.pyplot as plt
import numpy as np
from tensorflow.keras.preprocessing.image import ImageDataGenerator, load_img, img_to_array
from tensorflow.keras.models import Sequential, load_model
from tensorflow.keras.layers import Conv2D, MaxPooling2D, Flatten, Dense, Dropout, BatchNormalization, GlobalAveragePooling2D
from tensorflow.keras.optimizers import Adam
from tensorflow.keras.utils import plot_model
from tensorflow.keras.callbacks import EarlyStopping, ReduceLROnPlateau, ModelCheckpoint  # ✅ Agregado ModelCheckpoint

# Rutas
base_dir = 'fer2013'
train_dir = os.path.join(base_dir, 'train')
test_dir = os.path.join(base_dir, 'test')
modelo_path = 'modelo_final.h5'

# Tamaño de imágenes y parámetros mejorados
img_width, img_height = 48, 48
batch_size = 64
epochs = 20  # Aumentado para mejor entrenamiento

# Preprocesamiento MEJORADO con Data Augmentation
train_datagen = ImageDataGenerator(
    rescale=1./255,
    rotation_range=30,        # ✅ Aumentado
    width_shift_range=0.3,    # ✅ Aumentado
    height_shift_range=0.3,   # ✅ Aumentado
    horizontal_flip=True,
    zoom_range=0.3,          # ✅ Aumentado
    shear_range=0.2,
    brightness_range=[0.7, 1.3],  # ✅ NUEVO
    fill_mode='nearest'
)

test_datagen = ImageDataGenerator(rescale=1./255)

train_generator = train_datagen.flow_from_directory(
    train_dir,
    target_size=(img_width, img_height),
    batch_size=batch_size,
    color_mode='grayscale',
    class_mode='categorical'
)

test_generator = test_datagen.flow_from_directory(
    test_dir,
    target_size=(img_width, img_height),
    batch_size=batch_size,
    color_mode='grayscale',
    class_mode='categorical'
)

# Crear modelo CNN MEJORADO si no existe ya entrenado
if os.path.exists(modelo_path):
    print("🔁 Cargando modelo entrenado...")
    model = load_model(modelo_path)
    history = None  # No hay historial si solo cargamos
else:
    print("🧠 Entrenando nuevo modelo MEJORADO...")
    
    
    model = Sequential([
        # Bloque 1 - MÁS FILTROS
        Conv2D(64, (3, 3), activation='relu', padding='same', input_shape=(img_width, img_height, 1)),
        BatchNormalization(),
        Conv2D(64, (3, 3), activation='relu', padding='same'),
        BatchNormalization(),
        MaxPooling2D(2, 2),
        Dropout(0.3),
        
        # Bloque 2
        Conv2D(128, (3, 3), activation='relu', padding='same'),
        BatchNormalization(),
        Conv2D(128, (3, 3), activation='relu', padding='same'),
        BatchNormalization(),
        MaxPooling2D(2, 2),
        Dropout(0.3),
        
        # Bloque 3
        Conv2D(256, (3, 3), activation='relu', padding='same'),
        BatchNormalization(),
        Conv2D(256, (3, 3), activation='relu', padding='same'),
        BatchNormalization(),
        MaxPooling2D(2, 2),
        Dropout(0.4),
        
        # Bloque 4 - NUEVO
        Conv2D(512, (3, 3), activation='relu', padding='same'),
        BatchNormalization(),
        MaxPooling2D(2, 2),
        Dropout(0.4),
        
        # CAMBIO: GlobalAveragePooling en lugar de Flatten
        GlobalAveragePooling2D(),
        
        # Capas densas
        Dense(512, activation='relu'),
        BatchNormalization(),
        Dropout(0.5),
        Dense(256, activation='relu'),
        BatchNormalization(),
        Dropout(0.5),
        Dense(7, activation='softmax')
    ])

    # Compilar con learning rate más bajo para mejor convergencia
    model.compile(
        optimizer=Adam(learning_rate=0.001),
        loss='categorical_crossentropy',
        metrics=['accuracy']
    )

    # Callbacks para mejorar el entrenamiento
    early_stopping = EarlyStopping(
        monitor='val_accuracy',
        patience=15,              # ✅ Más paciencia
        restore_best_weights=True,
        verbose=1,
        mode='max'
    )

    reduce_lr = ReduceLROnPlateau(
        monitor='val_loss',
        factor=0.5,               # ✅ Reducir más agresivamente
        patience=5,
        min_lr=0.00001,
        verbose=1
    )

    # ✅ NUEVO: Guardar mejor modelo automáticamente
    checkpoint = ModelCheckpoint(
        'modelo_emociones.h5',
        monitor='val_accuracy',
        save_best_only=True,
        mode='max',
        verbose=0
    )

    print("📊 Iniciando entrenamiento...")
    history = model.fit(
        train_generator,
        epochs=epochs,
        validation_data=test_generator,
        callbacks=[early_stopping, reduce_lr, checkpoint],  # ✅ Agregado checkpoint
        verbose=1
    )

    model.save("modelo_emociones.h5")
    print("✅ Modelo guardado como modelo_emociones.h5")

# Evaluar el modelo si fue recién entrenado
if history:
    acc = history.history['accuracy']
    val_acc = history.history['val_accuracy']
    loss = history.history['loss']
    val_loss = history.history['val_loss']
    epochs_range = range(len(acc))

    # Crear carpeta de gráficos si no existe
    if not os.path.exists('graficos'):
        os.makedirs('graficos')

    # Gráfico de precisión MEJORADO
    plt.figure(figsize=(12, 4))
    
    plt.subplot(1, 2, 1)
    plt.plot(epochs_range, acc, label='Entrenamiento', linewidth=2)
    plt.plot(epochs_range, val_acc, label='Validación', linewidth=2)
    plt.legend(loc='lower right')
    plt.title('Precisión del modelo')
    plt.xlabel('Épocas')
    plt.ylabel('Precisión')
    plt.grid(True, alpha=0.3)

    # Gráfico de pérdida MEJORADO
    plt.subplot(1, 2, 2)
    plt.plot(epochs_range, loss, label='Entrenamiento', linewidth=2)
    plt.plot(epochs_range, val_loss, label='Validación', linewidth=2)
    plt.legend(loc='upper right')
    plt.title('Pérdida del modelo')
    plt.xlabel('Épocas')
    plt.ylabel('Pérdida')
    plt.grid(True, alpha=0.3)
    
    plt.tight_layout()
    plt.savefig('graficos/precision.png', dpi=300, bbox_inches='tight')
    plt.close()

    # Gráfico de pérdida por separado (manteniendo compatibilidad)
    plt.figure()
    plt.plot(epochs_range, loss, label='Entrenamiento')
    plt.plot(epochs_range, val_loss, label='Validación')
    plt.legend(loc='upper right')
    plt.title('Pérdida del modelo')
    plt.savefig('graficos/perdida.png')
    plt.close()

    print("📊 Gráficos guardados en carpeta 'graficos/'")

# Evaluar en test
print("📈 Evaluando modelo en datos de test...")
loss, accuracy = model.evaluate(test_generator, verbose=0)
print(f"📈 Precisión final en test: {accuracy * 100:.2f}%")

# Predicción con una imagen nueva (si existe) - MEJORADA
ruta_img = 'predicciones/ejemplo.jpg'  # Puedes colocar aquí tu imagen
if os.path.exists(ruta_img):
    imagen = load_img(ruta_img, target_size=(img_width, img_height), color_mode='grayscale')
    img_array = img_to_array(imagen) / 255.0
    img_array = np.expand_dims(img_array, axis=0)

    prediccion = model.predict(img_array, verbose=0)
    clases = list(train_generator.class_indices.keys())
    
    # Mostrar probabilidades de todas las emociones
    print(f"🖼️ Imagen: {ruta_img}")
    print("📊 Probabilidades por emoción:")
    for i, clase in enumerate(clases):
        probabilidad = prediccion[0][i] * 100
        print(f"   {clase}: {probabilidad:.2f}%")
    
    emocion = clases[np.argmax(prediccion)]
    confianza = np.max(prediccion) * 100
    print(f"😀 Emoción detectada: {emocion} (Confianza: {confianza:.2f}%)")
else:
    print("⚠️ No se encontró la imagen de prueba en 'predicciones/ejemplo.jpg'")

print("\n🎯 Mejoras implementadas:")
print("✅ Arquitectura más profunda con más capas")
print("✅ BatchNormalization para estabilizar el entrenamiento")
print("✅ Data Augmentation para evitar sobreajuste")
print("✅ Callbacks para optimizar el entrenamiento")
print("✅ Learning rate adaptativo")
print("✅ Más epochs para mejor aprendizaje")
print("✅ Dropout mejorado para regularización")