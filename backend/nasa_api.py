# backend/nasa_api.py

import os
import requests
from dotenv import load_dotenv
import random

# .env dosyasındaki çevre değişkenlerini yükle
load_dotenv()

# API anahtarını .env dosyasından al
# Not: Bu yeni API için API anahtarı gerekmiyor ama gelecekte gerekebileceği için kodu bırakalım.
NASA_API_KEY = os.getenv("NASA_API_KEY") 

# === YENİ API ENDPOINT'İ ===
IMAGES_API_URL = "https://images-api.nasa.gov/search"

# Projemizi daha ilginç hale getirmek için arama yapacağımız rastgele terimler
SEARCH_TERMS = ["nebula", "galaxy", "supernova", "black hole", "mars rover", "jupiter", "stars", "earth from space", "hubble"]

def get_nasa_images(count=10):
    """
    NASA Image and Video Library API'sini kullanarak çeşitli uzay görselleri çeker.
    Bu yöntem çok daha stabil ve esnektir.
    """
    print(f"NASA Image Library'den görseller çekiliyor...")
    image_urls = []
    
    # Rastgele bir arama terimi seç
    random_term = random.choice(SEARCH_TERMS)
    print(f"'{random_term}' kelimesi için arama yapılıyor...")

    params = {
        'q': random_term,
        'media_type': 'image' # Sadece görsel sonuçları al
    }

    try:
        # Bu API genellikle daha hızlıdır, 15 saniye timeout yeterli olacaktır.
        response = requests.get(IMAGES_API_URL, params=params, timeout=15)
        response.raise_for_status() # Hata varsa (4xx veya 5xx) exception fırlat

        data = response.json()
        search_results = data.get('collection', {}).get('items', [])

        if not search_results:
            print("Arama sonucu görsel bulunamadı.")
            return []

        # Sonuçları karıştırarak her seferinde farklı görseller alalım
        random.shuffle(search_results)

        for item in search_results:
            # Her bir sonucun içinde genellikle birden fazla link bulunur (orijinal, küçük, orta boy)
            # Biz küçük veya orta boy olan 'preview' linkini alacağız.
            if item.get('links'):
                for link in item['links']:
                    if link.get('rel') == 'preview':
                        image_urls.append(link['href'])
                        break # Bu görsel için linki bulduk, bir sonrakine geç
            
            # İstediğimiz sayıya ulaştıysak döngüden çık
            if len(image_urls) >= count:
                break
        
        print("-" * 20)
        print(f"Toplam {len(image_urls)} adet görsel URL'si başarıyla çekildi.")
        return image_urls

    except requests.exceptions.RequestException as e:
        print(f"NASA Image Library API'sine bağlanırken bir hata oluştu: {e}")
        return []

# Bu dosyanın doğrudan çalıştırılıp çalışmadığını test etmek için:
if __name__ == '__main__':
    print("NASA Image Library API Testi")
    
    urls = get_nasa_images(count=10)
    
    if urls:
        print("\nÇekilen URL'ler:")
        for i, url in enumerate(urls):
            print(f"{i+1}. {url}")