# test_api.py
import requests
import json
import os
import time

def test_api():
    """API'yi test et"""
    
    base_url = "http://localhost:5000"
    
    print("🧪 NSFW API Testi Başlatılıyor...")
    print("📦 NudeNet v3.4.2")
    print("=" * 50)
    
    try:
        # 1. Ana sayfa testi
        print("1. Ana sayfa testi...")
        response = requests.get(f"{base_url}/")
        print(f"   Status: {response.status_code}")
        if response.status_code == 200:
            data = response.json()
            print(f"   Versiyon: {data.get('version')}")
            print(f"   Detektör: {data.get('detector')}")
        print()
        
        # 2. Health check testi
        print("2. Health check testi...")
        response = requests.get(f"{base_url}/health")
        print(f"   Status: {response.status_code}")
        if response.status_code == 200:
            data = response.json()
            print(f"   Durum: {data.get('status')}")
            print(f"   Model: {'Yüklü' if data.get('model_loaded') else 'Hatalı'}")
        print()
        
        # 3. Resim analiz testi
        print("3. Resim analiz testi...")
        
        # Test için basit bir resim oluştur (opsiyonel)
        test_images = []
        
        # Mevcut resimleri kontrol et
        for img_file in ['test.jpg', 'test.png', 'deneme.jpg']:
            if os.path.exists(img_file):
                test_images.append(img_file)
        
        if test_images:
            for test_image in test_images:
                print(f"   📸 Test resmi: {test_image}")
                
                with open(test_image, 'rb') as f:
                    files = {'image': (test_image, f, 'image/jpeg')}
                    start_time = time.time()
                    response = requests.post(f"{base_url}/analyze", files=files)
                    processing_time = time.time() - start_time
                
                print(f"   📊 Status: {response.status_code}")
                print(f"   ⏱️  İşlem süresi: {processing_time:.2f}s")
                
                if response.status_code == 200:
                    result = response.json()
                    print(f"   ✅ Başarı: {result.get('success')}")
                    print(f"   🛡️  Güvenli: {result.get('is_safe')}")
                    print(f"   📈 Risk Seviyesi: {result.get('risk_level')}")
                    print(f"   🔍 Tespit Sayısı: {result.get('detection_count')}")
                    print(f"   💬 Mesaj: {result.get('message')}")
                else:
                    print(f"   ❌ Hata: {response.text}")
                
                print("-" * 30)
        else:
            print("   ⚠️ Test resmi bulunamadı")
            print("   📝 Yeni bir resim yüklemek için:")
            print("      curl -X POST -F \"image=@resminiz.jpg\" http://localhost:5000/analyze")
        
        print("🎉 Test tamamlandı!")
        
    except requests.exceptions.ConnectionError:
        print("❌ API bağlantı hatası! API çalışıyor mu?")
        print("   💡 Önce 'python app.py' komutu ile API'yi başlatın")
    except Exception as e:
        print(f"❌ Test hatası: {e}")

if __name__ == "__main__":
    test_api()