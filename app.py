import streamlit as st
import pandas as pd
from rapidfuzz import fuzz
import time
from datetime import date

# --- SAYFA AYARLARI ---
st.set_page_config(page_title="SentinelMatch - Risk Tespit Sistemi", layout="wide")

# --- CSS İLE ALERT EFEKTİ (Yanıp Sönen Kırmızı) ---
st.markdown("""
    <style>
    @keyframes blinker {
        50% { opacity: 0; }
    }
    .alert-box {
        background-color: #ff4b4b;
        color: white;
        padding: 20px;
        border-radius: 10px;
        text-align: center;
        font-weight: bold;
        font-size: 24px;
        animation: blinker 1s linear infinite;
    }
    </style>
    """, unsafe_allow_html=True)

# --- VERİ YÜKLEME ---
@st.cache_data
def load_data():
    return pd.read_excel("dummy_veri.xlsx")

try:
    db_df = load_data()
except:
    st.error("Lütfen önce 'dummy_veri.xlsx' dosyasını oluşturun!")
    st.stop()

# --- ANALİZ FONKSİYONU ---
def analiz_et(yeni, db, esik):
    sonuclar = []
    # Optimizasyon: Sadece aynı uyruktaki veya benzer isimdeki kişileri filtreleyerek hızlanabiliriz
    # Ancak 10k kayıt için direkt döngü de Streamlit'te hızlı çalışır.
    for _, row in db.iterrows():
        # İsim ve Yer Değiştirme Kontrolü
        std_skor = (fuzz.ratio(yeni['ad'].lower(), str(row['ad']).lower()) + 
                    fuzz.ratio(yeni['soyad'].lower(), str(row['soyad']).lower())) / 2
        
        capraz_skor = (fuzz.ratio(yeni['ad'].lower(), str(row['soyad']).lower()) + 
                       fuzz.ratio(yeni['soyad'].lower(), str(row['ad']).lower())) / 2
        
        isim_skoru = max(std_skor, capraz_skor)
        
        # Diğer kriterler
        # Doğum tarihini yıl/ay/gün bazında skorla:
        # - Yıl aynıysa: 100, değilse 0
        # - Ay aynıysa: 100, değilse 0
        # - Gün aynıysa: 100, değilse 0
        # Toplam tarih skoru = (Yıl %60, Ay %25, Gün %15)
        try:
            y_yil, y_ay, y_gun = map(int, str(yeni['dogum_tarihi']).split("-"))
            d_yil, d_ay, d_gun = map(int, str(row['dogum_tarihi']).split("-"))

            yil_skor = 100 if y_yil == d_yil else 0
            ay_skor = 100 if y_ay == d_ay else 0
            gun_skor = 100 if y_gun == d_gun else 0

            tarih_skoru = (yil_skor * 0.60) + (ay_skor * 0.25) + (gun_skor * 0.15)
        except Exception:
            # Herhangi bir parse hatasında tarihi nötr kabul et
            tarih_skoru = 0
        anne_skoru = fuzz.token_set_ratio(
            yeni['anne_adi'].lower(), str(row['anne_adi']).lower()
        )
        baba_skoru = fuzz.token_set_ratio(
            yeni.get('baba_adi', '').lower(), str(row.get('baba_adi', '')).lower()
        )
        meslek_skoru = fuzz.token_set_ratio(
            yeni.get('meslek', '').lower(), str(row.get('meslek', '')).lower()
        )
        uyruk_skoru = 100 if yeni.get('uyruk') == str(row.get('uyruk')) else 0

        # Ağırlıklı Toplam (toplam 100 olacak şekilde)
        # İsim: %35, Tarih: %25, Anne: %10, Baba: %10, Meslek: %10, Uyruk: %10
        toplam = (
            (isim_skoru * 0.35)
            + (tarih_skoru * 0.25)
            + (anne_skoru * 0.10)
            + (baba_skoru * 0.10)
            + (meslek_skoru * 0.10)
            + (uyruk_skoru * 0.10)
        )

        # Eşik üstü (>= esik) ve eşiğe yakın (esik - 10 ile esik arası) kayıtları listele
        if toplam >= esik - 10:
            sonuclar.append(
                {
                    "ID": row["id"],
                    "Ad Soyad": f"{row['ad']} {row['soyad']}",
                    "Uyruk": row["uyruk"],
                    "Doğum Tarihi": row["dogum_tarihi"],
                    "Anne Adı": row["anne_adi"],
                    "Baba Adı": row.get("baba_adi", ""),
                    "Meslek": row.get("meslek", ""),
                    "Benzerlik Skoru": round(toplam, 2),
                    "Eşik Üstü": toplam >= esik,
                }
            )

    return pd.DataFrame(sonuclar)

# --- ARAYÜZ TASARIMI ---
st.title("🛡️ MatchMaker: Benzerlik ve Risk Tespit Sistemi")
st.sidebar.header("Sistem Ayarları")
esik_degeri = st.sidebar.slider("Benzerlik Eşik Değeri (%)", 50, 100, 75)

col1, col2 = st.columns([1, 2])

with col1:
    st.subheader("Yeni Kayıt Girişi")
    with st.form("kayit_formu"):
        ad = st.text_input("Ad")
        soyad = st.text_input("Soyad")
        uyruk = st.selectbox("Uyruk", ["TR", "US", "DE", "FR", "NG", "EG", "GB"])
        dogum = st.date_input(
            "Doğum Tarihi",
            min_value=date(1920, 1, 1),
            max_value=date.today().replace(year=date.today().year - 18),
        )
        anne = st.text_input("Anne Adı")
        baba = st.text_input("Baba Adı")
        meslek = st.text_input("Meslek")
        submit = st.form_submit_button("Sistemi Tara")

with col2:
    st.subheader("Analiz Sonuçları")
    if submit:
        yeni_veri = {
            'ad': ad,
            'soyad': soyad,
            'uyruk': uyruk,
            'dogum_tarihi': str(dogum),
            'anne_adi': anne,
            'baba_adi': baba,
            'meslek': meslek,
        }
        
        with st.spinner("Veritabanı taranıyor, lütfen bekleyin..."):
            sonuc_df = analiz_et(yeni_veri, db_df, esik_degeri)
            time.sleep(1)  # Simülasyon için

        if not sonuc_df.empty:
            # Eşik üstü kayıt var mı?
            kritik_df = (
                sonuc_df["Eşik Üstü"].astype(bool)
                if "Eşik Üstü" in sonuc_df.columns
                else pd.Series([], dtype=bool)
            )

            if kritik_df.any():
                # ALERT YANIP SÖNME (eşik üstü varsa)
                st.markdown(
                    '<div class="alert-box">⚠️ DİKKAT: BENZER KAYIT TESPİT EDİLDİ!</div>',
                    unsafe_allow_html=True,
                )
            else:
                # Sadece eşiğe yakın kayıtlar varsa, bilgilendir
                st.info(
                    "Eşik değerin altında fakat **eşiğe çok yakın** bazı kayıtlar bulundu."
                )

            # Sonuç Tablosu (eşik üstü + eşiğe yakın kayıtlar birlikte)
            st.write(
                f"### {len(sonuc_df)} Olası Eşleşme / Eşiğe Yakın Kayıt Bulundu"
            )
            st.dataframe(
                sonuc_df.sort_values(by="Benzerlik Skoru", ascending=False),
                use_container_width=True,
            )

            # Risk Grafiği
            st.bar_chart(sonuc_df.set_index("Ad Soyad")["Benzerlik Skoru"])
        else:
            st.success("✅ Temiz Kayıt: Herhangi bir riskli benzerlik veya yakın skor bulunamadı.")
            st.balloons()