import json
import random
import tkinter as tk
from pathlib import Path
from tempfile import NamedTemporaryFile
from tkinter import messagebox, ttk

DOSYA = Path(__file__).with_name("kelimeler.json")


def temizle(metin):
    return " ".join(metin.split())


def kucult(metin, dil):
    if dil == "turkce":
        metin = metin.replace("I", "ı").replace("İ", "i")
    return temizle(metin).lower()


def kelime_ekle(kelimeler, ingilizce, turkce):
    if not isinstance(ingilizce, str) or not isinstance(turkce, str):
        raise ValueError("Kelime ve anlamı metin olmalı.")
    if not temizle(ingilizce) or not temizle(turkce):
        raise ValueError("Her iki alanı da doldurun.")
    for kayit in kelimeler:
        if kucult(kayit["ingilizce"], "ingilizce") == kucult(ingilizce, "ingilizce"):
            raise ValueError("Bu İngilizce kelime zaten kayıtlı.")
    kelimeler.append({"ingilizce": temizle(ingilizce), "turkce": temizle(turkce)})


def yukle(dosya):
    if not dosya.exists():
        return []
    veriler = json.loads(dosya.read_text(encoding="utf-8"))
    if not isinstance(veriler, list):
        raise ValueError("JSON dosyasında bir liste olmalı.")
    kelimeler = []
    for veri in veriler:
        if not isinstance(veri, dict) or set(veri) != {"ingilizce", "turkce"}:
            raise ValueError("Kelime kaydının biçimi hatalı.")
        kelime_ekle(kelimeler, veri["ingilizce"], veri["turkce"])
    return kelimeler


def kaydet(kelimeler, dosya):
    # Yazma tamamlanana kadar eski dosyayı koru.
    belge = NamedTemporaryFile("w", dir=dosya.parent, encoding="utf-8", delete=False)
    gecici = Path(belge.name)
    try:
        with belge:
            json.dump(kelimeler, belge, ensure_ascii=False, indent=2)
            belge.write("\n")
        gecici.replace(dosya)
    finally:
        gecici.unlink(missing_ok=True)


def ara(kelimeler, metin):
    bulunanlar = []
    for kayit in kelimeler:
        for dil in ("ingilizce", "turkce"):
            if kucult(metin, dil) in kucult(kayit[dil], dil):
                bulunanlar.append(kayit)
                break
    return bulunanlar


def puan_hesapla(dogru, toplam):
    return round(100 * dogru / toplam) if toplam else 0


class TestTuru:
    def __init__(self, kelimeler, ters=False):
        # Kopyayı karıştırarak ana listenin sırasını koru.
        self.sorular = kelimeler.copy()
        random.shuffle(self.sorular)
        self.soru_dili = "turkce" if ters else "ingilizce"
        self.cevap_dili = "ingilizce" if ters else "turkce"
        self.sira = 0
        self.dogru = 0
        self.yanlislar = []

    def cevapla(self, cevap):
        if not temizle(cevap):
            raise ValueError("Bir cevap yazın.")
        kayit = self.sorular[self.sira]
        beklenen = kayit[self.cevap_dili]
        self.sira += 1
        if kucult(cevap, self.cevap_dili) == kucult(beklenen, self.cevap_dili):
            self.dogru += 1
            return True
        self.yanlislar.append(kayit)
        return False


class Uygulama:
    def __init__(self, pencere, kelimeler):
        self.kelimeler = kelimeler
        pencere.title("Kelime Defterim")
        pencere.geometry("780x620")
        pencere.minsize(680, 520)
        stil = ttk.Style()
        stil.theme_use("clam")
        stil.configure(".", font=("Arial", 11), background="#f3f6fc", foreground="#182947")
        stil.configure("Baslik.TLabel", font=("Arial", 23, "bold"))
        stil.configure("TButton", padding=9, borderwidth=0, background="#dfe7f7")
        stil.configure("Vurgu.TButton", background="#3154bd", foreground="white")
        stil.map("Vurgu.TButton", background=[("active", "#243f94")])
        stil.configure("Treeview", rowheight=31, background="white")
        stil.configure("Treeview.Heading", padding=7, font=("Arial", 11, "bold"))
        self.alan = ttk.Frame(pencere, padding=24)
        self.alan.pack(fill="both", expand=True)
        self.defter()

    def ekran_temizle(self):
        for arac in self.alan.winfo_children():
            arac.destroy()

    def defter(self):
        self.ekran_temizle()
        ttk.Label(self.alan, text="Kelime defterim", style="Baslik.TLabel").pack(anchor="w")
        form = ttk.Frame(self.alan)
        form.pack(fill="x", pady=16)
        self.ingilizce = ttk.Entry(form)
        self.turkce = ttk.Entry(form)
        for sutun, (baslik, kutu) in enumerate([("İngilizce", self.ingilizce),
                                               ("Türkçe anlamı", self.turkce)]):
            form.columnconfigure(sutun, weight=1)
            ttk.Label(form, text=baslik).grid(row=0, column=sutun, sticky="w")
            kutu.grid(row=1, column=sutun, sticky="ew", padx=(0, 10), ipady=5)
        ttk.Button(form, text="+ Kelime ekle", command=self.ekle,
                   style="Vurgu.TButton").grid(row=1, column=2)
        self.turkce.bind("<Return>", lambda olay: self.ekle())

        satir = ttk.Frame(self.alan)
        satir.pack(fill="x")
        ttk.Label(satir, text="Ara").pack(side="left")
        self.arama = tk.StringVar()
        ttk.Entry(satir, textvariable=self.arama).pack(side="left", padx=10, ipady=4)
        self.sayac = ttk.Label(satir)
        self.sayac.pack(side="left")
        ttk.Button(satir, text="Seçileni sil", command=self.sil).pack(side="right")

        alt = ttk.Frame(self.alan)
        alt.pack(side="bottom", fill="x")
        ttk.Label(alt, text="Test başlat").pack(side="left")
        ttk.Button(alt, text="Türkçe → İngilizce", command=lambda: self.baslat(True),
                   style="Vurgu.TButton").pack(side="right")
        ttk.Button(alt, text="İngilizce → Türkçe", command=lambda: self.baslat(False),
                   style="Vurgu.TButton").pack(side="right", padx=10)

        tablo = ttk.Frame(self.alan)
        tablo.pack(fill="both", expand=True, pady=16)
        self.liste = ttk.Treeview(tablo, columns=("en", "tr"), show="headings",
                                  selectmode="browse")
        self.liste.heading("en", text="İngilizce", anchor="w")
        self.liste.heading("tr", text="Türkçe", anchor="w")
        kaydir = ttk.Scrollbar(tablo, command=self.liste.yview)
        kaydir.pack(side="right", fill="y")
        self.liste.configure(yscrollcommand=kaydir.set)
        self.liste.tag_configure("acik", background="#edf3ff")
        self.liste.pack(fill="both", expand=True)
        self.arama.trace_add("write", lambda *args: self.listele())
        self.listele()
        self.ingilizce.focus_set()

    def listele(self):
        self.liste.delete(*self.liste.get_children())
        self.gorunen = ara(self.kelimeler, self.arama.get())
        for sira, kayit in enumerate(self.gorunen):
            self.liste.insert("", "end", iid=str(sira), tags=("acik" if sira % 2 else "beyaz",),
                              values=(kayit["ingilizce"], kayit["turkce"]))
        self.sayac.config(text=f"{len(self.gorunen)} / {len(self.kelimeler)} kelime")

    def guncelle(self, yeni):
        # Kayıt başarısız olursa ekrandaki liste de değişmesin.
        try:
            kaydet(yeni, DOSYA)
        except OSError as hata:
            messagebox.showerror("Kaydedilemedi", str(hata))
            return False
        self.kelimeler = yeni
        self.arama.set("")
        return True

    def ekle(self):
        yeni = self.kelimeler.copy()
        try:
            kelime_ekle(yeni, self.ingilizce.get(), self.turkce.get())
        except ValueError as hata:
            messagebox.showwarning("Kelime eklenemedi", str(hata))
            return
        if self.guncelle(yeni):
            self.ingilizce.delete(0, "end")
            self.turkce.delete(0, "end")
            self.ingilizce.focus_set()
            self.liste.yview_moveto(1)

    def sil(self):
        secim = self.liste.selection()
        if not secim:
            messagebox.showinfo("Silme", "Listeden bir kelime seçin.")
            return
        kayit = self.gorunen[int(secim[0])]
        if messagebox.askyesno("Silme", f"‘{kayit['ingilizce']}’ silinsin mi?"):
            yeni = self.kelimeler.copy()
            yeni.remove(kayit)
            self.guncelle(yeni)

    def baslat(self, ters, tekrar=False):
        kaynak = self.tur.yanlislar if tekrar else self.kelimeler
        if not kaynak:
            messagebox.showinfo("Test", "Önce bir kelime ekleyin.")
            return
        self.ters = ters
        self.tur = TestTuru(kaynak, ters)
        self.ekran_temizle()
        ttk.Button(self.alan, text="← Deftere dön", command=self.defter).pack(anchor="w")
        yon = "Türkçe → İngilizce" if ters else "İngilizce → Türkçe"
        ttk.Label(self.alan, text=yon).pack(pady=15)
        self.durum = ttk.Label(self.alan)
        self.durum.pack()
        self.ilerleme = ttk.Progressbar(self.alan, maximum=len(kaynak), length=360)
        self.ilerleme.pack(pady=12)
        self.soru = ttk.Label(self.alan, style="Baslik.TLabel", wraplength=580)
        self.soru.pack(pady=16)
        self.cevap = ttk.Entry(self.alan, width=32, justify="center")
        self.cevap.pack(ipady=7)
        self.cevap.bind("<Return>", lambda olay: self.kontrol())
        self.bilgi = ttk.Label(self.alan, wraplength=570)
        self.bilgi.pack(pady=14)
        self.dugme = ttk.Button(self.alan, style="Vurgu.TButton")
        self.dugme.pack()
        self.sor()

    def sayilari_goster(self):
        tur = self.tur
        self.ilerleme.config(value=tur.sira)
        self.durum.config(text=f"{tur.sira} / {len(tur.sorular)} tamamlandı     "
                               f"Doğru {tur.dogru}     Yanlış {len(tur.yanlislar)}")

    def sor(self):
        self.sayilari_goster()
        tur = self.tur
        if tur.sira == len(tur.sorular):
            puan = puan_hesapla(tur.dogru, tur.sira)
            self.soru.config(text=f"Tur puanı   {puan} / 100")
            self.cevap.destroy()
            self.bilgi.config(text="Test tamamlandı.")
            if tur.yanlislar:
                self.dugme.config(text="Yanlışları tekrar çöz",
                                  command=lambda: self.baslat(self.ters, True))
            else:
                self.dugme.config(text="Tebrikler! Deftere dön", command=self.defter)
            return
        self.soru.config(text=tur.sorular[tur.sira][tur.soru_dili])
        self.bilgi.config(text="")
        self.cevap.config(state="normal")
        self.cevap.delete(0, "end")
        self.cevap.focus_set()
        self.dugme.config(text="Kontrol et", command=self.kontrol)

    def kontrol(self):
        tur = self.tur
        beklenen = tur.sorular[tur.sira][tur.cevap_dili]
        try:
            dogru = tur.cevapla(self.cevap.get())
        except ValueError as hata:
            self.bilgi.config(text=str(hata), foreground="#a23030")
            return
        self.cevap.config(state="disabled")
        self.sayilari_goster()
        if dogru:
            self.bilgi.config(text="Doğru!", foreground="#087456")
        else:
            self.bilgi.config(text=f"Yanlış. Doğru cevap: {beklenen}", foreground="#a23030")
        metin = "Sonucu gör" if tur.sira == len(tur.sorular) else "Sonraki soru"
        self.dugme.config(text=metin, command=self.sor)
        self.dugme.focus_set()


if __name__ == "__main__":
    pencere = tk.Tk()
    try:
        kelimeler = yukle(DOSYA)
    except (OSError, ValueError) as hata:
        messagebox.showerror("Dosya okunamadı", f"kelimeler.json dosyasını kontrol edin.\n{hata}")
        pencere.destroy()
    else:
        Uygulama(pencere, kelimeler)
        pencere.mainloop()
