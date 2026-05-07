"""
============================================================
  E-AKADEMİ YÖNETİM SİSTEMİ — PyQt5 Arayüzü
============================================================
"""

import sys
import sqlite3
from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QPushButton, QTableWidget, QTableWidgetItem, QFrame,
    QStackedWidget, QHeaderView, QLineEdit, QGridLayout,
    QSpinBox, QComboBox, QMessageBox, QAbstractItemView, QGraphicsDropShadowEffect, QDialog,
    QRadioButton, QButtonGroup
)
from PyQt5.QtCore import Qt, QTimer
from PyQt5.QtGui import QFont, QColor, QPalette
from datetime import datetime

from kurs_sistemi import AkademiSistemi, Kurs, Ogrenci, Egitmen, Kullanici

# ══════════════════════════════════════════════════════════
#  EĞİTİM TEMASI RENK PALETİ
# ══════════════════════════════════════════════════════════
C = {
    "bg":        "#F0F4F8", "sidebar":   "#1A252C", "card":      "#FFFFFF",
    "border":    "#DDE2E5", "accent":    "#3B82F6", "accent2":   "#2563EB",
    "success":   "#10B981", "warning":   "#F59E0B", "danger":    "#EF4444",
    "text":      "#1E293B", "text_sub":  "#64748B", "text_dim":  "#94A3B8",
    "row_alt":   "#F8FAFC", "row_sel":   "#EFF6FF", "input_bg":  "#FFFFFF",
}

def card_ss(): return f"background:{C['card']}; border:1px solid {C['border']}; border-radius:12px;"
def btn_primary_ss(): return f"QPushButton{{background:{C['accent']};color:#fff;border:none;border-radius:8px;padding:9px 18px;font-weight:bold;}} QPushButton:hover{{background:{C['accent2']};}}"
def btn_success_ss(): return f"QPushButton{{background:{C['success']};color:#fff;border:none;border-radius:8px;padding:9px 18px;font-weight:bold;}} QPushButton:hover{{background:#059669;}}"
def btn_danger_ss(): return f"QPushButton{{background:{C['danger']};color:#fff;border:none;border-radius:8px;padding:9px 18px;font-weight:bold;}} QPushButton:hover{{background:#DC2626;}}"
def input_ss(): return f"QLineEdit,QSpinBox{{background:{C['input_bg']};color:{C['text']};border:1px solid {C['border']};border-radius:8px;padding:12px 16px;font-size:14px;font-family:'Segoe UI';}} QLineEdit:focus{{border:1px solid {C['accent']};}}"

TABLE_SS = f"""
    QTableWidget{{background:{C['card']};color:{C['text']};border:none;gridline-color:{C['border']};selection-background-color:{C['row_sel']};alternate-background-color:{C['row_alt']};}}
    QTableWidget::item{{padding:10px;border-bottom:1px solid {C['border']};}}
    QHeaderView::section{{background:{C['bg']};color:{C['text_sub']};padding:10px;border:none;border-bottom:2px solid {C['border']};font-weight:bold;text-transform:uppercase;}}
"""

def shadow(widget):
    fx = QGraphicsDropShadowEffect(widget); fx.setBlurRadius(20); fx.setColor(QColor(0,0,0, 25)); fx.setOffset(0, 4)
    widget.setGraphicsEffect(fx)

# ══════════════════════════════════════════════════════════
#  GİRİŞ EKRANI
# ══════════════════════════════════════════════════════════
class LoginWindow(QDialog):
    def __init__(self, sistem: AkademiSistemi):
        super().__init__()
        self.sistem = sistem
        self.kullanici = None
        self.ogrenci = None
        self.egitmen = None
        self.giris_turu = "admin"  # admin, ogrenci, egitmen
        self.setWindowTitle("Sisteme Giriş - E-Akademi")
        self.setFixedSize(350, 480); self.setStyleSheet(f"QDialog{{background:{C['bg']};}}")
        self._build_ui()

    def _build_ui(self):
        lay = QVBoxLayout(self); lay.setContentsMargins(40, 40, 40, 40); lay.setSpacing(15)
        lbl_icon = QLabel("🎓"); lbl_icon.setAlignment(Qt.AlignCenter); lbl_icon.setStyleSheet(f"font-size: 50px; color:{C['accent']};")
        lay.addWidget(lbl_icon)
        lbl_title = QLabel("E-Akademi\nPlatformu"); lbl_title.setAlignment(Qt.AlignCenter)
        lbl_title.setStyleSheet(f"font-size: 20px; font-weight: bold; color:{C['text']}; margin-bottom: 20px;")
        lay.addWidget(lbl_title)

        form = QFrame(); form.setStyleSheet(card_ss()); shadow(form)
        flay = QVBoxLayout(form); flay.setContentsMargins(20, 25, 20, 25); flay.setSpacing(15)
        self.inp_kullanici = QLineEdit(); self.inp_kullanici.setPlaceholderText("Kullanıcı Adı"); self.inp_kullanici.setStyleSheet(input_ss())
        self.inp_sifre = QLineEdit(); self.inp_sifre.setPlaceholderText("Şifre"); self.inp_sifre.setEchoMode(QLineEdit.Password); self.inp_sifre.setStyleSheet(input_ss())
        
        btn_giris = QPushButton("Sisteme Giriş"); btn_giris.setStyleSheet(btn_primary_ss()); btn_giris.clicked.connect(self._kontrol)
        
        flay.addWidget(self.inp_kullanici); flay.addWidget(self.inp_sifre); flay.addWidget(btn_giris)
        lay.addWidget(form); lay.addStretch()

    def _kontrol(self):
        kul_ad = self.inp_kullanici.text().strip()
        sifre = self.inp_sifre.text().strip()
        if not kul_ad or not sifre:
            QMessageBox.warning(self, "Hata", "Lütfen kullanıcı adı ve şifre girin.")
            return

        kullanici = self.sistem.kullanici_giris(kul_ad, sifre)
        if kullanici:
            self.kullanici = kullanici
            self.accept()
        else:
            QMessageBox.warning(self, "Hata", "Hatalı giriş veya kullanıcı bulunamadı.")
            self.inp_sifre.clear()

# ══════════════════════════════════════════════════════════
#  BİLEŞENLER
# ══════════════════════════════════════════════════════════
class SideBtn(QPushButton):
    def __init__(self, metin, parent=None):
        super().__init__(metin, parent)
        self.setCheckable(True); self.setFixedHeight(50); self.setCursor(Qt.PointingHandCursor); self._refresh(False)

    def _refresh(self, aktif):
        if aktif:
            self.setStyleSheet(f"QPushButton{{background:{C['accent']};color:#fff;border:none;border-radius:8px;text-align:left;padding-left:20px;margin:0 10px;font-weight:bold;}}")
        else:
            self.setStyleSheet(f"QPushButton{{background:transparent;color:{C['text_dim']};border:none;border-radius:8px;text-align:left;padding-left:20px;margin:0 10px;}} QPushButton:hover{{color:#fff;background:rgba(255,255,255,0.1);}}")
    def setChecked(self, v): super().setChecked(v); self._refresh(v)

class KpiCard(QFrame):
    def __init__(self, baslik, deger, renk):
        super().__init__()
        self.setFixedHeight(100); self.setStyleSheet(f"QFrame{{background:{C['card']};border:1px solid {C['border']};border-radius:12px;border-left:4px solid {renk};}}"); shadow(self)
        lay = QVBoxLayout(self); lay.setContentsMargins(20, 15, 20, 15)
        lbl_t = QLabel(baslik.upper()); lbl_t.setStyleSheet(f"color:{C['text_sub']};font-size:11px;font-weight:bold;background:transparent;")
        lbl_v = QLabel(str(deger)); lbl_v.setStyleSheet(f"color:{renk};font-size:28px;font-weight:bold;background:transparent;")
        lay.addWidget(lbl_t); lay.addWidget(lbl_v)

# ══════════════════════════════════════════════════════════
#  SAYFALAR
# ══════════════════════════════════════════════════════════
class DashboardPage(QWidget):
    def __init__(self, sistem: AkademiSistemi):
        super().__init__(); self.sistem = sistem; self._build()

    def _build(self):
        lay = QVBoxLayout(self); lay.setContentsMargins(30, 20, 30, 20); lay.setSpacing(20)
        lbl = QLabel("📊  Akademi Özeti"); lbl.setStyleSheet(f"color:{C['text']};font-size:22px;font-weight:bold;")
        lay.addWidget(lbl)
        
        self.kpi_row = QHBoxLayout(); lay.addLayout(self.kpi_row)
        
        header_lay = QHBoxLayout()
        sub = QLabel("Son Kayıtlar"); sub.setStyleSheet(f"color:{C['text_sub']};font-weight:bold;")
        header_lay.addWidget(sub); header_lay.addStretch()
        
        self.inp_ara = QLineEdit(); self.inp_ara.setPlaceholderText("🔍 Kurs veya Öğrenci Ara..."); self.inp_ara.setStyleSheet(input_ss() + "border-radius: 15px;")
        self.inp_ara.setFixedWidth(250); self.inp_ara.textChanged.connect(self._filtrele)
        header_lay.addWidget(self.inp_ara); lay.addLayout(header_lay)

        self.tablo = QTableWidget(); self.tablo.setColumnCount(4); self.tablo.setHorizontalHeaderLabels(["Kayıt ID", "Kurs Adı", "Öğrenci Adı", "Kayıt Tarihi"])
        self.tablo.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch); self.tablo.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.tablo.setEditTriggers(QAbstractItemView.NoEditTriggers); self.tablo.verticalHeader().setVisible(False); self.tablo.setAlternatingRowColors(True)
        self.tablo.setStyleSheet(TABLE_SS); lay.addWidget(self.tablo)
        self.refresh()

    def refresh(self):
        istatistik = self.sistem.get_dashboard_istatistikleri()
        kayitlar = self.sistem.get_aktif_kayitlar()

        while self.kpi_row.count():
            item = self.kpi_row.takeAt(0)
            if item.widget(): item.widget().deleteLater()

        self.kpi_row.addWidget(KpiCard("Toplam Kurs", istatistik["toplam_kurs"], C['accent']))
        self.kpi_row.addWidget(KpiCard("Kayıtlı Öğrenci", istatistik["toplam_ogrenci"], C['success']))
        self.kpi_row.addWidget(KpiCard("Toplam Kayıt", istatistik["toplam_kayit"], C['warning']))
        self.kpi_row.addWidget(KpiCard("Açık Kurs", istatistik["acik_kurs"], C['text_sub']))

        self.tablo.setRowCount(0)
        for k in kayitlar:
            r = self.tablo.rowCount(); self.tablo.insertRow(r)
            self.tablo.setItem(r, 0, QTableWidgetItem(str(k["kayit_id"])))
            self.tablo.setItem(r, 1, QTableWidgetItem(k["kurs"]))
            self.tablo.setItem(r, 2, QTableWidgetItem(k["ogrenci"]))
            self.tablo.setItem(r, 3, QTableWidgetItem(k["tarih"]))
        self._filtrele(self.inp_ara.text())

    def _filtrele(self, metin):
        metin = metin.lower()
        for i in range(self.tablo.rowCount()):
            kurs_item = self.tablo.item(i, 1)
            ogr_item = self.tablo.item(i, 2)
            goster = False
            if kurs_item and metin in kurs_item.text().lower(): goster = True
            if ogr_item and metin in ogr_item.text().lower(): goster = True
            self.tablo.setRowHidden(i, not goster)

class KursPage(QWidget):
    def __init__(self, sistem: AkademiSistemi, dashboard: DashboardPage):
        super().__init__(); self.sistem = sistem; self.dashboard = dashboard; self._build()

    def _build(self):
        lay = QVBoxLayout(self); lay.setContentsMargins(30, 20, 30, 20); lay.setSpacing(20)
        lbl = QLabel("📚  Kurs Yönetimi"); lbl.setStyleSheet(f"color:{C['text']};font-size:22px;font-weight:bold;")
        lay.addWidget(lbl)

        f = QFrame(); f.setStyleSheet(card_ss()); shadow(f); fl = QHBoxLayout(f)
        self.inp_id = QSpinBox(); self.inp_id.setRange(1, 9999); self.inp_id.setStyleSheet(input_ss())
        self.inp_ad = QLineEdit(); self.inp_ad.setPlaceholderText("Kurs Adı (örn: Python 101)"); self.inp_ad.setStyleSheet(input_ss())
        self.inp_egitmen = QLineEdit(); self.inp_egitmen.setPlaceholderText("Eğitmen Adı"); self.inp_egitmen.setStyleSheet(input_ss())
        self.inp_uzmanlik = QLineEdit(); self.inp_uzmanlik.setPlaceholderText("Uzmanlık Alanı"); self.inp_uzmanlik.setStyleSheet(input_ss())
        self.inp_kontenjan = QSpinBox(); self.inp_kontenjan.setRange(1, 500); self.inp_kontenjan.setStyleSheet(input_ss())
        
        btn_ekle = QPushButton("Kurs Aç"); btn_ekle.setStyleSheet(btn_success_ss()); btn_ekle.clicked.connect(self._ekle)
        btn_sil = QPushButton("Sil"); btn_sil.setStyleSheet(btn_danger_ss()); btn_sil.clicked.connect(self._sil)
        
        v1 = QVBoxLayout(); v1.addWidget(QLabel("ID:")); v1.addWidget(self.inp_id)
        v2 = QVBoxLayout(); v2.addWidget(QLabel("Kurs Adı:")); v2.addWidget(self.inp_ad)
        v3 = QVBoxLayout(); v3.addWidget(QLabel("Eğitmen:")); v3.addWidget(self.inp_egitmen)
        v4 = QVBoxLayout(); v4.addWidget(QLabel("Uzmanlık:")); v4.addWidget(self.inp_uzmanlik)
        v5 = QVBoxLayout(); v5.addWidget(QLabel("Kontenjan:")); v5.addWidget(self.inp_kontenjan)
        
        for v in [v1, v2, v3, v4, v5]: fl.addLayout(v)
        fl.addWidget(btn_ekle); fl.addWidget(btn_sil); lay.addWidget(f)

        self.tablo = QTableWidget(); self.tablo.setColumnCount(5); self.tablo.setHorizontalHeaderLabels(["Kurs ID", "Kurs Adı", "Eğitmen", "Uzmanlık", "Kalan Kontenjan"])
        self.tablo.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch); self.tablo.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.tablo.setEditTriggers(QAbstractItemView.NoEditTriggers); self.tablo.verticalHeader().setVisible(False); self.tablo.setStyleSheet(TABLE_SS)
        lay.addWidget(self.tablo); self.refresh()

    def refresh(self):
        self.tablo.setRowCount(0)
        for k in self.sistem.get_tum_kurslar():
            r = self.tablo.rowCount(); self.tablo.insertRow(r)
            self.tablo.setItem(r, 0, QTableWidgetItem(str(k.kurs_id)))
            self.tablo.setItem(r, 1, QTableWidgetItem(k.kurs_adi))
            self.tablo.setItem(r, 2, QTableWidgetItem(k.egitmen.ad))
            self.tablo.setItem(r, 3, QTableWidgetItem(k.egitmen.uzmanlik))
            
            kont = QTableWidgetItem(str(k.kontenjan))
            if k.kontenjan == 0: kont.setForeground(QColor(C['danger']))
            self.tablo.setItem(r, 4, kont)

    def _ekle(self):
        if not self.inp_ad.text() or not self.inp_egitmen.text(): return QMessageBox.warning(self, "Hata", "Tüm alanları doldurun!")
        egitmen = Egitmen(self.inp_egitmen.text(), self.inp_uzmanlik.text())
        k = Kurs(self.inp_id.value(), self.inp_ad.text(), egitmen, self.inp_kontenjan.value())
        ok, msg = self.sistem.kurs_ekle(k)
        if ok: self.refresh(); self.dashboard.refresh()
        else: QMessageBox.warning(self, "Hata", msg)

    def _sil(self):
        self.sistem.kurs_sil(self.inp_id.value()); self.refresh(); self.dashboard.refresh()

class OgrenciPage(QWidget):
    def __init__(self, sistem: AkademiSistemi):
        super().__init__(); self.sistem = sistem; self._build()

    def _build(self):
        lay = QVBoxLayout(self); lay.setContentsMargins(30, 20, 30, 20); lay.setSpacing(20)
        lbl = QLabel("👨‍🎓  Öğrenci Yönetimi"); lbl.setStyleSheet(f"color:{C['text']};font-size:22px;font-weight:bold;")
        lay.addWidget(lbl)

        f = QFrame(); f.setStyleSheet(card_ss()); shadow(f); fl = QHBoxLayout(f)
        self.inp_id = QSpinBox(); self.inp_id.setRange(1, 9999); self.inp_id.setStyleSheet(input_ss())
        self.inp_ad = QLineEdit(); self.inp_ad.setPlaceholderText("Öğrenci Ad Soyad"); self.inp_ad.setStyleSheet(input_ss())
        self.inp_email = QLineEdit(); self.inp_email.setPlaceholderText("Email Adresi"); self.inp_email.setStyleSheet(input_ss())
        
        btn_ekle = QPushButton("Öğrenci Ekle"); btn_ekle.setStyleSheet(btn_success_ss()); btn_ekle.clicked.connect(self._ekle)
        btn_sil = QPushButton("Sil"); btn_sil.setStyleSheet(btn_danger_ss()); btn_sil.clicked.connect(self._sil)
        
        fl.addWidget(QLabel("Öğrenci ID:")); fl.addWidget(self.inp_id)
        fl.addWidget(QLabel("Ad:")); fl.addWidget(self.inp_ad)
        fl.addWidget(QLabel("Email:")); fl.addWidget(self.inp_email)
        fl.addWidget(btn_ekle); fl.addWidget(btn_sil)
        lay.addWidget(f)

        self.tablo = QTableWidget(); self.tablo.setColumnCount(3); self.tablo.setHorizontalHeaderLabels(["ID", "Ad Soyad", "Email"])
        self.tablo.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch); self.tablo.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.tablo.setEditTriggers(QAbstractItemView.NoEditTriggers); self.tablo.verticalHeader().setVisible(False); self.tablo.setStyleSheet(TABLE_SS)
        lay.addWidget(self.tablo); self.refresh()

    def refresh(self):
        self.tablo.setRowCount(0)
        for o in self.sistem.get_tum_ogrenciler():
            r = self.tablo.rowCount(); self.tablo.insertRow(r)
            self.tablo.setItem(r, 0, QTableWidgetItem(str(o.ogrenci_id)))
            self.tablo.setItem(r, 1, QTableWidgetItem(o.ad)); self.tablo.setItem(r, 2, QTableWidgetItem(o.email))

    def _ekle(self):
        if not self.inp_ad.text().strip() or not self.inp_email.text().strip():
            return QMessageBox.warning(self, "Hata", "Tüm alanları doldurun!")
        o = Ogrenci(self.inp_id.value(), self.inp_ad.text().strip(), self.inp_email.text().strip())
        ok, msg = self.sistem.ogrenci_ekle(o)
        if ok:
            self.refresh()
        else:
            QMessageBox.warning(self, "Hata", msg)

    def _sil(self):
        self.sistem.ogrenci_sil(self.inp_id.value()); self.refresh()

class KayitPage(QWidget):
    def __init__(self, sistem: AkademiSistemi, dashboard: DashboardPage, kurslar: KursPage):
        super().__init__(); self.sistem = sistem; self.dashboard = dashboard; self.kurslar = kurslar; self._build()

    def _build(self):
        lay = QVBoxLayout(self); lay.setContentsMargins(30, 20, 30, 20); lay.setSpacing(20)
        lbl = QLabel("📝  Kurs Kayıt İşlemleri"); lbl.setStyleSheet(f"color:{C['text']};font-size:22px;font-weight:bold;")
        lay.addWidget(lbl)

        f1 = QFrame(); f1.setStyleSheet(card_ss()); shadow(f1); l1 = QHBoxLayout(f1)
        l1.addWidget(QLabel("Kursa Öğrenci Kaydet: "))
        self.k_ogr = QComboBox(); self.k_ogr.setStyleSheet(input_ss()); self.k_ogr.setFixedWidth(220)
        self.k_kurs = QComboBox(); self.k_kurs.setStyleSheet(input_ss()); self.k_kurs.setFixedWidth(220)
        
        btn_kaydet = QPushButton("Kaydı Tamamla"); btn_kaydet.setStyleSheet(btn_primary_ss()); btn_kaydet.clicked.connect(self._kayit_yap)
        l1.addWidget(self.k_ogr); l1.addWidget(self.k_kurs); l1.addWidget(btn_kaydet); l1.addStretch()
        lay.addWidget(f1); lay.addStretch()
        self.refresh()

    def _kayit_yap(self):
        ogr_id = int(self.k_ogr.currentData() or 0)
        kurs_id = int(self.k_kurs.currentData() or 0)
        if ogr_id <= 0 or kurs_id <= 0:
            return QMessageBox.warning(self, "Hata", "Lütfen kurs ve öğrenci seçin.")

        ok, msg = self.sistem.kursa_kayit_yap(kurs_id, ogr_id)
        QMessageBox.information(self, "Sistem Mesajı", msg)
        if ok:
            self.dashboard.refresh(); self.kurslar.refresh(); self.refresh()

    def refresh(self):
        self.k_ogr.clear(); self.k_kurs.clear()
        for o in self.sistem.get_tum_ogrenciler():
            self.k_ogr.addItem(f"{o.ogrenci_id} - {o.ad}", o.ogrenci_id)
        for k in self.sistem.get_tum_kurslar():
            self.k_kurs.addItem(f"{k.kurs_id} - {k.kurs_adi} ({k.kontenjan} yer)", k.kurs_id)

# ══════════════════════════════════════════════════════════
#  KULLANICI YÖNETİMİ SAYFASI
# ══════════════════════════════════════════════════════════
class KullaniciYonetimPage(QWidget):
    def __init__(self, sistem: AkademiSistemi):
        super().__init__(); self.sistem = sistem; self._build()

    def _build(self):
        lay = QVBoxLayout(self); lay.setContentsMargins(30, 20, 30, 20); lay.setSpacing(20)
        lbl = QLabel("👥 Kullanıcı Yönetimi"); lbl.setStyleSheet(f"color:{C['text']};font-size:22px;font-weight:bold;")
        lay.addWidget(lbl)

        # Yeni kullanıcı ekleme formu
        f = QFrame(); f.setStyleSheet(card_ss()); shadow(f); fl = QHBoxLayout(f)
        self.inp_id = QSpinBox(); self.inp_id.setRange(1, 9999); self.inp_id.setStyleSheet(input_ss())
        self.inp_ad = QLineEdit(); self.inp_ad.setPlaceholderText("Kullanıcı Adı"); self.inp_ad.setStyleSheet(input_ss())
        self.inp_email = QLineEdit(); self.inp_email.setPlaceholderText("Email Adresi"); self.inp_email.setStyleSheet(input_ss())
        self.inp_sifre = QLineEdit(); self.inp_sifre.setPlaceholderText("Şifre"); self.inp_sifre.setEchoMode(QLineEdit.Password); self.inp_sifre.setStyleSheet(input_ss())
        self.inp_rol = QComboBox(); self.inp_rol.addItems(["admin", "user"]); self.inp_rol.setStyleSheet(input_ss())

        btn_ekle = QPushButton("👤 Kullanıcı Ekle"); btn_ekle.setStyleSheet(btn_success_ss()); btn_ekle.clicked.connect(self._ekle)
        btn_sil = QPushButton("🗑️ Sil"); btn_sil.setStyleSheet(btn_danger_ss()); btn_sil.clicked.connect(self._sil)

        fl.addWidget(QLabel("ID:")); fl.addWidget(self.inp_id)
        fl.addWidget(QLabel("Ad:")); fl.addWidget(self.inp_ad)
        fl.addWidget(QLabel("Email:")); fl.addWidget(self.inp_email)
        fl.addWidget(QLabel("Şifre:")); fl.addWidget(self.inp_sifre)
        fl.addWidget(QLabel("Rol:")); fl.addWidget(self.inp_rol)
        fl.addWidget(btn_ekle); fl.addWidget(btn_sil)
        lay.addWidget(f)

        # Kullanıcılar tablosu
        self.tablo = QTableWidget(); self.tablo.setColumnCount(5)
        self.tablo.setHorizontalHeaderLabels(["ID", "Ad", "Email", "Rol", "Son Giriş"])
        self.tablo.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.tablo.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.tablo.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.tablo.verticalHeader().setVisible(False)
        self.tablo.setStyleSheet(TABLE_SS)
        lay.addWidget(self.tablo)
        self.refresh()

    def refresh(self):
        self.tablo.setRowCount(0)
        for k in self.sistem.get_tum_kullanicilar():
            r = self.tablo.rowCount(); self.tablo.insertRow(r)
            self.tablo.setItem(r, 0, QTableWidgetItem(str(k.kullanici_id)))
            self.tablo.setItem(r, 1, QTableWidgetItem(k.ad))
            self.tablo.setItem(r, 2, QTableWidgetItem(k.email))
            self.tablo.setItem(r, 3, QTableWidgetItem(k.rol))
            self.tablo.setItem(r, 4, QTableWidgetItem("Bugün"))  # Son giriş bilgisi

    def _ekle(self):
        if not all([self.inp_ad.text().strip(), self.inp_email.text().strip(), self.inp_sifre.text().strip()]):
            return QMessageBox.warning(self, "Hata", "Tüm alanları doldurun!")

        k = Kullanici(
            self.inp_id.value(),
            self.inp_ad.text().strip(),
            self.inp_email.text().strip(),
            self.inp_sifre.text().strip(),
            self.inp_rol.currentText()
        )
        ok, msg = self.sistem.kullanici_ekle(k)
        if ok:
            self.refresh()
            QMessageBox.information(self, "Başarılı", "Kullanıcı eklendi!")
        else:
            QMessageBox.warning(self, "Hata", msg)

    def _sil(self):
        self.sistem.kullanici_sil(self.inp_id.value())
        self.refresh()
        QMessageBox.information(self, "Başarılı", "Kullanıcı silindi!")

# ══════════════════════════════════════════════════════════
#  RAPORLAR SAYFASI
# ══════════════════════════════════════════════════════════
class RaporPage(QWidget):
    def __init__(self, sistem: AkademiSistemi):
        super().__init__(); self.sistem = sistem; self._build()

    def _build(self):
        lay = QVBoxLayout(self); lay.setContentsMargins(30, 20, 30, 20); lay.setSpacing(20)
        lbl = QLabel("📈 Sistem Raporları"); lbl.setStyleSheet(f"color:{C['text']};font-size:22px;font-weight:bold;")
        lay.addWidget(lbl)

        # Rapor türleri
        rapor_frame = QFrame(); rapor_frame.setStyleSheet(card_ss()); shadow(rapor_frame)
        rapor_lay = QVBoxLayout(rapor_frame); rapor_lay.setSpacing(15)

        btn_kurs_rapor = QPushButton("📚 Kurs Doluluk Raporu"); btn_kurs_rapor.setStyleSheet(btn_primary_ss())
        btn_kurs_rapor.clicked.connect(self._kurs_raporu)

        btn_ogrenci_rapor = QPushButton("👨‍🎓 Öğrenci Kayıt Raporu"); btn_ogrenci_rapor.setStyleSheet(btn_primary_ss())
        btn_ogrenci_rapor.clicked.connect(self._ogrenci_raporu)

        btn_genel_rapor = QPushButton("📊 Genel Sistem Raporu"); btn_genel_rapor.setStyleSheet(btn_primary_ss())
        btn_genel_rapor.clicked.connect(self._genel_rapor)

        rapor_lay.addWidget(btn_kurs_rapor)
        rapor_lay.addWidget(btn_ogrenci_rapor)
        rapor_lay.addWidget(btn_genel_rapor)

        lay.addWidget(rapor_frame)

        # Rapor sonuçları alanı
        self.rapor_alani = QFrame(); self.rapor_alani.setStyleSheet(card_ss()); shadow(self.rapor_alani)
        rapor_alani_lay = QVBoxLayout(self.rapor_alani)
        self.rapor_text = QLabel("Rapor görüntülemek için yukarıdaki butonlardan birini tıklayın.")
        self.rapor_text.setStyleSheet(f"color:{C['text_sub']};font-size:14px;padding:20px;")
        self.rapor_text.setWordWrap(True)
        rapor_alani_lay.addWidget(self.rapor_text)

        lay.addWidget(self.rapor_alani)
        lay.addStretch()

    def refresh(self):
        self.rapor_text.setText("Rapor görüntülemek için yukarıdaki butonlardan birini tıklayın.")

    def _kurs_raporu(self):
        rapor = "📚 KURS DOLULUK RAPORU\n\n"
        kurslar = self.sistem.get_tum_kurslar()

        for kurs in kurslar:
            # Bu kursa kayıtlı öğrenci sayısı
            with sqlite3.connect(self.sistem.db_name) as conn:
                c = conn.cursor()
                c.execute("SELECT COUNT(*) FROM kayitlar WHERE kurs_id = ?", (kurs.kurs_id,))
                kayitli_sayi = c.fetchone()[0]

            toplam_kontenjan = kurs.kontenjan + kayitli_sayi  # Orijinal kontenjan + kayıtlı öğrenciler
            doluluk_orani = (kayitli_sayi / toplam_kontenjan * 100) if toplam_kontenjan > 0 else 0
            rapor += f"• {kurs.kurs_adi}\n"
            rapor += f"  Eğitmen: {kurs.egitmen.ad}\n"
            rapor += f"  Kayıtlı: {kayitli_sayi}/{toplam_kontenjan} öğrenci\n"
            rapor += f"  Doluluk: %{doluluk_orani:.1f}\n\n"

        self.rapor_text.setText(rapor)

    def _ogrenci_raporu(self):
        rapor = "👨‍🎓 ÖĞRENCİ KAYIT RAPORU\n\n"
        ogrenciler = self.sistem.get_tum_ogrenciler()

        for ogr in ogrenciler:
            # Öğrencinin kayıtlı olduğu kurs sayısı
            with sqlite3.connect(self.sistem.db_name) as conn:
                c = conn.cursor()
                c.execute("SELECT COUNT(*) FROM kayitlar WHERE ogrenci_id = ?", (ogr.ogrenci_id,))
                kurs_sayi = c.fetchone()[0]

            rapor += f"• {ogr.ad} ({ogr.email})\n"
            rapor += f"  Kayıtlı Olduğu Kurs Sayısı: {kurs_sayi}\n\n"

        self.rapor_text.setText(rapor)

    def _genel_rapor(self):
        istatistik = self.sistem.get_dashboard_istatistikleri()
        rapor = "📊 GENEL SİSTEM RAPORU\n\n"
        rapor += f"Toplam Kurs Sayısı: {istatistik['toplam_kurs']}\n"
        rapor += f"Toplam Öğrenci Sayısı: {istatistik['toplam_ogrenci']}\n"
        rapor += f"Toplam Kayıt Sayısı: {istatistik['toplam_kayit']}\n"
        rapor += f"Açık Kurs Sayısı: {istatistik['acik_kurs']}\n\n"

        # En popüler kurs
        with sqlite3.connect(self.sistem.db_name) as conn:
            c = conn.cursor()
            c.execute("""
                SELECT k.ad, COUNT(kay.kurs_id) as kayit_sayi
                FROM kayitlar kay
                JOIN kurslar k ON kay.kurs_id = k.id
                GROUP BY kay.kurs_id
                ORDER BY kayit_sayi DESC
                LIMIT 1
            """)
            populer = c.fetchone()
            if populer:
                rapor += f"En Popüler Kurs: {populer[0]} ({populer[1]} kayıt)\n"

        self.rapor_text.setText(rapor)

# ══════════════════════════════════════════════════════════
#  SİSTEM AYARLARI SAYFASI
# ══════════════════════════════════════════════════════════
class SistemAyarlariPage(QWidget):
    def __init__(self, sistem: AkademiSistemi):
        super().__init__(); self.sistem = sistem; self._build()

    def _build(self):
        lay = QVBoxLayout(self); lay.setContentsMargins(30, 20, 30, 20); lay.setSpacing(20)
        lbl = QLabel("⚙️ Sistem Ayarları"); lbl.setStyleSheet(f"color:{C['text']};font-size:22px;font-weight:bold;")
        lay.addWidget(lbl)

        # Veritabanı işlemleri
        db_frame = QFrame(); db_frame.setStyleSheet(card_ss()); shadow(db_frame)
        db_lay = QVBoxLayout(db_frame); db_lay.setSpacing(15)

        db_title = QLabel("🗄️ Veritabanı İşlemleri"); db_title.setStyleSheet(f"color:{C['text']};font-size:16px;font-weight:bold;")
        db_lay.addWidget(db_title)

        btn_yedekle = QPushButton("💾 Veritabanını Yedekle"); btn_yedekle.setStyleSheet(btn_primary_ss())
        btn_yedekle.clicked.connect(self._yedekle)

        btn_temizle = QPushButton("🧹 Tüm Verileri Temizle"); btn_temizle.setStyleSheet(btn_danger_ss())
        btn_temizle.clicked.connect(self._temizle)

        btn_test_veri = QPushButton("📝 Test Verisi Ekle"); btn_test_veri.setStyleSheet(btn_success_ss())
        btn_test_veri.clicked.connect(self._test_veri_ekle)

        db_lay.addWidget(btn_yedekle)
        db_lay.addWidget(btn_temizle)
        db_lay.addWidget(btn_test_veri)

        lay.addWidget(db_frame)

        # Sistem bilgileri
        info_frame = QFrame(); info_frame.setStyleSheet(card_ss()); shadow(info_frame)
        info_lay = QVBoxLayout(info_frame); info_lay.setSpacing(10)

        info_title = QLabel("ℹ️ Sistem Bilgileri"); info_title.setStyleSheet(f"color:{C['text']};font-size:16px;font-weight:bold;")
        info_lay.addWidget(info_title)

        self.info_text = QLabel(self._get_sistem_bilgileri())
        self.info_text.setStyleSheet(f"color:{C['text_sub']};font-size:13px;")
        self.info_text.setWordWrap(True)
        info_lay.addWidget(self.info_text)

        lay.addWidget(info_frame)
        lay.addStretch()

    def _get_sistem_bilgileri(self):
        istatistik = self.sistem.get_dashboard_istatistikleri()
        info = f"Veritabanı: {self.sistem.db_name}\n"
        info += f"Toplam Kurs: {istatistik['toplam_kurs']}\n"
        info += f"Toplam Öğrenci: {istatistik['toplam_ogrenci']}\n"
        info += f"Toplam Kayıt: {istatistik['toplam_kayit']}\n"
        info += f"Python Sürümü: {sys.version.split()[0]}"
        return info

    def _yedekle(self):
        import shutil
        from datetime import datetime

        yedek_dosya = f"yedek_{datetime.now().strftime('%Y%m%d_%H%M%S')}.db"
        try:
            shutil.copy2(self.sistem.db_name, yedek_dosya)
            QMessageBox.information(self, "Başarılı", f"Veritabanı yedeklendi: {yedek_dosya}")
        except Exception as e:
            QMessageBox.warning(self, "Hata", f"Yedekleme başarısız: {str(e)}")

    def _temizle(self):
        cevap = QMessageBox.question(
            self, "Onay", "Tüm veriler silinecek! Emin misiniz?",
            QMessageBox.Yes | QMessageBox.No
        )

        if cevap == QMessageBox.Yes:
            with sqlite3.connect(self.sistem.db_name) as conn:
                c = conn.cursor()
                c.execute("DELETE FROM kayitlar")
                c.execute("DELETE FROM kurslar")
                c.execute("DELETE FROM ogrenciler")
                c.execute("DELETE FROM kullanicilar")
                conn.commit()

            QMessageBox.information(self, "Başarılı", "Tüm veriler temizlendi!")
            self.refresh()

    def _test_veri_ekle(self):
        # Test verisi ekleme
        test_kurslar = [
            Kurs(101, "Python Temelleri", Egitmen("Mehmet Demir", "Yazılım"), 25),
            Kurs(102, "Web Geliştirme", Egitmen("Ayşe Yıldız", "Web"), 20),
            Kurs(103, "Veri Tabanı Yönetimi", Egitmen("Ali Kaya", "Veritabanı"), 15)
        ]

        test_ogrenciler = [
            Ogrenci(201, "Ahmet Can", "ahmet@test.com"),
            Ogrenci(202, "Fatma Öz", "fatma@test.com"),
            Ogrenci(203, "Mustafa Şimşek", "mustafa@test.com")
        ]

        for kurs in test_kurslar:
            self.sistem.kurs_ekle(kurs)

        for ogr in test_ogrenciler:
            self.sistem.ogrenci_ekle(ogr)

        QMessageBox.information(self, "Başarılı", "Test verileri eklendi!")
        self.refresh()

    def refresh(self):
        self.info_text.setText(self._get_sistem_bilgileri())

# ══════════════════════════════════════════════════════════
#  ANA PENCERE
# ══════════════════════════════════════════════════════════
class MainWindow(QMainWindow):
    def __init__(self, kullanici: Kullanici):
        super().__init__()
        self.setWindowTitle("E-Akademi Yönetim Sistemi")
        self.setMinimumSize(1100, 700); self.resize(1200, 750)
        self.sistem = AkademiSistemi()
        self.kullanici = kullanici
        
        # Test verisi ekle
        if not self.sistem.get_tum_kurslar():
            self.sistem.kurs_ekle(Kurs(1, "Sıfırdan İleri Seviye Python", Egitmen("Ahmet Yılmaz", "Yazılım"), 30))
            self.sistem.kurs_ekle(Kurs(2, "Veri Bilimi ve Makine Öğrenmesi", Egitmen("Ayşe Kaya", "Veri Bilimi"), 20))
            self.sistem.ogrenci_ekle(Ogrenci(1, "Berfin Karatoprak", "berfin@akademi.com"))

        self._build_ui()

    def _build_ui(self):
        merkez = QWidget(); merkez.setStyleSheet(f"background:{C['bg']};"); self.setCentralWidget(merkez)
        ana = QHBoxLayout(merkez); ana.setContentsMargins(0, 0, 0, 0); ana.setSpacing(0)

        sidebar = QFrame(); sidebar.setFixedWidth(260); sidebar.setStyleSheet(f"background:{C['sidebar']};")
        sb = QVBoxLayout(sidebar); sb.setContentsMargins(0, 30, 0, 20); sb.setSpacing(10)
        
        l_tit = QLabel("E-Akademi"); l_tit.setStyleSheet("color:white;font-size:22px;font-weight:bold;margin-left:20px;")
        l_sub = QLabel("Yönetici Paneli"); l_sub.setStyleSheet("color:#94A3B8;font-size:12px;margin-left:20px;margin-bottom:30px;")
        sb.addWidget(l_tit); sb.addWidget(l_sub)

        self.nav = []
        for metin in ["📊 Dashboard", "📚 Kurslar", "👨‍🎓 Öğrenciler", "📝 Kayıt İşlemleri", "👥 Kullanıcı Yönetimi", "📈 Raporlar", "⚙️ Sistem Ayarları"]:
            btn = SideBtn(metin); btn.clicked.connect(lambda _, m=metin: self._goto(m)); sb.addWidget(btn); self.nav.append(btn)
        sb.addStretch()
        ana.addWidget(sidebar)

        icerik = QWidget(); il = QVBoxLayout(icerik); il.setContentsMargins(0,0,0,0); il.setSpacing(0)
        topbar = QFrame(); topbar.setFixedHeight(60); topbar.setStyleSheet(f"background:{C['card']};border-bottom:1px solid {C['border']};"); shadow(topbar)
        tl = QHBoxLayout(topbar); tl.setContentsMargins(30, 0, 30, 0)
        self.lbl_page = QLabel("Dashboard"); self.lbl_page.setStyleSheet(f"color:{C['accent']};font-size:16px;font-weight:bold;")
        tl.addWidget(self.lbl_page); tl.addStretch()
        
        # Oturum açan kullanıcı bilgisi
        user_label = QLabel(f"👤 {self.kullanici.ad} ({self.kullanici.rol.capitalize()})")
        user_label.setStyleSheet("color:#475569;font-size:13px;font-weight:600;")
        tl.addWidget(user_label)
        il.addWidget(topbar)

        self.stack = QStackedWidget()
        self.p_dash = DashboardPage(self.sistem)
        self.p_kurs = KursPage(self.sistem, self.p_dash)
        self.p_ogr = OgrenciPage(self.sistem)
        self.p_kayit = KayitPage(self.sistem, self.p_dash, self.p_kurs)
        self.p_kullanici = KullaniciYonetimPage(self.sistem)
        self.p_rapor = RaporPage(self.sistem)
        self.p_ayarlar = SistemAyarlariPage(self.sistem)

        self.stack.addWidget(self.p_dash); self.stack.addWidget(self.p_kurs)
        self.stack.addWidget(self.p_ogr); self.stack.addWidget(self.p_kayit)
        self.stack.addWidget(self.p_kullanici); self.stack.addWidget(self.p_rapor)
        self.stack.addWidget(self.p_ayarlar)
        il.addWidget(self.stack); ana.addWidget(icerik)
        self._goto("📊 Dashboard")

    def _goto(self, sayfa):
        idx = {"📊 Dashboard": 0, "📚 Kurslar": 1, "👨‍🎓 Öğrenciler": 2, "📝 Kayıt İşlemleri": 3, "👥 Kullanıcı Yönetimi": 4, "📈 Raporlar": 5, "⚙️ Sistem Ayarları": 6}[sayfa]
        self.stack.setCurrentIndex(idx); self.lbl_page.setText(sayfa[2:])
        for i, b in enumerate(self.nav): b.setChecked(i == idx)
        if idx == 0:
            self.p_dash.refresh()
        elif idx == 1:
            self.p_kurs.refresh()
        elif idx == 2:
            self.p_ogr.refresh()
        elif idx == 3:
            self.p_kayit.refresh()
        elif idx == 4:
            self.p_kullanici.refresh()
        elif idx == 5:
            self.p_rapor.refresh()
        elif idx == 6:
            self.p_ayarlar.refresh()

# ══════════════════════════════════════════════════════════
#  ÖĞRENCİ PENCERESİ
# ══════════════════════════════════════════════════════════
class OgrenciWindow(QMainWindow):
    def __init__(self, sistem: AkademiSistemi, ogrenci: Ogrenci):
        super().__init__()
        self.setWindowTitle("Öğrenci Paneli - E-Akademi")
        self.setMinimumSize(1000, 700); self.resize(1100, 750)
        self.sistem = sistem
        self.ogrenci = ogrenci
        self._build_ui()

    def _build_ui(self):
        merkez = QWidget(); merkez.setStyleSheet(f"background:{C['bg']};"); self.setCentralWidget(merkez)
        ana = QVBoxLayout(merkez); ana.setContentsMargins(0, 0, 0, 0); ana.setSpacing(0)

        # Üst bar
        topbar = QFrame(); topbar.setFixedHeight(70); topbar.setStyleSheet(f"background:{C['card']};border-bottom:1px solid {C['border']};"); shadow(topbar)
        tl = QHBoxLayout(topbar); tl.setContentsMargins(30, 0, 30, 0)
        lbl_title = QLabel("👨‍🎓 Öğrenci Paneli"); lbl_title.setStyleSheet(f"color:{C['accent']};font-size:18px;font-weight:700;font-family:'Segoe UI Semibold';")
        tl.addWidget(lbl_title); tl.addStretch()

        # Öğrenci bilgisi
        ogr_label = QLabel(f"👤 {self.ogrenci.ad} ({self.ogrenci.email})")
        ogr_label.setStyleSheet("color:#475569;font-size:13px;font-weight:600;")
        tl.addWidget(ogr_label)

        # Çıkış butonu
        btn_cikis = QPushButton("🚪 Çıkış"); btn_cikis.setStyleSheet(btn_danger_ss())
        btn_cikis.clicked.connect(self.close)
        tl.addWidget(btn_cikis)
        ana.addWidget(topbar)

        # Ana içerik
        icerik = QWidget(); il = QHBoxLayout(icerik); il.setContentsMargins(20, 20, 20, 20); il.setSpacing(20)
        ana.addWidget(icerik)

        # Sol panel - Öğrenci bilgileri
        sol_panel = QFrame(); sol_panel.setFixedWidth(300); sol_panel.setStyleSheet(card_ss()); shadow(sol_panel)
        sol_lay = QVBoxLayout(sol_panel); sol_lay.setContentsMargins(20, 20, 20, 20); sol_lay.setSpacing(15)

        lbl_bilgi = QLabel("📋 Öğrenci Bilgileri"); lbl_bilgi.setStyleSheet(f"color:{C['text']};font-size:16px;font-weight:700;")
        sol_lay.addWidget(lbl_bilgi)

        info_frame = QFrame(); info_frame.setStyleSheet(f"background:{C['row_alt']};border-radius:8px;padding:10px;")
        info_lay = QVBoxLayout(info_frame); info_lay.setSpacing(8)

        info_lay.addWidget(QLabel(f"👤 Ad Soyad: {self.ogrenci.ad}"))
        info_lay.addWidget(QLabel(f"📧 Email: {self.ogrenci.email}"))
        info_lay.addWidget(QLabel(f"🆔 Öğrenci ID: {self.ogrenci.ogrenci_id}"))

        sol_lay.addWidget(info_frame)
        sol_lay.addStretch()

        # Kurs kayıt butonu
        btn_kayit = QPushButton("📝 Kurs Kaydı"); btn_kayit.setStyleSheet(btn_primary_ss())
        btn_kayit.clicked.connect(self._kurs_kayit_dialog)
        sol_lay.addWidget(btn_kayit)

        il.addWidget(sol_panel)

        # Sağ panel - Kurslarım
        sag_panel = QFrame(); sag_panel.setStyleSheet(card_ss()); shadow(sag_panel)
        sag_lay = QVBoxLayout(sag_panel); sag_lay.setContentsMargins(20, 20, 20, 20); sag_lay.setSpacing(15)

        lbl_kurslar = QLabel("📚 Kayıtlı Olduğum Kurslar"); lbl_kurslar.setStyleSheet(f"color:{C['text']};font-size:16px;font-weight:700;")
        sag_lay.addWidget(lbl_kurslar)

        self.kurs_tablosu = QTableWidget(); self.kurs_tablosu.setColumnCount(4)
        self.kurs_tablosu.setHorizontalHeaderLabels(["Kurs Adı", "Eğitmen", "Uzmanlık", "Durum"])
        self.kurs_tablosu.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.kurs_tablosu.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.kurs_tablosu.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.kurs_tablosu.verticalHeader().setVisible(False)
        self.kurs_tablosu.setStyleSheet(TABLE_SS)
        sag_lay.addWidget(self.kurs_tablosu)

        il.addWidget(sag_panel)
        self.refresh()

    def refresh(self):
        # Öğrencinin kayıtlı olduğu kursları göster
        self.kurs_tablosu.setRowCount(0)
        with sqlite3.connect(self.sistem.db_name) as conn:
            c = conn.cursor()
            c.execute("""
                SELECT k.ad, k.egitmen, k.uzmanlik, k.kontenjan
                FROM kayitlar kay
                JOIN kurslar k ON kay.kurs_id = k.id
                WHERE kay.ogrenci_id = ?
            """, (self.ogrenci.ogrenci_id,))

            for row in c.fetchall():
                r = self.kurs_tablosu.rowCount(); self.kurs_tablosu.insertRow(r)
                self.kurs_tablosu.setItem(r, 0, QTableWidgetItem(row[0]))  # Kurs adı
                self.kurs_tablosu.setItem(r, 1, QTableWidgetItem(row[1]))  # Eğitmen
                self.kurs_tablosu.setItem(r, 2, QTableWidgetItem(row[2]))  # Uzmanlık
                durum = "Aktif" if row[3] > 0 else "Tamamlandı"
                durum_item = QTableWidgetItem(durum)
                if durum == "Aktif":
                    durum_item.setForeground(QColor(C['success']))
                self.kurs_tablosu.setItem(r, 3, durum_item)

    def _kurs_kayit_dialog(self):
        dialog = QDialog(self)
        dialog.setWindowTitle("Kurs Kaydı")
        dialog.setFixedSize(400, 300)
        dialog.setStyleSheet(f"QDialog{{background:{C['bg']};}}")

        lay = QVBoxLayout(dialog); lay.setContentsMargins(20, 20, 20, 20); lay.setSpacing(15)

        lbl = QLabel("📝 Kurs Kaydı Yap"); lbl.setStyleSheet(f"color:{C['text']};font-size:16px;font-weight:700;")
        lay.addWidget(lbl)

        # Kurs seçimi
        lbl_kurs = QLabel("Kurs Seçin:"); lbl_kurs.setStyleSheet(f"color:{C['text']};font-size:12px;font-weight:600;")
        lay.addWidget(lbl_kurs)

        self.kurs_combo = QComboBox(); self.kurs_combo.setStyleSheet(input_ss())
        lay.addWidget(self.kurs_combo)

        # Mevcut kursları doldur
        for kurs in self.sistem.get_tum_kurslar():
            if kurs.kontenjan > 0:
                self.kurs_combo.addItem(f"{kurs.kurs_id} - {kurs.kurs_adi} ({kurs.kontenjan} yer)", kurs.kurs_id)

        btn_kaydet = QPushButton("✅ Kaydı Tamamla"); btn_kaydet.setStyleSheet(btn_success_ss())
        btn_kaydet.clicked.connect(lambda: self._kayit_yap(dialog))
        lay.addWidget(btn_kaydet)

        dialog.exec_()

    def _kayit_yap(self, dialog):
        kurs_id = self.kurs_combo.currentData()
        if not kurs_id:
            QMessageBox.warning(self, "Hata", "Lütfen bir kurs seçin.")
            return

        ok, msg = self.sistem.kursa_kayit_yap(kurs_id, self.ogrenci.ogrenci_id)
        QMessageBox.information(self, "Sonuç", msg)
        if ok:
            self.refresh()
            dialog.accept()

# ══════════════════════════════════════════════════════════
#  EĞİTMEN PENCERESİ
# ══════════════════════════════════════════════════════════
class EgitmenWindow(QMainWindow):
    def __init__(self, sistem: AkademiSistemi, egitmen: Egitmen):
        super().__init__()
        self.setWindowTitle("Eğitmen Paneli - E-Akademi")
        self.setMinimumSize(1000, 700); self.resize(1100, 750)
        self.sistem = sistem
        self.egitmen = egitmen
        self._build_ui()

    def _build_ui(self):
        merkez = QWidget(); merkez.setStyleSheet(f"background:{C['bg']};"); self.setCentralWidget(merkez)
        ana = QVBoxLayout(merkez); ana.setContentsMargins(0, 0, 0, 0); ana.setSpacing(0)

        # Üst bar
        topbar = QFrame(); topbar.setFixedHeight(70); topbar.setStyleSheet(f"background:{C['card']};border-bottom:1px solid {C['border']};"); shadow(topbar)
        tl = QHBoxLayout(topbar); tl.setContentsMargins(30, 0, 30, 0)
        lbl_title = QLabel("👨‍🏫 Eğitmen Paneli"); lbl_title.setStyleSheet(f"color:{C['accent']};font-size:18px;font-weight:700;font-family:'Segoe UI Semibold';")
        tl.addWidget(lbl_title); tl.addStretch()

        # Eğitmen bilgisi
        egit_label = QLabel(f"👨‍🏫 {self.egitmen.ad} ({self.egitmen.uzmanlik})")
        egit_label.setStyleSheet("color:#475569;font-size:13px;font-weight:600;")
        tl.addWidget(egit_label)

        # Çıkış butonu
        btn_cikis = QPushButton("🚪 Çıkış"); btn_cikis.setStyleSheet(btn_danger_ss())
        btn_cikis.clicked.connect(self.close)
        tl.addWidget(btn_cikis)
        ana.addWidget(topbar)

        # Ana içerik
        icerik = QWidget(); il = QHBoxLayout(icerik); il.setContentsMargins(20, 20, 20, 20); il.setSpacing(20)
        ana.addWidget(icerik)

        # Sol panel - Eğitmen bilgileri
        sol_panel = QFrame(); sol_panel.setFixedWidth(300); sol_panel.setStyleSheet(card_ss()); shadow(sol_panel)
        sol_lay = QVBoxLayout(sol_panel); sol_lay.setContentsMargins(20, 20, 20, 20); sol_lay.setSpacing(15)

        lbl_bilgi = QLabel("📋 Eğitmen Bilgileri"); lbl_bilgi.setStyleSheet(f"color:{C['text']};font-size:16px;font-weight:700;")
        sol_lay.addWidget(lbl_bilgi)

        info_frame = QFrame(); info_frame.setStyleSheet(f"background:{C['row_alt']};border-radius:8px;padding:10px;")
        info_lay = QVBoxLayout(info_frame); info_lay.setSpacing(8)

        info_lay.addWidget(QLabel(f"👨‍🏫 Ad: {self.egitmen.ad}"))
        info_lay.addWidget(QLabel(f"🎯 Uzmanlık: {self.egitmen.uzmanlik}"))

        sol_lay.addWidget(info_frame)
        sol_lay.addStretch()
        il.addWidget(sol_panel)

        # Sağ panel - Verdiğim kurslar
        sag_panel = QFrame(); sag_panel.setStyleSheet(card_ss()); shadow(sag_panel)
        sag_lay = QVBoxLayout(sag_panel); sag_lay.setContentsMargins(20, 20, 20, 20); sag_lay.setSpacing(15)

        lbl_kurslar = QLabel("📚 Verdiğim Kurslar"); lbl_kurslar.setStyleSheet(f"color:{C['text']};font-size:16px;font-weight:700;")
        sag_lay.addWidget(lbl_kurslar)

        self.kurs_tablosu = QTableWidget(); self.kurs_tablosu.setColumnCount(3)
        self.kurs_tablosu.setHorizontalHeaderLabels(["Kurs Adı", "Kalan Kontenjan", "Kayıtlı Öğrenci"])
        self.kurs_tablosu.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.kurs_tablosu.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.kurs_tablosu.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.kurs_tablosu.verticalHeader().setVisible(False)
        self.kurs_tablosu.setStyleSheet(TABLE_SS)
        sag_lay.addWidget(self.kurs_tablosu)

        il.addWidget(sag_panel)
        self.refresh()

    def refresh(self):
        # Eğitmenin verdiği kursları göster
        self.kurs_tablosu.setRowCount(0)
        for kurs in self.sistem.get_tum_kurslar():
            if kurs.egitmen.ad.lower() == self.egitmen.ad.lower():
                r = self.kurs_tablosu.rowCount(); self.kurs_tablosu.insertRow(r)
                self.kurs_tablosu.setItem(r, 0, QTableWidgetItem(kurs.kurs_adi))

                kont_item = QTableWidgetItem(str(kurs.kontenjan))
                if kurs.kontenjan == 0:
                    kont_item.setForeground(QColor(C['danger']))
                self.kurs_tablosu.setItem(r, 1, kont_item)

                # Bu kursa kayıtlı öğrenci sayısı
                with sqlite3.connect(self.sistem.db_name) as conn:
                    c = conn.cursor()
                    c.execute("SELECT COUNT(*) FROM kayitlar WHERE kurs_id = ?", (kurs.kurs_id,))
                    ogr_sayi = c.fetchone()[0]
                self.kurs_tablosu.setItem(r, 2, QTableWidgetItem(str(ogr_sayi)))

# ══════════════════════════════════════════════════════════
#  ANA PROGRAM
# ══════════════════════════════════════════════════════════
def main():
    app = QApplication(sys.argv); app.setStyle("Fusion"); QApplication.setFont(QFont("Segoe UI", 10))
    p = QPalette(); p.setColor(QPalette.Window, QColor(C['bg'])); p.setColor(QPalette.WindowText, QColor(C['text'])); p.setColor(QPalette.Base, QColor(C['card'])); p.setColor(QPalette.AlternateBase, QColor(C['row_alt'])); p.setColor(QPalette.Text, QColor(C['text'])); p.setColor(QPalette.Button, QColor(C['card'])); p.setColor(QPalette.ButtonText, QColor(C['text'])); p.setColor(QPalette.Highlight, QColor(C['accent']))
    app.setPalette(p)

    sistem = AkademiSistemi()
    # Varsayılan kullanıcılar
    if not sistem.get_tum_kullanicilar():
        sistem.kullanici_ekle(Kullanici(1, "Admin User", "admin@akademi.com", "12345", "admin"))
        sistem.kullanici_ekle(Kullanici(2, "Normal Kullanıcı", "ogrenci@akademi.com", "12345", "user"))

    login = LoginWindow(sistem)
    if login.exec_() == QDialog.Accepted:
        win = MainWindow(login.kullanici); win.show(); sys.exit(app.exec_())

if __name__ == "__main__":
    main()