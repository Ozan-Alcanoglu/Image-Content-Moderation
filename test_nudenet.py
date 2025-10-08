# test_nudenet.py
from NudeNet import NudeDetector
import os

def test_nudenet_detector():
    print("🧪 NudeNet Detaylı Test")
    print("=" * 40)
    
    try:
        # Dedektörü başlat
        print("1. NudeNet yükleniyor...")
        detector = NudeDetector()
        print("   ✅ NudeNet başarıyla yüklendi!")
        
        # Mevcut sınıfları göster
        print(f"2. Tespit edilen sınıflar: {len(detector.classes)} adet")
        for i, class_name in enumerate(detector.classes):
            print(f"   {i+1:2d}. {class_name}")
        
        # Test resmi analizi
        test_image = "test.jpg"  # Test resmi
        if os.path.exists(test_image):
            print(f"3. Test resmi analizi: {test_image}")
            detections = detector.detect(test_image)
            
            print(f"   Tespit edilen nesne sayısı: {len(detections)}")
            for i, detection in enumerate(detections):
                print(f"   {i+1}. {detection['class']} - {detection['score']:.3f}")
        else:
            print("3. ⚠️ Test resmi bulunamadı")
        
        print("\n🎉 NudeNet testi başarılı!")
        
    except Exception as e:
        print(f"❌ NudeNet test hatası: {e}")

if __name__ == "__main__":
    test_nudenet_detector()