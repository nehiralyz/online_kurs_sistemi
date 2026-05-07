# 🎓 Online Kurs Platformu Yönetim Sistemi

Bu proje, **Nesne Yönelimli Programlama (OOP)** prensipleri kullanılarak Python dili ile geliştirilmiş modern bir Online Kurs ve Öğrenci Yönetim sistemidir (Örn: Udemy, Coursera simülasyonu). 

Geleneksel terminal ekranlarının aksine, kullanıcı deneyimini (UX) artırmak amacıyla **PyQt6** kütüphanesi kullanılarak karanlık tema (Dark Mode) destekli, modern bir masaüstü arayüzü (GUI) tasarlanmıştır.

---

## 🛠️ Kullanılan Teknolojiler

* **Programlama Dili:** Python 3.10+
* **Arayüz (GUI) Kütüphanesi:** PyQt6
* **Veri Yapıları:** Listeler (List) ve Sınıf İçi Koleksiyonlar
* **Tasarım Deseni:** Nesne Yönelimli Programlama (Object-Oriented Programming)

---

## 🏗️ Proje Mimarisi (Sınıflar ve OOP Yapısı)

Proje, 3 ana sınıfın birbirleriyle etkileşime girmesiyle (Composition) tasarlanmıştır:

1. **`Egitmen` Sınıfı:** Eğitmenin adını ve uzmanlık alanını tutan temel sınıftır.
2. **`Ogrenci` Sınıfı:** Sisteme giren öğrencinin kimlik bilgilerini ve `kayitli_kurslar` listesini barındırır. `kurs_listesi()` metodu ile öğrencinin aldığı eğitimler raporlanır.
3. **`Kurs` Sınıfı:** İşin "Business Logic" (İş Mantığı) kısmıdır. İçerisinde `Egitmen` nesnesi barındırır. En kritik metot olan **`ogrenci_kaydet()`**, öğrenciyi kursa eklemeden önce *kontenjan sınırını* ve *mükerrer kayıt* (aynı kursa 2 kez yazılma) durumunu kontrol eder.

---

## ⚙️ Kurulum ve Çalıştırma Adımları

Projeyi kendi bilgisayarınızda çalıştırmak için aşağıdaki adımları izleyin:

**1. Gerekli Kütüphaneyi Kurun**
Projenin görsel arayüzünün çalışması için PyQt6 kütüphanesinin yüklü olması gerekmektedir:
```bash
pip install PyQt6