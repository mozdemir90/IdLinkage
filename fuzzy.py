import pandas as pd
from rapidfuzz import fuzz
import numpy as np

# 1. Veritabanını Yükle
db_df = pd.read_excel("dummy_veri.xlsx")

def benzerlik_analizi_yap(yeni_kayit, veritabani, esik_skoru=75):
    """
    Yeni kaydı veritabanındaki 10.000 kişiyle karşılaştırır ve 
    eşik değerin üzerindekileri raporlar.
    """
    sonuclar = []
    
    # Performans için stringleri küçük harfe çeviriyoruz
    y_ad = str(yeni_kayit['ad']).lower()
    y_soyad = str(yeni_kayit['soyad']).lower()
    y_anne = str(yeni_kayit['anne_adi']).lower()
    y_meslek = str(yeni_kayit['meslek']).lower()
    y_dogum = str(yeni_kayit['dogum_tarihi'])
    y_uyruk = str(yeni_kayit['uyruk'])

    for index, row in veritabani.iterrows():
        # Veritabanı değerlerini al
        db_ad = str(row['ad']).lower()
        db_soyad = str(row['soyad']).lower()
        
        # --- KRİTER 1, 2 & 3: AD-SOYAD VE YER DEĞİŞTİRME KONTROLÜ ---
        # Standart eşleşme (Ad-Ad, Soyad-Soyad)
        std_ad_skor = fuzz.ratio(y_ad, db_ad)
        std_so_skor = fuzz.ratio(y_soyad, db_soyad)
        normal_ort = (std_ad_skor + std_so_skor) / 2
        
        # Çapraz eşleşme (Ad-Soyad, Soyad-Ad)
        capraz_1 = fuzz.ratio(y_ad, db_soyad)
        capraz_2 = fuzz.ratio(y_soyad, db_ad)
        capraz_ort = (capraz_1 + capraz_2) / 2
        
        # En iyi ad-soyad skorunu seç
        isim_skoru = max(normal_ort, capraz_ort)
        
        # --- DİĞER KRİTERLER ---
        # Doğum tarihi (Tam eşleşme ise 100, değilse 0)
        tarih_skoru = 100 if y_dogum == str(row['dogum_tarihi']) else 0
        
        # Anne adı benzerliği
        anne_skoru = fuzz.token_set_ratio(y_anne, str(row['anne_adi']).lower())
        
        # Uyruk ve Meslek
        uyruk_skoru = 100 if y_uyruk == str(row['uyruk']) else 0
        meslek_skoru = fuzz.ratio(y_meslek, str(row['meslek']).lower())
        
        # --- AĞIRLIKLI TOPLAM SKOR (Business Logic) ---
        # İsim: %40, Tarih: %30, Anne Adı: %15, Meslek: %10, Uyruk: %5
        toplam_skor = (
            (isim_skoru * 0.40) + 
            (tarih_skoru * 0.30) + 
            (anne_skoru * 0.15) + 
            (meslek_skoru * 0.10) + 
            (uyruk_skoru * 0.05)
        )
        
        if toplam_skor >= esik_skoru:
            sonuclar.append({
                'id': row['id'],
                'ad_soyad': f"{row['ad']} {row['soyad']}",
                'skor': round(toplam_skor, 2),
                'risk_seviyesi': "KRİTİK" if toplam_skor > 90 else "YÜKSEK"
            })

    # Hiç eşleşme bulunamazsa boş ama şemasız bir DataFrame yerine,
    # beklenen kolonlara sahip boş bir DataFrame döndürelim ki hata vermesin.
    if not sonuclar:
        return pd.DataFrame(columns=['id', 'ad_soyad', 'skor', 'risk_seviyesi'])

    return pd.DataFrame(sonuclar).sort_values(by='skor', ascending=False)

# --- TEST SENARYOSU ---
# Veritabanında "Ali Çelik" olduğunu varsayalım, biz "Çelik Alim" olarak giriyoruz.
test_kullanici = {
    'ad': 'Alim', 
    'soyad': 'Çelik', 
    'uyruk': 'TR',
    'dogum_tarihi': '1990-01-01', # Veritabanındaki tarihle aynı olmalı
    'anne_adi': 'Fatma',
    'meslek': 'Mühendis'
}

print("\n--- Analiz Başlatılıyor (10.000 Kayıt Taranıyor) ---")
riskli_kayitlar = benzerlik_analizi_yap(test_kullanici, db_df)

if not riskli_kayitlar.empty:
    print("\n⚠️  BENZERLİK ALERTI YANIYOR! ⚠️")
    print(riskli_kayitlar.to_string(index=False))
else:
    print("\n✅ Temiz Kayıt: Benzer bir kullanıcı bulunamadı.")