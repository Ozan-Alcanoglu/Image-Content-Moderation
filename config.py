# config.py
import os
from datetime import datetime

class Config:
    # Flask ayarları
    SECRET_KEY = os.getenv('SECRET_KEY', 'nsfw-api-secret-key-2024')
    UPLOAD_FOLDER = 'uploads'
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16MB
    ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'bmp', 'webp'}
    
    # NudeNet ayarları
    NUDENET_THRESHOLDS = {
        'HIGH_RISK': 0.7,
        'MEDIUM_RISK': 0.5,
        'LOW_RISK': 0.3
    }
    
    # Uygunsuz sınıflar
    UNSAFE_CLASSES = {
        'FEMALE_GENITALIA_EXPOSED', 'MALE_GENITALIA_EXPOSED',
        'FEMALE_BREAST_EXPOSED', 'BUTTOCKS_EXPOSED',
        'ANUS_EXPOSED', 'FEMALE_GENITALIA_COVERED'
    }
    
    # Log ayarları
    LOG_FOLDER = 'logs'
    LOG_FILE = f'nsfw_api_{datetime.now().strftime("%Y%m%d")}.log'

# Geliştirme konfigürasyonu
class DevelopmentConfig(Config):
    DEBUG = True
    TESTING = False

# Production konfigürasyonu
class ProductionConfig(Config):
    DEBUG = False
    TESTING = False

config = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'default': DevelopmentConfig
}