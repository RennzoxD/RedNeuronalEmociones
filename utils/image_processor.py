import cv2
import numpy as np
import tensorflow as tf
from tensorflow import keras
import os

class ImageEmotionDetector:
    def __init__(self, model_path='modelo_emociones.h5'):
        self.model = keras.models.load_model(model_path)
        self.emotions = ['Enojado', 'Disgusto', 'Miedo', 'Feliz', 'Neutral', 'Triste', 'Sorpresa']
        self.img_size = (48, 48)
        
    def detect_emotion(self, image_path):
        """Detecta emoción en una imagen"""
        try:
            # Cargar y preprocesar imagen
            img = cv2.imread(image_path, cv2.IMREAD_GRAYSCALE)
            if img is None:
                return {'error': 'No se pudo cargar la imagen'}
            
            # Redimensionar
            img = cv2.resize(img, self.img_size)
            img = img.astype('float32') / 255.0
            img = keras.preprocessing.image.img_to_array(img)
            img = np.expand_dims(img, axis=0)
            
            # Predecir
            predictions = self.model.predict(img, verbose=0)[0]
            
            # Crear distribución
            distribution = {
                emotion: float(prob * 100) 
                for emotion, prob in zip(self.emotions, predictions)
            }
            
            # Emoción dominante
            max_idx = np.argmax(predictions)
            emotion = self.emotions[max_idx]
            confidence = float(predictions[max_idx] * 100)
            
            return {
                'emotion': emotion,
                'confidence': round(confidence, 2),
                'distribution': {k: round(v, 2) for k, v in distribution.items()}
            }
            
        except Exception as e:
            return {'error': str(e)}
    
    def detect_from_camera_frame(self, frame):
        """Detecta emoción en un frame de cámara"""
        # Convertir a escala de grises
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        
        # Detectar rostro (opcional pero recomendado)
        face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
        faces = face_cascade.detectMultiScale(gray, 1.3, 5)
        
        if len(faces) > 0:
            (x, y, w, h) = faces[0]
            roi = gray[y:y+h, x:x+w]
            roi = cv2.resize(roi, self.img_size)
        else:
            roi = cv2.resize(gray, self.img_size)
        
        roi = roi.astype('float32') / 255.0
        roi = keras.preprocessing.image.img_to_array(roi)
        roi = np.expand_dims(roi, axis=0)
        
        predictions = self.model.predict(roi, verbose=0)[0]
        max_idx = np.argmax(predictions)
        
        return {
            'emotion': self.emotions[max_idx],
            'confidence': round(float(predictions[max_idx] * 100), 2)
        }