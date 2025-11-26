// ========================================
// VARIABLES GLOBALES
// ========================================
let cameraStream = null;
let mediaRecorder = null;
let audioChunks = [];
let isRecording = false;

// ========================================
// TABS - NAVEGACIÓN
// ========================================
document.querySelectorAll('.tab-btn').forEach(btn => {
    btn.addEventListener('click', () => {
        // Limpiar contenido anterior
        resetAll();
        
        // Actualizar tabs activos
        document.querySelectorAll('.tab-btn').forEach(b => b.classList.remove('active'));
        btn.classList.add('active');
        
        // Mostrar contenido correspondiente
        const tabId = btn.dataset.tab;
        document.querySelectorAll('.tab-content').forEach(content => {
            content.classList.remove('active');
        });
        document.getElementById(`${tabId}-content`).classList.add('active');
    });
});

// ========================================
// IMAGEN - UPLOAD
// ========================================
const imageUploadZone = document.getElementById('imageUploadZone');
const imageInput = document.getElementById('imageInput');
const imagePreview = document.getElementById('imagePreview');
const previewImg = document.getElementById('previewImg');
const analyzeImageBtn = document.getElementById('analyzeImageBtn');

// Click en zona de upload
imageUploadZone.addEventListener('click', () => imageInput.click());

// Cambio de archivo
imageInput.addEventListener('change', (e) => {
    const file = e.target.files[0];
    if (file) {
        displayImagePreview(file);
    }
});

// Drag & Drop
imageUploadZone.addEventListener('dragover', (e) => {
    e.preventDefault();
    imageUploadZone.classList.add('dragover');
});

imageUploadZone.addEventListener('dragleave', () => {
    imageUploadZone.classList.remove('dragover');
});

imageUploadZone.addEventListener('drop', (e) => {
    e.preventDefault();
    imageUploadZone.classList.remove('dragover');
    
    const file = e.dataTransfer.files[0];
    if (file && file.type.startsWith('image/')) {
        displayImagePreview(file);
    }
});

function displayImagePreview(file) {
    const reader = new FileReader();
    reader.onload = (e) => {
        previewImg.src = e.target.result;
        imageUploadZone.style.display = 'none';
        imagePreview.style.display = 'block';
        analyzeImageBtn.style.display = 'block';
    };
    reader.readAsDataURL(file);
}

function clearImage() {
    imageInput.value = '';
    imageUploadZone.style.display = 'flex';
    imagePreview.style.display = 'none';
    analyzeImageBtn.style.display = 'none';
    hideResults();
}

async function analyzeImage() {
    const file = imageInput.files[0];
    if (!file) return;
    
    const formData = new FormData();
    formData.append('image', file);
    
    showLoading();
    
    try {
        const response = await fetch('/analyze/image', {
            method: 'POST',
            body: formData
        });
        
        const data = await response.json();
        
        if (data.error) {
            alert('Error: ' + data.error);
            hideLoading();
            return;
        }
        
        displayResults(data, data.image_url);
    } catch (error) {
        console.error('Error:', error);
        alert('Error al analizar la imagen');
        hideLoading();
    }
}

// ========================================
// CÁMARA
// ========================================
const cameraVideo = document.getElementById('cameraVideo');
const cameraCanvas = document.getElementById('cameraCanvas');
const capturedImage = document.getElementById('capturedImage');
const startCameraBtn = document.getElementById('startCameraBtn');
const captureBtn = document.getElementById('captureBtn');
const stopCameraBtn = document.getElementById('stopCameraBtn');
const analyzeCameraBtn = document.getElementById('analyzeCameraBtn');

async function startCamera() {
    try {
        cameraStream = await navigator.mediaDevices.getUserMedia({ 
            video: { width: 640, height: 480 } 
        });
        
        cameraVideo.srcObject = cameraStream;
        cameraVideo.style.display = 'block';
        capturedImage.style.display = 'none';
        
        startCameraBtn.style.display = 'none';
        captureBtn.style.display = 'inline-flex';
        stopCameraBtn.style.display = 'inline-flex';
        analyzeCameraBtn.style.display = 'none';
        
    } catch (error) {
        console.error('Error accessing camera:', error);
        alert('No se pudo acceder a la cámara. Verifica los permisos.');
    }
}

function capturePhoto() {
    const canvas = cameraCanvas;
    const video = cameraVideo;
    
    canvas.width = video.videoWidth;
    canvas.height = video.videoHeight;
    
    const ctx = canvas.getContext('2d');
    ctx.drawImage(video, 0, 0);
    
    const imageDataUrl = canvas.toDataURL('image/jpeg');
    capturedImage.src = imageDataUrl;
    
    cameraVideo.style.display = 'none';
    capturedImage.style.display = 'block';
    
    captureBtn.style.display = 'none';
    stopCameraBtn.style.display = 'none';
    analyzeCameraBtn.style.display = 'inline-flex';
    startCameraBtn.style.display = 'inline-flex';
    startCameraBtn.textContent = 'Tomar Otra';
    
    // Detener stream
    if (cameraStream) {
        cameraStream.getTracks().forEach(track => track.stop());
        cameraStream = null;
    }
}

function stopCamera() {
    if (cameraStream) {
        cameraStream.getTracks().forEach(track => track.stop());
        cameraStream = null;
    }
    
    cameraVideo.style.display = 'block';
    capturedImage.style.display = 'none';
    
    startCameraBtn.style.display = 'inline-flex';
    startCameraBtn.textContent = 'Iniciar Cámara';
    captureBtn.style.display = 'none';
    stopCameraBtn.style.display = 'none';
    analyzeCameraBtn.style.display = 'none';
    
    hideResults();
}

async function analyzeCameraImage() {
    const imageData = capturedImage.src;
    
    showLoading();
    
    try {
        const response = await fetch('/analyze/image', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ image_data: imageData })
        });
        
        const data = await response.json();
        
        if (data.error) {
            alert('Error: ' + data.error);
            hideLoading();
            return;
        }
        
        displayResults(data, imageData);
    } catch (error) {
        console.error('Error:', error);
        alert('Error al analizar la imagen');
        hideLoading();
    }
}

// ========================================
// AUDIO - GRABACIÓN
// ========================================
const audioIcon = document.getElementById('audioIcon');
const audioText = document.getElementById('audioText');
const audioVisualizer = document.getElementById('audioVisualizer');
const recordBtn = document.getElementById('recordBtn');
const analyzeAudioBtn = document.getElementById('analyzeAudioBtn');

async function toggleRecording() {
    if (!isRecording) {
        await startRecording();
    } else {
        stopRecording();
    }
}

async function startRecording() {
    try {
        const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
        
        mediaRecorder = new MediaRecorder(stream);
        audioChunks = [];
        
        mediaRecorder.ondataavailable = (event) => {
            audioChunks.push(event.data);
        };
        
        mediaRecorder.onstop = () => {
            const audioBlob = new Blob(audioChunks, { type: 'audio/wav' });
            window.recordedAudioBlob = audioBlob;
            
            // Mostrar botón de análisis
            analyzeAudioBtn.style.display = 'inline-flex';
        };
        
        mediaRecorder.start();
        isRecording = true;
        
        // UI changes
        audioIcon.classList.add('recording');
        audioText.textContent = 'Grabando...';
        audioVisualizer.style.display = 'flex';
        recordBtn.innerHTML = `
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                <rect x="6" y="6" width="12" height="12"></rect>
            </svg>
            Detener Grabación
        `;
        recordBtn.style.background = 'linear-gradient(135deg, #ef4444 0%, #dc2626 100%)';
        
    } catch (error) {
        console.error('Error accessing microphone:', error);
        alert('No se pudo acceder al micrófono. Verifica los permisos.');
    }
}

function stopRecording() {
    if (mediaRecorder && mediaRecorder.state !== 'inactive') {
        mediaRecorder.stop();
        mediaRecorder.stream.getTracks().forEach(track => track.stop());
    }
    
    isRecording = false;
    
    // UI changes
    audioIcon.classList.remove('recording');
    audioText.textContent = 'Grabación finalizada';
    audioVisualizer.style.display = 'none';
    recordBtn.innerHTML = `
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <circle cx="12" cy="12" r="10"></circle>
        </svg>
        Grabar Nuevamente
    `;
    recordBtn.style.background = 'linear-gradient(135deg, var(--primary) 0%, var(--secondary) 100%)';
}

async function analyzeAudio() {
    if (!window.recordedAudioBlob) {
        alert('No hay audio grabado');
        return;
    }
    
    showLoading();
    
    const formData = new FormData();
    formData.append('audio', window.recordedAudioBlob, 'recording.wav');
    
    try {
        const response = await fetch('/analyze/audio', {
            method: 'POST',
            body: formData
        });
        
        const data = await response.json();
        
        if (data.error) {
            alert('Error: ' + data.error);
            hideLoading();
            return;
        }
        
        displayResults(data);
    } catch (error) {
        console.error('Error:', error);
        alert('Error al analizar el audio');
        hideLoading();
    }
}

// ========================================
// TEXTO - ANÁLISIS
// ========================================
const textInput = document.getElementById('textInput');
const analyzeTextBtn = document.getElementById('analyzeTextBtn');

function clearText() {
    textInput.value = '';
    hideResults();
}

async function analyzeText() {
    const text = textInput.value.trim();
    
    if (!text) {
        alert('Por favor, escribe un texto para analizar');
        return;
    }
    
    showLoading();
    
    try {
        const response = await fetch('/analyze/text', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ text })
        });
        
        const data = await response.json();
        
        if (data.error) {
            alert('Error: ' + data.error);
            hideLoading();
            return;
        }
        
        displayResults(data);
    } catch (error) {
        console.error('Error:', error);
        alert('Error al analizar el texto');
        hideLoading();
    }
}

// ========================================
// RESULTADOS
// ========================================
function displayResults(data, imageUrl = null) {
    hideLoading();
    
    const resultsEmpty = document.getElementById('resultsEmpty');
    const resultsContent = document.getElementById('resultsContent');
    const resultEmotion = document.getElementById('resultEmotion');
    const resultConfidence = document.getElementById('resultConfidence');
    const distributionBars = document.getElementById('distributionBars');
    const resultImage = document.getElementById('resultImage');
    const analyzedImage = document.getElementById('analyzedImage');
    
    // Ocultar empty state
    resultsEmpty.style.display = 'none';
    resultsContent.style.display = 'block';
    
    // Mostrar emoción principal
    resultEmotion.textContent = data.emotion;
    resultConfidence.textContent = `${data.confidence}% confianza`;
    
    // Crear barras de distribución
    distributionBars.innerHTML = '';
    
    if (data.distribution) {
        // Ordenar por valor descendente
        const sorted = Object.entries(data.distribution)
            .sort((a, b) => b[1] - a[1])
            .slice(0, 5); // Top 5
        
        sorted.forEach(([emotion, value]) => {
            const barDiv = document.createElement('div');
            barDiv.className = 'distribution-bar';
            barDiv.innerHTML = `
                <div class="distribution-bar-header">
                    <span class="distribution-bar-name">${emotion}</span>
                    <span class="distribution-bar-value">${value.toFixed(2)}%</span>
                </div>
                <div class="distribution-bar-track">
                    <div class="distribution-bar-fill" style="width: ${value}%"></div>
                </div>
            `;
            distributionBars.appendChild(barDiv);
        });
    }
    
    // Mostrar imagen si existe
    if (imageUrl) {
        analyzedImage.src = imageUrl;
        resultImage.style.display = 'block';
    } else {
        resultImage.style.display = 'none';
    }
}

function showLoading() {
    document.getElementById('resultsEmpty').style.display = 'none';
    document.getElementById('resultsContent').style.display = 'none';
    document.getElementById('loadingSpinner').style.display = 'flex';
}

function hideLoading() {
    document.getElementById('loadingSpinner').style.display = 'none';
}

function hideResults() {
    document.getElementById('resultsEmpty').style.display = 'flex';
    document.getElementById('resultsContent').style.display = 'none';
    document.getElementById('loadingSpinner').style.display = 'none';
}

// ========================================
// RESET
// ========================================
function resetAll() {
    // Imagen
    clearImage();
    
    // Cámara
    if (cameraStream) {
        stopCamera();
    }
    
    // Audio
    if (isRecording) {
        stopRecording();
    }
    audioIcon.classList.remove('recording');
    audioText.textContent = 'Haz clic para grabar';
    audioVisualizer.style.display = 'none';
    recordBtn.innerHTML = `
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <circle cx="12" cy="12" r="10"></circle>
        </svg>
        Iniciar Grabación
    `;
    recordBtn.style.background = 'linear-gradient(135deg, var(--primary) 0%, var(--secondary) 100%)';
    analyzeAudioBtn.style.display = 'none';
    window.recordedAudioBlob = null;
    
    // Texto
    clearText();
    
    // Resultados
    hideResults();
}

// ========================================
// INICIALIZACIÓN
// ========================================
document.addEventListener('DOMContentLoaded', () => {
    console.log('Detector de Emociones Multimodal v2.0 cargado');
});