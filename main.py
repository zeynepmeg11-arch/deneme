
import sqlite3, random
from PyQt6.QtWidgets import *
from uygulama import Ui_MainWindow
from PyQt6.QtGui import QPixmap  # Fotoğraf işlemleri için kullanıyoruz
from PyQt6.QtPrintSupport import QPrintPreviewDialog, QPrinter  # Yazdırma İşlemi
from PyQt6.QtCore import Qt  # Herhangi bir tuşa basılma olayının kontrolü


class Form(QMainWindow):
    def __init__(self):
        super().__init__()
        self.form = Ui_MainWindow()
        self.form.setupUi(self)
        
        # buton tıklama olayları
        self.form.btn_bolumEkle.clicked.connect(self.bolum)
        self.form.btn_dersEkle.clicked.connect(self.ders)
        self.form.btn_bolumDersEkle.clicked.connect(self.bolumdersekle)
        self.form.btn_kaydet.clicked.connect(self.fotogetir)  # fotoğraf eklemek için kullandık
        self.form.btn_listele.clicked.connect(self.kriter)
        self.form.btn_yenile.clicked.connect(self.listele)
        self.form.btn_listeyiyenile.clicked.connect(self.listeyiyenile)
        
        
        ## Yukarıdan açılan menünün özelliği triggered olarak kullanılır
        self.form.actionYazd_r.triggered.connect(self.yazdir)
        self.form.actionKaydet_2.triggered.connect(self.kaydet)
        self.form.actionListele_2.triggered.connect(self.listele)
        
        # Genel Tanımlamalar
        self.form.groupBox.setVisible(False)
        self.bilgigetir() # başlangıçta açılan kutu içi dolsun
        # Textbox bilgilerinin genel tanımlanmasını yaptım
        self.adi = self.form.txt_adi
        self.soyadi = self.form.txt_soyadi
        self.sinifi = self.form.txt_sinifi
        self.bolumu = self.form.txt_bolumu
        self.dersadi = self.form.txt_dersadi
        self.dersnotu = self.form.txt_dersnotu
        self.konusu = self.form.txt_derskonusu        
        self.form.comboBox_listele.setToolTip("Dosya Menüsünden > Listele Tıklayınız.")
        self.tumunu_listele() # program açıldığında liste dolu gelsin
        
        
    # Herhangi bir tuşa basılma olayları
    def keyPressEvent(self, olay):
        if olay.key() == Qt.Key.Key_Q : quit()
        elif olay.key() == Qt.Key.Key_F2 :  
            ## kullanıcı facebook açsın 
            from webbrowser import open
            open("https://www.facebook.com")
        elif olay.key() == Qt.Key.Key_F11 :
            from os import system  # sistem dosyalarına eriş / cmd konsolunu aç
            system("mspaint")  # F12 basıldığında paint aç
        elif olay.key() == Qt.Key.Key_F5 : self.listele() # her zaman listele sekmesini açar
        

    def veritabani(self):
        with sqlite3.connect("./veritabani.db") as baglanti:
            sorgu = baglanti.cursor()
            sorgu.execute(""" create table if not exists tbl_dersler
            (ders_id INT, ders_adi TEXT)   """)
            
            sorgu.execute(""" create table if not exists tbl_bolumler
            (bolum_id INT, bolum_adi TEXT)   """)
            
            sorgu.execute(""" create table if not exists tbl_ogrenciler
            ( ogr_no INT, adi TEXT, soyadi TEXT, sinifi TEXT, bolum TEXT,
              ders TEXT, konu TEXT, dersnotu INT, foto TEXT )   """)
            return baglanti
    
    def listeyiyenile(self):
        liste = self.form.listWidget
        liste.clear()  # listeyi temizle
        
        baglan = self.veritabani()
        sorgu = baglan.cursor()
        sorgu.execute(" select ogr_no,adi,soyadi from tbl_ogrenciler ")
        
        for kayit in sorgu.fetchall() : liste.addItem(f"{kayit[0]}-{kayit[1]} {kayit[2]}")
        
        
    
    
    def kaydet(self):
        try:
            if self.dosyayol[0] == "" : QMessageBox.warning(self, "Uyarı", "Bir Görsel Seçin")
            else :
                if (len(self.adi.text()) < 3) or (len(self.soyadi.text()) < 4) :
                    QMessageBox.warning(self, "Uyarı", "Ad Soyad ifadeleri geçersiz")
                else: 
                    ogr_no = random.randint(100,999)
                    baglan = self.veritabani()
                    komut = baglan.cursor()
                    komut.execute(f""" insert into tbl_ogrenciler values
                    ( {ogr_no}, "{self.adi.text()}", "{self.soyadi.text()}",
                    "{self.sinifi.text()}", "{self.bolumu.currentText()}",
                    "{self.dersadi.currentText()}", 
                    "{self.konusu.toPlainText()}", {self.dersnotu.value()},
                    "{self.dosyayol[0]}")  """)
                    baglan.commit()
                    QMessageBox.information(self, "Bilgi", "Öğrenciler Kaydedildi")
        except  :   QMessageBox.warning(self, "Uyarı", "Bir Görsel Seçin")
                
                
    def listele(self):
        ara = self.form.comboBox_listele
        tablo = self.form.tableWidget
        ara.clear()  # Önceki verileri temizledik
        tablo.clear()
        
        self.form.tabWidget.setCurrentIndex(1) # listele sekmesini aç
        ## combobox içini veritabanından gelen ID ve adsoyad değerleriyle doldur
        baglan = self.veritabani()
        sorgu = baglan.cursor() # sadece üç veri çektik
        sorgu.execute(""" select ogr_no, adi, soyadi from tbl_ogrenciler """)
        for kayit in sorgu.fetchall() : ara.addItem(f"{kayit[0]}-{kayit[1]} {kayit[2]}")
        self.tumunu_listele()
                
    
    def tumunu_listele(self):
        tablo = self.form.tableWidget
        tablo.clear()
        # Sütun başlık etiketlerini liste içinde yazdık
        SUTUNLAR = ["IDNO","ADI","SOYADI","SINIFI","BÖLÜMÜ","DERSİ","KONUSU","NOT","FOTO"]
        tablo.setHorizontalHeaderLabels(SUTUNLAR) # başlıkları doldur
        
        # veritabanında öğrenci tablosunu listele
        baglan = self.veritabani()
        sorgu = baglan.cursor()
        sorgu.execute(" select * from tbl_ogrenciler ")
        
        OGRENCILER = sorgu.fetchall()
        ## OGRENCILER listesi doluysa göster / True-False üretir
        if OGRENCILER:
            tablo.setRowCount(len(OGRENCILER))  # satırno (rowid) tanımladık
            satirno = 0
            for OGRENCI in OGRENCILER:
                for sutunno in range(len(SUTUNLAR)):
                    tablo.setItem(satirno, sutunno, QTableWidgetItem(str(OGRENCI[sutunno])))
                satirno += 1
        else: QMessageBox.warning(self,"Boş Liste","Öğrenciler Listesi Boştur.")
        
        
    def kriter(self):
        ara = self.form.comboBox_listele
        tablo = self.form.tableWidget
        tablo.clear()
        # Sütun başlık etiketlerini liste içinde yazdık
        SUTUNLAR = ["IDNO","ADI","SOYADI","SINIFI","BÖLÜMÜ","DERSİ","KONUSU","NOT","FOTO"]
        tablo.setHorizontalHeaderLabels(SUTUNLAR) # başlıkları doldur
        
        # veritabanında öğrenci tablosunu listele
        idno = int(ara.currentText().split("-")[0])
        
        baglan = self.veritabani()
        sorgu = baglan.cursor()
        sorgu.execute(f" select * from tbl_ogrenciler where ogr_no={idno} ")
        # print(sorgu.fetchall())
        
        OGRENCILER = sorgu.fetchall()
        ## OGRENCILER listesi doluysa göster / True-False üretir
        if OGRENCILER:
            tablo.setRowCount(len(OGRENCILER))  # satırno (rowid) tanımladık
            satirno = 0
            for OGRENCI in OGRENCILER:
                for sutunno in range(len(SUTUNLAR)):
                    tablo.setItem(satirno, sutunno, QTableWidgetItem(str(OGRENCI[sutunno])))
                satirno += 1
        else: QMessageBox.warning(self,"Boş Liste","Öğrenci Bulunamadı")
        
            
    
    def ders(self):
        self.form.groupBox.setVisible(True)
        self.form.groupBox.setTitle("ders")

    def bolum(self):
        self.form.groupBox.setVisible(True)
        self.form.groupBox.setTitle("bölüm")
            
    def bolumdersekle(self):
        ## kontrol değişkeni sadece bu metot içinde tanımlı oldu için self kullanmadım
        kontrol = self.form.groupBox.title()
        if kontrol == "bölüm" : self.bolumkaydet("tbl_bolumler")
        else : self.bolumkaydet("tbl_dersler") 
    
    def bolumkaydet(self, tablo_adi):
        bolum_id = random.randint(100,999)
        con = self.veritabani()
        sorgu = con.cursor()
        sorgu.execute(f""" insert into {tablo_adi} values 
        ( {bolum_id}, "{self.form.txt_bolumDersEkle.text()}" )""")
        QMessageBox.information(self, "Bölüm Ekle","İlgili Bölüm Eklendi")
        con.commit()  # Veritabanı güncelle
        self.form.txt_bolumDersEkle.clear() # içeriği temizle
        self.form.groupBox.setVisible(False)
        self.bilgigetir()  # combobox içindeki değerleri güncelle
    
    def bilgigetir(self):
        # combobox içine veritabanı bilgilerini getir
        bolum = self.form.txt_bolumu
        ders = self.form.txt_dersadi
        
        # combobox önceki verilerini temizle
        bolum.clear()
        ders.clear()
        
        baglan = self.veritabani()
        sorgu = baglan.cursor()
        sorgu.execute(" select * from tbl_bolumler order by bolum_adi ASC ")
        # veriler otomatik gelmesi için init içinde çağrılır.
        for kayit in sorgu.fetchall() : bolum.addItem(f"{kayit[1]}")
        
        sorgu.execute(" select * from tbl_dersler order by ders_adi ASC ")
        # veriler otomatik gelmesi için init içinde çağrılır.
        for kayit in sorgu.fetchall() : ders.addItem(f"{kayit[1]}")
    
    def fotogetir(self):
        self.dosyayol = QFileDialog.getOpenFileName(self, "Fotoğraf Seçin","",
                        " png (*.png) ;; jpg (*.jpg) ;; xlsx (*.xlsx) ")
        print(self.dosyayol) # içindeki veriyi görmek için yazdık
        ## foto seçimini zorunlu tut 
        if self.dosyayol[0] == "" : QMessageBox.warning(self, "Uyarı", "Bir Görsel Seçin")
        else : self.form.foto.setPixmap(QPixmap(self.dosyayol[0]))
    
    
    def yazdir(self):
        konu = self.form.txt_derskonusu
        
        if konu.toPlainText() != "" :
            onizleme = QPrinter()
            yazdirma = QPrintPreviewDialog(onizleme) # Önizleme Sayfası Yapıyoruz
            yazdirma.paintRequested.connect(konu.print)
            yazdirma.exec()
        else : QMessageBox.warning(self, "Uyarı", "Boş Sayfa Yazdırılamaz")
    
        

if __name__ == "__main__":
    apk = QApplication([])
    form = Form()
    form.show()
    apk.exec()