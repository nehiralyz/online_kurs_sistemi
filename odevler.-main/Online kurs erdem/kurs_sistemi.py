import sqlite3
from datetime import datetime

# ──────────────────────────────────────────────────────────────
# SINIF 1: Eğitmen
# ──────────────────────────────────────────────────────────────
class Egitmen:
    def __init__(self, ad: str, uzmanlik: str):
        self.ad = ad
        self.uzmanlik = uzmanlik

# ──────────────────────────────────────────────────────────────
# SINIF 2: Kurs
# ──────────────────────────────────────────────────────────────
class Kurs:
    def __init__(self, kurs_id: int, kurs_adi: str, egitmen: Egitmen, kontenjan: int):
        self.kurs_id = kurs_id
        self.kurs_adi = kurs_adi
        self.egitmen = egitmen
        self.kontenjan = kontenjan

    def ogrenci_kaydet(self):
        """Kursa öğrenci kayıt olunca kontenjanı düşürür."""
        if self.kontenjan > 0:
            self.kontenjan -= 1
            return True
        return False

# ──────────────────────────────────────────────────────────────
# SINIF 3: Öğrenci
# ──────────────────────────────────────────────────────────────
class Ogrenci:
    def __init__(self, ogrenci_id: int, ad: str, email: str):
        self.ogrenci_id = ogrenci_id
        self.ad = ad
        self.email = email

    def kurs_listesi(self, db_manager):
        """Öğrencinin kayıtlı olduğu kursları veritabanından çeker."""
        return db_manager.ogrenci_kurslari_getir(self.ogrenci_id)

# ──────────────────────────────────────────────────────────────
# SINIF 4: Kullanıcı (Admin / Normal Kullanıcı)
# ──────────────────────────────────────────────────────────────
class Kullanici:
    def __init__(self, kullanici_id: int, ad: str, email: str, sifre: str, rol: str = "admin"):
        self.kullanici_id = kullanici_id
        self.ad = ad
        self.email = email
        self.sifre = sifre
        self.rol = rol

# ──────────────────────────────────────────────────────────────
# SİSTEM YÖNETİCİSİ (Veritabanı Entegrasyonu)
# ──────────────────────────────────────────────────────────────
class AkademiSistemi:
    def __init__(self, db_name="akademi.db"):
        self.db_name = db_name
        self._init_db()

    def _init_db(self):
        """Tabloları oluşturur."""
        with sqlite3.connect(self.db_name) as conn:
            c = conn.cursor()
            c.execute('''CREATE TABLE IF NOT EXISTS kurslar 
                         (id INTEGER PRIMARY KEY, ad TEXT, egitmen TEXT, uzmanlik TEXT, kontenjan INTEGER)''')
            c.execute('''CREATE TABLE IF NOT EXISTS ogrenciler 
                         (id INTEGER PRIMARY KEY, ad TEXT, email TEXT UNIQUE)''')
            c.execute('''CREATE TABLE IF NOT EXISTS kayitlar 
                         (id INTEGER PRIMARY KEY AUTOINCREMENT, kurs_id INTEGER, ogrenci_id INTEGER, tarih TEXT)''')
            c.execute('''CREATE TABLE IF NOT EXISTS kullanicilar 
                         (id INTEGER PRIMARY KEY, ad TEXT, email TEXT UNIQUE, sifre TEXT, rol TEXT)''')
            conn.commit()

    # --- Kurs İşlemleri ---
    def kurs_ekle(self, kurs: Kurs):
        with sqlite3.connect(self.db_name) as conn:
            c = conn.cursor()
            try:
                c.execute("INSERT INTO kurslar (id, ad, egitmen, uzmanlik, kontenjan) VALUES (?, ?, ?, ?, ?)",
                          (kurs.kurs_id, kurs.kurs_adi, kurs.egitmen.ad, kurs.egitmen.uzmanlik, kurs.kontenjan))
                conn.commit()
                return True, "Kurs başarıyla açıldı."
            except sqlite3.IntegrityError:
                return False, "Bu ID ile bir kurs zaten mevcut."

    def get_tum_kurslar(self):
        kurslar = []
        with sqlite3.connect(self.db_name) as conn:
            c = conn.cursor()
            c.execute("SELECT id, ad, egitmen, uzmanlik, kontenjan FROM kurslar")
            for r in c.fetchall():
                egitmen_obj = Egitmen(r[2], r[3])
                kurslar.append(Kurs(r[0], r[1], egitmen_obj, r[4]))
        return kurslar

    def kurs_sil(self, kurs_id):
        with sqlite3.connect(self.db_name) as conn:
            c = conn.cursor()
            c.execute("DELETE FROM kurslar WHERE id=?", (kurs_id,))
            c.execute("DELETE FROM kayitlar WHERE kurs_id=?", (kurs_id,)) # İlgili kayıtları da sil
            conn.commit()
        return True, "Kurs ve ilgili tüm kayıtlar silindi."

    # --- Öğrenci İşlemleri ---
    def ogrenci_ekle(self, ogrenci: Ogrenci):
        with sqlite3.connect(self.db_name) as conn:
            c = conn.cursor()
            c.execute("SELECT id FROM ogrenciler WHERE email=?", (ogrenci.email,))
            if c.fetchone():
                return False, "Bu email adresi ile kayıtlı bir öğrenci zaten var."
            try:
                c.execute("INSERT INTO ogrenciler (id, ad, email) VALUES (?, ?, ?)",
                          (ogrenci.ogrenci_id, ogrenci.ad, ogrenci.email))
                conn.commit()
                return True, "Öğrenci sisteme eklendi."
            except sqlite3.IntegrityError:
                return False, "Bu ID ile bir öğrenci zaten var."

    def get_tum_ogrenciler(self):
        ogrenciler = []
        with sqlite3.connect(self.db_name) as conn:
            c = conn.cursor()
            c.execute("SELECT id, ad, email FROM ogrenciler")
            for r in c.fetchall():
                ogrenciler.append(Ogrenci(r[0], r[1], r[2]))
        return ogrenciler

    def ogrenci_sil(self, o_id):
        with sqlite3.connect(self.db_name) as conn:
            c = conn.cursor()
            c.execute("DELETE FROM ogrenciler WHERE id=?", (o_id,))
            c.execute("DELETE FROM kayitlar WHERE ogrenci_id=?", (o_id,))
            conn.commit()
        return True, "Öğrenci sistemden silindi."

    # --- Kayıt İşlemleri ---
    def kursa_kayit_yap(self, kurs_id: int, ogrenci_id: int):
        with sqlite3.connect(self.db_name) as conn:
            c = conn.cursor()
            # Öğrenci zaten kayıtlı mı kontrol et
            c.execute("SELECT * FROM kayitlar WHERE kurs_id=? AND ogrenci_id=?", (kurs_id, ogrenci_id))
            if c.fetchone():
                return False, "Öğrenci zaten bu kursa kayıtlı!"

            # Kurs kontenjanını kontrol et
            c.execute("SELECT kontenjan FROM kurslar WHERE id=?", (kurs_id,))
            kurs_data = c.fetchone()
            if not kurs_data: return False, "Kurs bulunamadı."
            if kurs_data[0] <= 0: return False, "Maalesef bu kursun kontenjanı dolmuş!"

            # Kayıt işlemi
            tarih = datetime.now().strftime("%Y-%m-%d %H:%M")
            c.execute("INSERT INTO kayitlar (kurs_id, ogrenci_id, tarih) VALUES (?, ?, ?)",
                      (kurs_id, ogrenci_id, tarih))
            
            # Kontenjanı düşür
            yeni_kontenjan = kurs_data[0] - 1
            c.execute("UPDATE kurslar SET kontenjan=? WHERE id=?", (yeni_kontenjan, kurs_id))
            conn.commit()
            return True, "Öğrenci kursa başarıyla kaydedildi."

    # --- Kullanıcı İşlemleri ---
    def kullanici_ekle(self, kullanici: Kullanici):
        with sqlite3.connect(self.db_name) as conn:
            c = conn.cursor()
            c.execute("SELECT id FROM kullanicilar WHERE email=?", (kullanici.email,))
            if c.fetchone():
                return False, "Bu email adresi ile kayıtlı bir kullanıcı zaten var."
            try:
                c.execute("INSERT INTO kullanicilar (id, ad, email, sifre, rol) VALUES (?, ?, ?, ?, ?)",
                          (kullanici.kullanici_id, kullanici.ad, kullanici.email, kullanici.sifre, kullanici.rol))
                conn.commit()
                return True, "Kullanıcı başarıyla eklendi."
            except sqlite3.IntegrityError:
                return False, "Bu ID ile bir kullanıcı zaten var."

    def get_tum_kullanicilar(self):
        kullanicilar = []
        with sqlite3.connect(self.db_name) as conn:
            c = conn.cursor()
            c.execute("SELECT id, ad, email, sifre, rol FROM kullanicilar")
            for r in c.fetchall():
                kullanicilar.append(Kullanici(r[0], r[1], r[2], r[3], r[4]))
        return kullanicilar

    def kullanici_giris(self, ad: str, sifre: str):
        with sqlite3.connect(self.db_name) as conn:
            c = conn.cursor()
            c.execute("SELECT id, ad, email, rol FROM kullanicilar WHERE lower(ad)=lower(?) AND sifre=?", (ad, sifre))
            row = c.fetchone()
            if row:
                return Kullanici(row[0], row[1], row[2], sifre, row[3])
        return None

    def ogrenci_giris(self, ad: str, sifre: str):
        """Öğrencilerin kendi adları ile giriş yapmaları için"""
        with sqlite3.connect(self.db_name) as conn:
            c = conn.cursor()
            c.execute("SELECT id, ad, email FROM ogrenciler WHERE lower(ad)=lower(?)", (ad,))
            row = c.fetchone()
            if row and sifre == "12345":  # Tüm öğrenciler için aynı şifre
                return Ogrenci(row[0], row[1], row[2])
        return None

    def egitmen_giris(self, ad: str, sifre: str):
        """Eğitmenlerin kendi adları ile giriş yapmaları için"""
        with sqlite3.connect(self.db_name) as conn:
            c = conn.cursor()
            c.execute("SELECT DISTINCT egitmen, uzmanlik FROM kurslar WHERE lower(egitmen)=lower(?)", (ad,))
            row = c.fetchone()
            if row and sifre == "12345":  # Tüm eğitmenler için aynı şifre
                return Egitmen(row[0], row[1])  # egitmen adı ve uzmanlık
        return None

    def get_dashboard_istatistikleri(self):
        """Dashboard için temel istatistikleri döndürür"""
        with sqlite3.connect(self.db_name) as conn:
            c = conn.cursor()
            # Toplam kurs sayısı
            c.execute("SELECT COUNT(*) FROM kurslar")
            toplam_kurs = c.fetchone()[0]

            # Toplam öğrenci sayısı
            c.execute("SELECT COUNT(*) FROM ogrenciler")
            toplam_ogrenci = c.fetchone()[0]

            # Toplam kayıt sayısı
            c.execute("SELECT COUNT(*) FROM kayitlar")
            toplam_kayit = c.fetchone()[0]

            # Açık kurs sayısı (kontenjanı > 0 olanlar)
            c.execute("SELECT COUNT(*) FROM kurslar WHERE kontenjan > 0")
            acik_kurs = c.fetchone()[0]

        return {
            "toplam_kurs": toplam_kurs,
            "toplam_ogrenci": toplam_ogrenci,
            "toplam_kayit": toplam_kayit,
            "acik_kurs": acik_kurs
        }

    def get_aktif_kayitlar(self):
        kayitlar = []
        with sqlite3.connect(self.db_name) as conn:
            c = conn.cursor()
            c.execute("""
                SELECT k.id, kr.ad, o.ad, k.tarih 
                FROM kayitlar k
                JOIN kurslar kr ON k.kurs_id = kr.id
                JOIN ogrenciler o ON k.ogrenci_id = o.id
            """)
            for r in c.fetchall():
                kayitlar.append({"kayit_id": r[0], "kurs": r[1], "ogrenci": r[2], "tarih": r[3]})
        return kayitlar