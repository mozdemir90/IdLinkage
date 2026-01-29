from faker import Faker
import random
import pandas as pd

dummy_list = []

# Ülke kodları (Türk + çeşitli Afrika ve diğer ülkeler)
foreign_nationalities = [
    # Türkiye
    "TR",
    # Afrika ülkeleri
    "NG",  # Nijerya
    "EG",  # Mısır
    "ZA",  # Güney Afrika
    "KE",  # Kenya
    "ET",  # Etiyopya
    "GH",  # Gana
    "DZ",  # Cezayir
    "MA",  # Fas
    "TN",  # Tunus
    "SN",  # Senegal
    # Diğer ülkeler
    "US",
    "DE",
    "FR",
    "GB",
    "IT",
    "ES",
    "NL",
    "RU",
    "CN",
    "JP",
]

# Uyruk -> Faker locale eşleştirmesi
nationality_to_locale = {
    "TR": "tr_TR",
    "US": "en_US",
    "GB": "en_GB",
    "DE": "de_DE",
    "FR": "fr_FR",
    "IT": "it_IT",
    "ES": "es_ES",
    "NL": "nl_NL",
    # Rus uyruklar için de Latin alfabesi (İngilizce) kullan
    "RU": "en_US",
    # Çin ve Japon uyrukları için de Latin alfabeli isimler kullan
    "CN": "en_US",
    "JP": "en_US",
    # Afrika ülkeleri için çoğunlukla İngilizce / Fransızca isimler kullanıyoruz
    "NG": "en_US",
    "EG": "en_US",
    "ZA": "en_US",
    "KE": "en_US",
    "ET": "en_US",
    "GH": "en_US",
    "DZ": "fr_FR",
    "MA": "fr_FR",
    "TN": "fr_FR",
    "SN": "fr_FR",
}

# Aynı locale'i tekrar tekrar oluşturmamak için cache
faker_cache: dict[str, Faker] = {}


def get_faker_for_nationality(nationality: str) -> Faker:
    locale = nationality_to_locale.get(nationality, "en_US")
    if locale not in faker_cache:
        faker_cache[locale] = Faker(locale)
    return faker_cache[locale]


for i in range(10000):  # 100 yerine 10.000 yapabilirsiniz
    uyruk = random.choice(foreign_nationalities)
    fake = get_faker_for_nationality(uyruk)

    dummy_list.append(
        {
            "id": i,
            "ad": fake.first_name(),
            "soyad": fake.last_name(),
            "uyruk": uyruk,
            "dogum_tarihi": fake.date_of_birth(
                minimum_age=18, maximum_age=90
            ).strftime("%Y-%m-%d"),
            "anne_adi": fake.first_name_female(),
            "baba_adi": fake.first_name_male(),
            "meslek": fake.job(),
        }
    )

db_genisletilmis = pd.DataFrame(dummy_list)
print(db_genisletilmis.head())
db_genisletilmis.to_excel("dummy_veri.xlsx", index=False)