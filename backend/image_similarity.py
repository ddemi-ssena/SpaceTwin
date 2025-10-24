# backend/image_similarity.py

import requests
from PIL import Image
import torch
from transformers import CLIPProcessor, CLIPModel
from io import BytesIO


# Tekrar orijinal modele dönüyoruz
MODEL_NAME = "openai/clip-vit-base-patch32"

# Modeli ve işlemciyi bir kere yükleyip tekrar kullanmak performansı artırır.
# Bu yüzden onları global alanda tanımlıyoruz.
print("Yapay zeka modeli ve işlemcisi yükleniyor... (Bu işlem ilk seferde birkaç dakika sürebilir)")
try:
    model = CLIPModel.from_pretrained(MODEL_NAME)
    processor = CLIPProcessor.from_pretrained(MODEL_NAME)
    print("Model ve işlemci başarıyla yüklendi.")
except Exception as e:
    print(f"Model yüklenirken bir hata oluştu: {e}")
    # Eğer model yüklenemezse, programın devam etmesini engelle
    model = None
    processor = None


def get_image_embedding(image_input):
    """
    Verilen bir görselden (dosya yolu veya URL) vektör (embedding) oluşturur.
    """
    if not model or not processor:
        raise RuntimeError("Yapay zeka modeli düzgün yüklenemedi. Lütfen internet bağlantınızı kontrol edin.")
        
    try:
        # Girdinin bir URL mi yoksa yerel dosya yolu mu olduğunu kontrol et
        if isinstance(image_input, str) and image_input.startswith(('http://', 'https://')):
            response = requests.get(image_input, timeout=15)
            response.raise_for_status()
            image = Image.open(BytesIO(response.content))
        else:
            # Yerel dosya veya yüklenmiş dosya verisi
            image = Image.open(image_input)
        
        # Modeli kullanıma hazırla
        inputs = processor(images=image, return_tensors="pt")
        
        # Vektörü oluştur
        with torch.no_grad(): # Gradyan hesaplamasını kapatarak hızı artır
            image_features = model.get_image_features(**inputs)
        
        return image_features

    except Exception as e:
        print(f"Görsel işlenirken hata oluştu ('{image_input}'): {e}")
        return None


def calculate_cosine_similarity(vec1, vec2):
    """
    İki vektör arasındaki kosinüs benzerliğini hesaplar.
    Sonuç 0 ile 1 arasında bir değerdir (1 en benzer demek).
    """
    # Vektörleri normalize et
    vec1 = vec1 / vec1.norm(p=2, dim=-1, keepdim=True)
    vec2 = vec2 / vec2.norm(p=2, dim=-1, keepdim=True)
    # İç çarpımını al
    similarity = torch.mm(vec1, vec2.t())
    return similarity.item()


def find_most_similar_image(user_image_path, nasa_image_urls):
    """
    Kullanıcının fotoğrafına en çok benzeyen NASA fotoğrafını bulur.
    """
    print("Kullanıcı fotoğrafı için vektör oluşturuluyor...")
    user_embedding = get_image_embedding(user_image_path)
    if user_embedding is None:
        return None, 0 # Kullanıcı görseli işlenemezse işlemi bitir

    best_match_url = None
    highest_similarity = -1 # Mümkün olan en düşük değerle başla

    print(f"{len(nasa_image_urls)} adet NASA görseli ile karşılaştırma yapılıyor...")
    for i, url in enumerate(nasa_image_urls):
        print(f"  -> {i+1}/{len(nasa_image_urls)}: {url.split('/')[-1]} işleniyor...")
        
        nasa_embedding = get_image_embedding(url)
        
        # Eğer NASA görseli işlenemezse (bozuk link vb.), onu atla
        if nasa_embedding is None:
            continue
            
        similarity = calculate_cosine_similarity(user_embedding, nasa_embedding)
        
        if similarity > highest_similarity:
            highest_similarity = similarity
            best_match_url = url
            
    print("-" * 20)
    print(f"En yüksek benzerlik oranı: {highest_similarity:.4f}")
    print(f"En benzer görsel: {best_match_url}")
    
    return best_match_url, highest_similarity