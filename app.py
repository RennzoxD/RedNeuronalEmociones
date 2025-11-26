from flask import Flask, render_template, request, jsonify
import os
from werkzeug.utils import secure_filename
import base64
from utils.image_processor import ImageEmotionDetector
from utils.text_processor import TextSentimentAnalyzer
from utils.audio_processor import AudioEmotionDetector

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = 'static/uploads'
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max

# Crear carpeta uploads si no existe
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

# Inicializar detectores
print("🔄 Cargando modelos...")
try:
    image_detector = ImageEmotionDetector('modelo_emociones.h5')
    print("✅ Modelo de imágenes cargado")
except Exception as e:
    print(f"❌ Error cargando modelo de imágenes: {e}")
    image_detector = None

try:
    text_analyzer = TextSentimentAnalyzer()
    print("✅ Modelo de texto cargado")
except Exception as e:
    print(f"⚠️ Error cargando modelo de texto: {e}")
    text_analyzer = None

try:
    audio_detector = AudioEmotionDetector()
    print("✅ Procesador de audio cargado")
except Exception as e:
    print(f"⚠️ Error cargando procesador de audio: {e}")
    audio_detector = None

print("🚀 Aplicación lista!")

ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'wav', 'mp3', 'ogg'}

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@app.route('/')
def index():
    return render_template('index.html')


@app.route('/analyze/image', methods=['POST'])
def analyze_image():
    """Analiza imagen subida o capturada de cámara"""
    if not image_detector:
        return jsonify({'error': 'Modelo de imágenes no disponible'}), 500
    
    try:
        filepath = None
        filename = None
        
        # OPCIÓN 1: FormData con image_data (cámara)
        if request.form.get('image_data'):
            image_data = request.form['image_data'].split(',')[1]
            image_bytes = base64.b64decode(image_data)
            filename = 'camera_capture.jpg'
            filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            with open(filepath, 'wb') as f:
                f.write(image_bytes)
        
        # OPCIÓN 2: Archivo subido
        elif 'image' in request.files:
            file = request.files['image']
            if file and allowed_file(file.filename):
                filename = secure_filename(file.filename)
                filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
                file.save(filepath)
            else:
                return jsonify({'error': 'Archivo no válido'}), 400
        
        else:
            return jsonify({'error': 'No se recibió imagen'}), 400
        
        # Analizar
        result = image_detector.detect_emotion(filepath)
        result['image_url'] = f'/static/uploads/{filename}'
        
        return jsonify(result)
        
    except Exception as e:
        print(f"Error en analyze_image: {e}")
        import traceback
        traceback.print_exc()
        return jsonify({'error': str(e)}), 500

@app.route('/analyze/text', methods=['POST'])
def analyze_text():
    """Analiza sentimiento de texto"""
    if not text_analyzer:
        return jsonify({'error': 'Modelo de texto no disponible'}), 500
    
    try:
        data = request.get_json()
        text = data.get('text', '')
        
        if not text:
            return jsonify({'error': 'No se recibió texto'}), 400
        
        result = text_analyzer.analyze(text)
        return jsonify(result)
        
    except Exception as e:
        print(f"Error en analyze_text: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/analyze/audio', methods=['POST'])
def analyze_audio():
    """Analiza emoción en audio"""
    if not audio_detector:
        return jsonify({'error': 'Procesador de audio no disponible'}), 500
    
    try:
        if 'audio' not in request.files:
            return jsonify({'error': 'No se recibió audio'}), 400
        
        file = request.files['audio']
        if file:
            filename = secure_filename(file.filename)
            filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            file.save(filepath)
            
            result = audio_detector.analyze(filepath)
            return jsonify(result)
        else:
            return jsonify({'error': 'Archivo de audio no válido'}), 400
            
    except Exception as e:
        print(f"Error en analyze_audio: {e}")
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)