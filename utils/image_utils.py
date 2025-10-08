# utils/image_utils.py
import os
from PIL import Image
import logging
from werkzeug.utils import secure_filename

logger = logging.getLogger(__name__)

class ImageValidator:
    def __init__(self, allowed_extensions, max_size_mb=16):
        self.allowed_extensions = allowed_extensions
        self.max_size = max_size_mb * 1024 * 1024
    
    def allowed_file(self, filename):
        """Dosya uzantısı kontrolü"""
        return '.' in filename and \
               filename.rsplit('.', 1)[1].lower() in self.allowed_extensions
    
    def validate_image(self, file_path):
        """Resim dosyasını doğrula"""
        try:
            # Dosya boyutu kontrolü
            file_size = os.path.getsize(file_path)
            if file_size > self.max_size:
                return False, f"Dosya çok büyük. Maksimum: {self.max_size/(1024*1024)}MB"
            
            # Resim formatı kontrolü
            with Image.open(file_path) as img:
                img.verify()
                width, height = img.size
                
                # Minimum boyut kontrolü
                if width < 50 or height < 50:
                    return False, "Resim çok küçük"
                
                # Maksimum boyut kontrolü
                if width > 10000 or height > 10000:
                    return False, "Resim çok büyük"
            
            return True, "Geçerli resim"
            
        except Exception as e:
            return False, f"Geçersiz resim: {str(e)}"
    
    def clean_filename(self, filename):
        """Güvenli dosya adı oluştur"""
        return secure_filename(filename)

class NSFWAnalyzer:
    def __init__(self, unsafe_classes, thresholds):
        from NudeNet import NudeDetector
        self.detector = NudeDetector()
        self.unsafe_classes = unsafe_classes
        self.thresholds = thresholds
    
    def analyze_image(self, image_path):
        """
        Resmi NudeNet ile analiz et
        Returns: (is_safe, details, message, risk_level)
        """
        try:
            # Resmi analiz et
            detections = self.detector.detect(image_path)
            
            # Riskli tespitleri filtrele
            high_risk_detections = []
            total_risk_score = 0
            
            for detection in detections:
                class_name = detection['class']
                score = detection['score']
                
                if class_name in self.unsafe_classes:
                    detection_info = {
                        'class': class_name,
                        'score': round(score, 4),
                        'box': detection.get('box', []),
                        'confidence': f"{score*100:.1f}%"
                    }
                    high_risk_detections.append(detection_info)
                    total_risk_score += score
            
            # Risk seviyesini belirle
            if high_risk_detections:
                max_score = max([d['score'] for d in high_risk_detections])
                
                if max_score > self.thresholds['HIGH_RISK'] or total_risk_score > 0.8:
                    return False, high_risk_detections, "Yüksek riskli içerik tespit edildi", "high"
                elif max_score > self.thresholds['MEDIUM_RISK']:
                    return False, high_risk_detections, "Orta riskli içerik tespit edildi", "medium"
                elif max_score > self.thresholds['LOW_RISK']:
                    return True, high_risk_detections, "Düşük risk - gözden geçirilmeli", "low"
                else:
                    return True, high_risk_detections, "Minimal risk", "minimal"
            else:
                return True, [], "Güvenli içerik", "none"
                
        except Exception as e:
            logger.error(f"Analiz hatası: {e}")
            return False, [], f"Analiz hatası: {str(e)}", "error"