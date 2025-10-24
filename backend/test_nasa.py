import requests
import os
from dotenv import load_dotenv

load_dotenv()
NASA_API_KEY = os.getenv('NASA_API_KEY')

print("=" * 60)
print("🔍 NASA API DETAYLI BAĞLANTI TESTİ")
print("=" * 60)

# 1. API Key kontrolü
print(f"\n1️⃣ API Key: {NASA_API_KEY}")
print(f"   Uzunluk: {len(NASA_API_KEY) if NASA_API_KEY else 0} karakter")

# 2. NASA API'ye ping
print("\n2️⃣ NASA sunucusuna erişim testi...")
try:
    # Basit status endpoint
    url = "https://api.nasa.gov/"
    response = requests.get(url, timeout=5)
    print(f"   ✅ NASA sunucusuna erişilebiliyor (Status: {response.status_code})")
except Exception as e:
    print(f"   ❌ NASA sunucusuna erişilemiyor: {e}")
    print("\n   🔴 SORUN: İnternet bağlantısı veya firewall sorunu olabilir!")

# 3. Basit API isteği (demo key ile)
print("\n3️⃣ Demo key ile test...")
try:
    demo_url = "https://api.nasa.gov/planetary/apod?api_key=DEMO_KEY"
    response = requests.get(demo_url, timeout=10)
    print(f"   Status Code: {response.status_code}")
    
    if response.status_code == 200:
        print("   ✅ DEMO_KEY çalışıyor! API erişimi var.")
    elif response.status_code == 429:
        print("   ⚠️ DEMO_KEY limiti aşılmış (normaldir)")
    else:
        print(f"   ❌ Beklenmeyen yanıt: {response.text[:200]}")
except Exception as e:
    print(f"   ❌ Bağlantı hatası: {e}")

# 4. Kendi API key'inle test
print("\n4️⃣ Senin API key'inle test...")
if NASA_API_KEY and NASA_API_KEY != "DEMO_KEY":
    try:
        # Belirli bir tarih ile test (cache'lenmiş olabilir, daha hızlı)
        test_url = f"https://api.nasa.gov/planetary/apod?api_key={NASA_API_KEY}&date=2024-10-15"
        print(f"   URL: {test_url[:80]}...")
        
        response = requests.get(test_url, timeout=15)
        print(f"   Status Code: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"   ✅ BAŞARILI!")
            print(f"   📸 Başlık: {data.get('title')}")
            print(f"   📅 Tarih: {data.get('date')}")
            print(f"   🔗 URL: {data.get('url')[:60]}...")
        elif response.status_code == 403:
            print("   ❌ API Key geçersiz veya aktif değil!")
            print("   💡 https://api.nasa.gov adresinden yeni key al")
        elif response.status_code == 429:
            print("   ⚠️ Rate limit aşıldı (çok fazla istek)")
        elif response.status_code in [503, 504]:
            print("   ⚠️ NASA sunucuları şu an yavaş/bakımda")
        else:
            print(f"   ❌ Hata: {response.text[:300]}")
            
    except requests.exceptions.Timeout:
        print("   ❌ Timeout: NASA sunucusu yanıt vermiyor (çok yavaş)")
    except requests.exceptions.ConnectionError:
        print("   ❌ Bağlantı hatası: İnternet veya firewall sorunu olabilir")
    except Exception as e:
        print(f"   ❌ Beklenmeyen hata: {e}")
else:
    print("   ❌ API Key bulunamadı veya DEMO_KEY kullanılıyor")

print("\n" + "=" * 60)
print("📊 SONUÇ:")
print("- Test 2 başarısızsa: İnternet/firewall sorunu")
print("- Test 3 başarılıysa ama 4 değilse: API key sorunu")
print("- Test 4 timeout veriyorsa: NASA sunucuları yavaş (bekle)")
print("=" * 60)