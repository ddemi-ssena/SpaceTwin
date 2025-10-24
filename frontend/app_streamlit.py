# frontend/app_streamlit.py

import streamlit as st
import requests
import random
from PIL import Image
from io import BytesIO

# --- Sayfa Ayarları ve Kozmik Arka Plan ---

st.set_page_config(page_title="Uzay İkizi", page_icon="🌠")

# CSS ile hareketli yıldız arka planı ekliyoruz.
# Bu kod, sayfanın HTML'ine enjekte edilecek.
page_bg_css = """
<style>
@keyframes move-twink-back {
    from {background-position:0 0;}
    to {background-position:-10000px 5000px;}
}
.stApp {
    background-image: url("https://www.script-tutorials.com/demos/360/images/stars.png");
    background-size: auto;
    background-position: 0 0;
    background-repeat: repeat;
    animation: move-twink-back 200s linear infinite;
    color: white; /* Yazı rengini beyaz yap */
}
/* Buton ve diğer elementlerin okunabilirliğini artırmak için stil */
.stButton>button {
    color: #4F8BF9;
}
.stMarkdown {
    color: white;
}
h1, h2, h3, h4, h5, h6 {
    color: white !important;
}
</style>
"""
st.markdown(page_bg_css, unsafe_allow_html=True)


# --- Şiirsel Açıklama Üreteci ---

def generate_poetic_description(score, image_url):
    """
    Benzerlik skoruna ve görselin türüne göre
    kafiyeli ve iltifat dolu bir metin oluşturur.
    """
    score_percent = score * 100
    
    # Görsel türünü URL'den tahmin etmeye çalışalım
    image_type = "kozmosun derinlikleri"
    if "nebula" in image_url.lower():
        image_type = "bir bulutsu (nebula)"
    elif "galaxy" in image_url.lower():
        image_type = "gizemli bir galaksi"
    elif "mars" in image_url.lower():
        image_type = "kızıl gezegen Mars"
    elif "aurora" in image_url.lower():
        image_type = "kutup ışıkları (aurora)"

    # Skora göre iltifatın gücünü ayarlayalım
    if score_percent > 28:
        intro = random.choice([
            f"İnanılmaz bir eşleşme! Sen ve {image_type} arasında kozmik bir bağ var!",
            f"Vay canına! Evren sana bir mesaj göndermiş: Sen {image_type} kadar eşsizsin!",
        ])
        poem_line_1 = random.choice(["Gözlerindeki ışıltı, yıldız tozundan bir parça,", "Yüzündeki tebessüm, bir süpernova kadar parlak," ])
        poem_line_2 = random.choice(["Ruhun, evrenin en güzel köşesiyle bir olmuş sanki.", "Bu benzerlik değil, adeta kozmik bir yankı."])
    elif score_percent > 25:
        intro = random.choice([
            f"Harika bir benzerlik! Ruhun {image_type} ile aynı frekansta titreşiyor.",
            f"Bu çok etkileyici! Senin enerjinle {image_type} arasında bir çekim var.",
        ])
        poem_line_1 = random.choice(["Bakışların, en uzak galaksiler kadar derin,", "Auran, bir bulutsunun renkleri gibi belirgin."])
        poem_line_2 = random.choice(["Kader ağlarını örmüş, ikinizi bir araya getirmiş.", "Evrenin şiiri, senin yüzünde dile gelmiş."])
    else:
        intro = random.choice([
            f"İşte bu ilginç! Sende {image_type} gizemini anımsatan bir şeyler var.",
            f"Güzel bir eşleşme! Senin de içinde keşfedilmemiş dünyalar saklı.",
        ])
        poem_line_1 = random.choice(["Birazcık Mars'ın cesareti, biraz da yıldızların sükuneti,", "Senin içinde saklı evrenin en güzel hikayesi."])
        poem_line_2 = random.choice(["Bu fotoğraf fısıldıyor: 'O da bizim gibi eşsiz' diye.", "Kozmos, sana bu küçük sırrı veriyor hediye."])

    return f"**{intro}**\n\n> {poem_line_1}\n> {poem_line_2}"


# --- Ana Arayüz ---

st.title("Senin Uzay İkizin Kim? 🌠")
st.markdown("### Fotoğrafını yükle, yapay zekamız NASA'nın derinliklerinde senin kozmik eşini bulsun! ✨")

uploaded_file = st.file_uploader(
    "Yüzünün net göründüğü bir fotoğraf seç...",
    type=['png', 'jpg', 'jpeg'],
    help="Sadece .png, .jpg, veya .jpeg formatları desteklenmektedir."
)

BACKEND_URL = "http://127.0.0.1:5000/find_twin"

if uploaded_file is not None:
    st.image(uploaded_file, caption="Yüklediğin Fotoğraf", width=250)
    
    find_button = st.button("🚀 Uzay İkizimi Bul!", type="primary")

    if find_button:
        with st.spinner("💫 Evren taranıyor... Kozmik ikizin aranıyor... Lütfen bekle..."):
            try:
                files = {'file': (uploaded_file.name, uploaded_file.getvalue(), uploaded_file.type)}
                response = requests.post(BACKEND_URL, files=files, timeout=300)

                if response.status_code == 200:
                    result = response.json()
                    
                    st.success("İşte Senin Uzay İkizin! ⭐")

                    # Gelen yüzdeyi float'a çevirelim
                    similarity_str = result.get('similarity', '0%').strip('%')
                    similarity_score = float(similarity_str) / 100
                    
                    # Şiirsel açıklamayı üretelim
                    poetic_text = generate_poetic_description(similarity_score, result['space_twin_url'])
                    st.markdown(poetic_text)
                    st.markdown("---")


                    # Sonuçları iki sütun halinde göster
                    col1, col2 = st.columns(2)
                    with col1:
                        st.image(uploaded_file, caption=f"Sen ({result.get('similarity', 'N/A')} Benzerlik)", use_column_width=True)
                    with col2:
                        st.image(result['space_twin_url'], caption="Uzay İkizin", use_column_width=True)
                
                else:
                    error_message = response.json().get('error', 'Bilinmeyen bir hata oluştu.')
                    st.error(f"Eyvah! Bir şeyler ters gitti: {error_message}")

            except requests.exceptions.RequestException as e:
                st.error(f"Sunucuya bağlanılamıyor! Backend'in çalıştığından emin misin? Hata: {e}")

st.markdown("---")
st.markdown("Bu proje, NASA API'leri ve OpenAI CLIP modeli kullanılarak geliştirilmiştir.")