import librosa
import numpy as np
import os

class AudioEmotionDetector:
    def __init__(self):
        self.emotions = ['Neutral', 'Feliz', 'Triste', 'Enojado', 'Sorpresa']
    
    def extract_features(self, audio_path):
        """Extrae características de audio"""
        try:
            # Cargar audio con librosa (soporta más formatos)
            y, sr = librosa.load(audio_path, sr=22050, duration=5)
            
            if len(y) == 0:
                return None
            
            # Características básicas
            mfcc = np.mean(librosa.feature.mfcc(y=y, sr=sr, n_mfcc=13), axis=1)
            chroma = np.mean(librosa.feature.chroma_stft(y=y, sr=sr), axis=1)
            mel = np.mean(librosa.feature.melspectrogram(y=y, sr=sr), axis=1)
            
            # Concatenar
            features = np.concatenate([mfcc, chroma, mel])
            return features
            
        except Exception as e:
            print(f"Error extracting features: {e}")
            return None
    
    def analyze(self, audio_path):
        """Analiza emoción en audio (análisis básico por energía y pitch)"""
        try:
            # Verificar que el archivo existe
            if not os.path.exists(audio_path):
                return {'error': 'Archivo de audio no encontrado'}
            
            # Cargar audio
            y, sr = librosa.load(audio_path, sr=22050, duration=5)
            
            if len(y) == 0:
                return {'error': 'Audio vacío'}
            
            # Energía promedio (RMS)
            rms = librosa.feature.rms(y=y)
            energy = np.mean(rms)
            
            # Tasa de cruce por cero (indica tonos altos/bajos)
            zcr = np.mean(librosa.feature.zero_crossing_rate(y))
            
            # Análisis espectral
            spectral_centroid = np.mean(librosa.feature.spectral_centroid(y=y, sr=sr))
            
            # Lógica de clasificación mejorada
            if energy > 0.08 and spectral_centroid > 2000:
                emotion = 'Feliz'
                confidence = min(75 + (energy * 100), 95)
            elif energy > 0.10 and zcr > 0.15:
                emotion = 'Enojado'
                confidence = min(70 + (energy * 80), 92)
            elif energy < 0.02 or spectral_centroid < 1000:
                emotion = 'Triste'
                confidence = min(65 + (1 - energy) * 50, 88)
            elif zcr > 0.12 and energy > 0.05:
                emotion = 'Sorpresa'
                confidence = min(68 + (zcr * 200), 90)
            else:
                emotion = 'Neutral'
                confidence = 60
            
            # Crear distribución
            distribution = {emotion: round(confidence, 2)}
            remaining = round(100 - confidence, 2)
            
            # Agregar probabilidades para otras emociones
            other_emotions = [e for e in self.emotions if e != emotion]
            for e in other_emotions:
                distribution[e] = round(remaining / len(other_emotions), 2)
            
            return {
                'emotion': emotion,
                'confidence': round(confidence, 2),
                'distribution': distribution,
                'audio_info': {
                    'energia': round(float(energy), 4),
                    'centroide_espectral': round(float(spectral_centroid), 2),
                    'duracion_segundos': round(len(y) / sr, 2)
                }
            }
            
        except Exception as e:
            print(f"Error en análisis de audio: {e}")
            import traceback
            traceback.print_exc()
            return {'error': f'Error procesando audio: {str(e)}'}