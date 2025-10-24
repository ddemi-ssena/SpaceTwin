# backend/app.py

import os
from flask import Flask, request, jsonify
from werkzeug.utils import secure_filename
import time

# Kendi oluşturduğumuz modülleri import edelim
from nasa_api import get_nasa_images
from image_similarity import find_most_similar_image

# Flask uygulamasını başlat
app = Flask(__name__)

# Kullanıcının yükleyeceği dosyalar için bir klasör ve izin verilen dosya uzantıları
UPLOAD_FOLDER = 'uploads'
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg'}
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

# Yüklenen dosyanın uzantısının geçerli olup olmadığını kontrol eden yardımcı fonksiyon
def allowed_file(filename):
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

# Ana endpoint: Kullanıcıdan fotoğraf alıp sonucu döndürecek
@app.route('/find_twin', methods=['POST'])
def find_space_twin():
    # 1. Gelen isteği ve dosyayı kontrol et
    if 'file' not in request.files:
        return jsonify({'error': 'İstekte dosya bulunamadı'}), 400
    
    file = request.files['file']

    if file.filename == '':
        return jsonify({'error': 'Dosya seçilmedi'}), 400

    if not file or not allowed_file(file.filename):
        return jsonify({'error': 'Geçersiz dosya türü. Lütfen png, jpg veya jpeg formatında bir dosya yükleyin.'}), 400

    # 2. Yüklenen dosyayı güvenli bir şekilde kaydet
    # Dosya adını benzersiz yapmak için timestamp ekleyebiliriz
    filename = str(int(time.time())) + '_' + secure_filename(file.filename)
    user_image_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
    
    # uploads klasörü yoksa oluştur
    if not os.path.exists(UPLOAD_FOLDER):
        os.makedirs(UPLOAD_FOLDER)
        
    file.save(user_image_path)
    print(f"Kullanıcı fotoğrafı '{user_image_path}' adresine kaydedildi.")

    try:
        # 3. NASA'dan görselleri çek
        # Projeyi hızlandırmak için daha az görselle başlayabiliriz, örneğin 20 adet.
        nasa_image_urls = get_nasa_images(count=20)
        if not nasa_image_urls:
            return jsonify({'error': 'NASA API\'sinden görseller alınamadı.'}), 500

        # 4. En benzer görseli bul (Yapay zeka modülünü kullan)
        best_match_url, similarity_score = find_most_similar_image(user_image_path, nasa_image_urls)
        
        # Geçici olarak kaydedilen kullanıcı dosyasını silebiliriz
        os.remove(user_image_path)
        print(f"Geçici dosya '{user_image_path}' silindi.")

        if not best_match_url:
            return jsonify({'error': 'Benzer bir görsel bulunamadı veya bir hata oluştu.'}), 500

        # 5. Sonucu JSON formatında kullanıcıya döndür
        return jsonify({
            'message': 'Uzay ikizin bulundu!',
            'your_image': filename,
            'space_twin_url': best_match_url,
            'similarity': f"{similarity_score:.2%}" # Skoru yüzde formatında göster
        })

    except Exception as e:
        # Hata oluşursa, geçici dosyayı yine de sil
        if os.path.exists(user_image_path):
            os.remove(user_image_path)
        print(f"İşlem sırasında bir hata oluştu: {e}")
        return jsonify({'error': 'Sunucuda bir iç hata oluştu.'}), 500

# Bu dosya doğrudan çalıştırıldığında Flask sunucusunu başlat
if __name__ == '__main__':
    # host='0.0.0.0' sunucuyu ağdaki diğer cihazlara açar
    # debug=True kodda değişiklik yaptığında sunucunun otomatik yeniden başlamasını sağlar
    app.run(host='0.0.0.0', port=5000, debug=True)