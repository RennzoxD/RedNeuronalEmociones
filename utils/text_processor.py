from transformers import pipeline

class TextSentimentAnalyzer:
    def __init__(self):
        # Modelo preentrenado en español
        self.analyzer = pipeline(
            "sentiment-analysis",
            model="finiteautomata/beto-sentiment-analysis",
            device=-1  # CPU
        )
        
        self.emotion_map = {
            'POS': 'Positivo',
            'NEU': 'Neutral',
            'NEG': 'Negativo'
        }
    
    def analyze(self, text):
        """Analiza sentimiento de texto"""
        try:
            if not text or len(text.strip()) < 3:
                return {'error': 'Texto muy corto'}
            
            result = self.analyzer(text[:512])[0]  # Limitar a 512 caracteres
            
            label = result['label']
            score = result['score'] * 100
            
            return {
                'emotion': self.emotion_map.get(label, label),
                'confidence': round(score, 2),
                'distribution': {
                    self.emotion_map.get(label, label): round(score, 2),
                    'Otros': round(100 - score, 2)
                }
            }
        except Exception as e:
            return {'error': str(e)}