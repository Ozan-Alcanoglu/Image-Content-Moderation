# app.py
from flask import Flask, request, jsonify
import os
import logging
from logging.handlers import RotatingFileHandler
from datetime import datetime
from werkzeug.utils import secure_filename
from PIL import Image
import traceback

# NudeNet import
try:
    from nudenet import NudeDetector
    NUDENET_AVAILABLE = True
    print("✅ NudeNet başarıyla import edildi")
except ImportError as e:
    print(f"❌ NudeNet import hatası: {e}")
    NUDENET_AVAILABLE = False

# Flask uygulamasını oluştur
app = Flask(__name__)

# Basit Swagger benzeri dokümantasyon
@app.route('/')
def home():
    """Ana sayfa ve API dokümantasyonu"""
    return '''
    <!DOCTYPE html>
    <html>
    <head>
        <title>NSFW Detection API</title>
        <style>
            body { font-family: Arial, sans-serif; margin: 40px; }
            .endpoint { background: #f5f5f5; padding: 20px; margin: 10px 0; border-radius: 5px; }
            code { background: #eee; padding: 2px 5px; border-radius: 3px; }
            .success { color: green; }
            .error { color: red; }
        </style>
    </head>
    <body>
        <h1>🚀 NSFW Detection API</h1>
        <p>NudeNet kullanarak fotoğraf içerik moderasyonu</p>
        
        <div class="endpoint">
            <h2>📊 Sağlık Kontrolü</h2>
            <p><strong>GET</strong> <code>/health</code></p>
            <p>API durumunu kontrol etmek için</p>
            <a href="/health">Test et</a>
        </div>

        <div class="endpoint">
            <h2>🔍 Resim Analizi</h2>
            <p><strong>POST</strong> <code>/analyze</code></p>
            <p>Resmi NSFW içerik açısından analiz eder</p>
            
            <h3>Kullanım:</h3>
            <form action="/analyze" method="post" enctype="multipart/form-data">
                <input type="file" name="image" accept=".jpg,.jpeg,.png,.gif,.bmp,.webp" required>
                <button type="submit">Analiz Et</button>
            </form>

            <h3>cURL Örneği:</h3>
            <code>curl -X POST -F "image=@resminiz.jpg" http://localhost:5000/analyze</code>

            <h3>PowerShell Örneği:</h3>
            <code>Invoke-RestMethod -Uri "http://localhost:5000/analyze" -Method Post -Form @{image = Get-Item "resminiz.jpg"}</code>
        </div>

        <div class="endpoint">
            <h2>📈 İstatistikler</h2>
            <p><strong>GET</strong> <code>/stats</code></p>
            <p>API istatistiklerini görüntüle</p>
            <a href="/stats">Görüntüle</a>
        </div>
    </body>
    </html>
    '''

# Yapılandırma
class Config:
    SECRET_KEY = 'nsfw-api-secret-key-2024'
    UPLOAD_FOLDER = 'uploads'
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16MB
    ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'bmp', 'webp'}
    
    NUDENET_THRESHOLDS = {
        'HIGH_RISK': 0.7,
        'MEDIUM_RISK': 0.5,
        'LOW_RISK': 0.3
    }
    
    UNSAFE_CLASSES = {
        'FEMALE_GENITALIA_EXPOSED', 'MALE_GENITALIA_EXPOSED',
        'FEMALE_BREAST_EXPOSED', 'BUTTOCKS_EXPOSED',
        'ANUS_EXPOSED', 'FEMALE_GENITALIA_COVERED'
    }
    
    LOG_FOLDER = 'logs'
    LOG_FILE = f'nsfw_api_{datetime.now().strftime("%Y%m%d")}.log'

app.config.from_object(Config)

# Loglama ayarı
def setup_logging():
    log_dir = app.config['LOG_FOLDER']
    os.makedirs(log_dir, exist_ok=True)
    
    log_file = os.path.join(log_dir, app.config['LOG_FILE'])
    
    file_handler = RotatingFileHandler(
        log_file, maxBytes=1024*1024, backupCount=10
    )
    file_handler.setLevel(logging.INFO)
    
    formatter = logging.Formatter(
        '%(asctime)s %(levelname)s: %(message)s [in %(pathname)s:%(lineno)d]'
    )
    file_handler.setFormatter(formatter)
    
    app.logger.addHandler(file_handler)
    app.logger.setLevel(logging.INFO)

setup_logging()
logger = app.logger

# NudeNet dedektörü
detector = None
if NUDENET_AVAILABLE:
    try:
        detector = NudeDetector()
        logger.info("✅ NudeNet başarıyla yüklendi")
        print("🎯 NudeNet modeli hazır!")
    except Exception as e:
        logger.error(f"❌ NudeNet yükleme hatası: {e}")
        print(f"❌ NudeNet hatası: {e}")
        detector = None
else:
    print("❌ NudeNet kütüphanesi mevcut değil")

# Yardımcı fonksiyonlar
def allowed_file(filename):
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in app.config['ALLOWED_EXTENSIONS']

def validate_image(file_path):
    try:
        with Image.open(file_path) as img:
            img.verify()
            img = Image.open(file_path)  # Tekrar aç for size check
            width, height = img.size
            if width > 5000 or height > 5000:
                return False, "Resim boyutu çok büyük"
        return True, "Geçerli resim"
    except Exception as e:
        return False, f"Geçersiz resim: {str(e)}"

def analyze_with_nudenet(image_path):
    try:
        if detector is None:
            return False, [], "NudeNet dedektörü yüklenemedi", "error"
        
        print(f"🔍 Resim analiz ediliyor: {image_path}")
        detections = detector.detect(image_path)
        print(f"📊 {len(detections)} tespit bulundu")
        
        high_risk_detections = []
        total_risk_score = 0
        
        for detection in detections:
            class_name = detection['class']
            score = detection['score']
            
            if class_name in app.config['UNSAFE_CLASSES']:
                detection_info = {
                    'class': class_name,
                    'score': round(score, 4),
                    'box': detection.get('box', []),
                    'confidence': f"{score*100:.1f}%"
                }
                high_risk_detections.append(detection_info)
                total_risk_score += score
                print(f"   ⚠️  Riskli tespit: {class_name} - {score:.3f}")
        
        if high_risk_detections:
            max_score = max([d['score'] for d in high_risk_detections])
            
            if max_score > app.config['NUDENET_THRESHOLDS']['HIGH_RISK'] or total_risk_score > 0.8:
                return False, high_risk_detections, "Yüksek riskli içerik tespit edildi", "high"
            elif max_score > app.config['NUDENET_THRESHOLDS']['MEDIUM_RISK']:
                return False, high_risk_detections, "Orta riskli içerik tespit edildi", "medium"
            elif max_score > app.config['NUDENET_THRESHOLDS']['LOW_RISK']:
                return True, high_risk_detections, "Düşük risk - gözden geçirilmeli", "low"
            else:
                return True, high_risk_detections, "Minimal risk", "minimal"
        else:
            print("   ✅ Güvenli içerik")
            return True, [], "Güvenli içerik", "none"
            
    except Exception as e:
        error_msg = f"Analiz hatası: {str(e)}"
        print(f"❌ {error_msg}")
        logger.error(error_msg)
        logger.error(traceback.format_exc())
        return False, [], error_msg, "error"

# API Endpoint'leri
@app.route('/health', methods=['GET'])
def health_check():
    """API sağlık kontrolü"""
    return jsonify({
        "status": "healthy" if detector else "degraded",
        "service": "NSFW Detection API",
        "timestamp": datetime.now().isoformat(),
        "detector": "NudeNet v3.4.2",
        "model_loaded": detector is not None
    })

@app.route('/analyze', methods=['POST'])
def analyze_image():
    """
    Resim analizi endpoint'i
    """
    start_time = datetime.now()
    file_path = None
    
    try:
        # Basit dosya kontrolü - Flask'ın native request'ini kullan
        if 'image' not in request.files:
            return jsonify({
                "success": False,
                "error": "Dosya bulunamadı. 'image' parametresi gerekli."
            }), 400
        
        file = request.files['image']
        
        if file.filename == '':
            return jsonify({
                "success": False,
                "error": "Dosya seçilmedi"
            }), 400
        
        if not allowed_file(file.filename):
            return jsonify({
                "success": False, 
                "error": f"Geçersiz dosya formatı. İzin verilenler: {app.config['ALLOWED_EXTENSIONS']}"
            }), 400
        
        filename = secure_filename(file.filename)
        file_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        
        os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
        file.save(file_path)
        logger.info('Dosya kaydedildi: %s', filename)
        print(f"📁 Dosya kaydedildi: {filename}")
        
        is_valid, validation_msg = validate_image(file_path)
        if not is_valid:
            if os.path.exists(file_path):
                os.remove(file_path)
            logger.warning('Resim doğrulama hatası: %s', validation_msg)
            return jsonify({"success": False, "error": validation_msg}), 400
        
        print("🔄 NudeNet analizi başlatılıyor...")
        is_safe, details, message, risk_level = analyze_with_nudenet(file_path)
        
        if os.path.exists(file_path):
            os.remove(file_path)
            print("🧹 Geçici dosya temizlendi")
        
        processing_time = (datetime.now() - start_time).total_seconds()
        
        response = {
            "success": True,
            "is_safe": is_safe,
            "message": message,
            "risk_level": risk_level,
            "detections": details,
            "detection_count": len(details),
            "processing_time_seconds": round(processing_time, 3),
            "timestamp": datetime.now().isoformat(),
            "filename": filename
        }
        
        logger.info('Analiz tamamlandı: %s - Risk: %s', filename, risk_level)
        print(f"✅ Analiz tamamlandı: {risk_level} risk")
        return jsonify(response)
        
    except Exception as e:
        error_msg = f"Sunucu hatası: {str(e)}"
        logger.error('API hatası: %s', error_msg)
        logger.error(traceback.format_exc())
        print(f"❌ API Hatası: {e}")
        
        if file_path and os.path.exists(file_path):
            os.remove(file_path)
            print("🧹 Hata durumunda dosya temizlendi")
            
        return jsonify({"success": False, "error": error_msg}), 500

@app.route('/stats', methods=['GET'])
def get_stats():
    """API istatistikleri"""
    upload_dir = app.config['UPLOAD_FOLDER']
    
    def get_folder_size(folder_path):
        try:
            total_size = 0
            for dirpath, dirnames, filenames in os.walk(folder_path):
                for filename in filenames:
                    filepath = os.path.join(dirpath, filename)
                    total_size += os.path.getsize(filepath)
            return f"{total_size / (1024*1024):.2f} MB"
        except:
            return "0 MB"
    
    stats = {
        "service_uptime": datetime.now().isoformat(),
        "upload_folder_size": get_folder_size(upload_dir),
        "allowed_extensions": list(app.config['ALLOWED_EXTENSIONS']),
        "max_file_size_mb": app.config['MAX_CONTENT_LENGTH'] / (1024*1024),
        "detector_status": "loaded" if detector else "failed"
    }
    
    return jsonify(stats)

# Hata yönetimi
@app.errorhandler(413)
def too_large(e):
    return jsonify({
        "success": False,
        "error": "Dosya çok büyük. Maksimum 16MB."
    }), 413

@app.errorhandler(500)
def internal_server_error(e):
    return jsonify({
        "success": False,
        "error": "İç sunucu hatası"
    }), 500

@app.errorhandler(404)
def not_found(e):
    return jsonify({
        "success": False,
        "error": "Endpoint bulunamadı"
    }), 404

if __name__ == '__main__':
    print("🚀 NudeNet NSFW Detection API Başlatılıyor...")
    print("📦 NudeNet v3.4.2 - Basit Flask API")
    print("📍 Ana Sayfa: http://localhost:5000")
    print("📊 Endpoint'ler:")
    print("   GET  /          - Dokümantasyon")
    print("   GET  /health    - Sağlık kontrolü")
    print("   POST /analyze   - Resim analizi")
    print("   GET  /stats     - İstatistikler")
    print("=" * 60)
    
    os.makedirs('uploads', exist_ok=True)
    os.makedirs('logs', exist_ok=True)
    
    app.run(debug=True, host='0.0.0.0', port=5000)