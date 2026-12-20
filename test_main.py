import tempfile
import tkinter as tk
import unittest
from pathlib import Path
from unittest.mock import patch

import main


class KelimeTestleri(unittest.TestCase):
    def setUp(self):
        klasor = tempfile.TemporaryDirectory()
        self.addCleanup(klasor.cleanup)
        self.dosya = Path(klasor.name) / "deneme.json"
        self.liste = []
        main.kelime_ekle(self.liste, "  airport ", "havaalanı")
        main.kelime_ekle(self.liste, "bridge", "köprü")

    def test_bos_ve_tekrar(self):
        for kelime, anlam in [(" ", "ev"), ("house", ""), ("AIRPORT", "alan")]:
            with self.assertRaises(ValueError):
                main.kelime_ekle(self.liste, kelime, anlam)
        self.assertEqual(len(self.liste), 2)

    def test_arama(self):
        self.assertEqual(main.ara(self.liste, "KÖP"), self.liste[1:])
        self.assertEqual(main.ara(self.liste, "AIR"), self.liste[:1])
        self.assertEqual(main.ara(self.liste, "HAVAALANI"), self.liste[:1])
        self.assertEqual(main.ara(self.liste, "yok"), [])

    def test_kalici_kayit(self):
        self.assertEqual(main.yukle(self.dosya), [])
        main.kaydet(self.liste, self.dosya)
        self.assertEqual(main.yukle(self.dosya), self.liste)
        main.kaydet([], self.dosya)
        self.assertEqual(main.yukle(self.dosya), [])

    def test_bozuk_dosya(self):
        for veri in ["{", "{}", "[42]", '[{"ingilizce": 5, "turkce": "a"}]']:
            self.dosya.write_text(veri, encoding="utf-8")
            with self.assertRaises(ValueError):
                main.yukle(self.dosya)
            self.assertEqual(self.dosya.read_text(encoding="utf-8"), veri)

    def test_yazma_hatasi(self):
        main.kaydet(self.liste, self.dosya)
        with patch.object(Path, "replace", side_effect=PermissionError):
            with self.assertRaises(PermissionError):
                main.kaydet([], self.dosya)
        self.assertEqual(main.yukle(self.dosya), self.liste)

    def test_karistirma(self):
        with patch("main.random.shuffle", side_effect=list.reverse):
            tur = main.TestTuru(self.liste)
        self.assertEqual(tur.sorular[0]["ingilizce"], "bridge")
        self.assertEqual(self.liste[0]["ingilizce"], "airport")

    def test_iki_yon(self):
        for ters, cevap in [(False, " HAVAALANI "), (True, "AIRPORT")]:
            tur = main.TestTuru(self.liste[:1], ters)
            with self.assertRaises(ValueError):
                tur.cevapla("  ")
            self.assertEqual(tur.sira, 0)
            self.assertTrue(tur.cevapla(cevap))
            self.assertEqual(tur.dogru, 1)

    def test_puan(self):
        self.assertEqual(main.puan_hesapla(2, 3), 67)
        self.assertEqual(main.puan_hesapla(0, 0), 0)
        self.assertEqual(main.puan_hesapla(3, 3), 100)

    def test_yanlislar(self):
        tur = main.TestTuru(self.liste)
        self.assertFalse(tur.cevapla("hata"))
        self.assertTrue(tur.cevapla(tur.sorular[1]["turkce"]))
        self.assertEqual(tur.yanlislar, tur.sorular[:1])
        self.assertEqual(tur.dogru, 1)

    def test_arayuz(self):
        try:
            pencere = tk.Tk()
        except tk.TclError as hata:
            if "display" in str(hata):
                self.skipTest(str(hata))
            raise
        self.addCleanup(pencere.destroy)
        uygulama = main.Uygulama(pencere, self.liste)
        pencere.update()
        with patch.object(main, "DOSYA", self.dosya):
            uygulama.ingilizce.insert(0, "ticket")
            uygulama.turkce.insert(0, "bilet")
            uygulama.ekle()
            uygulama.arama.set("köp")
            uygulama.liste.selection_set("0")
            with patch("main.messagebox.askyesno", return_value=True):
                uygulama.sil()
            self.assertEqual([k["ingilizce"] for k in main.yukle(self.dosya)],
                             ["airport", "ticket"])
        uygulama.baslat(True)
        ilk = uygulama.soru.cget("text")
        for cevap in ["hata", uygulama.tur.sorular[1]["ingilizce"]]:
            uygulama.cevap.insert(0, cevap)
            uygulama.dugme.invoke()
            uygulama.dugme.invoke()
        self.assertIn("50 / 100", uygulama.soru.cget("text"))
        uygulama.dugme.invoke()
        self.assertEqual(uygulama.soru.cget("text"), ilk)
        self.assertEqual(len(uygulama.tur.sorular), 1)
        uygulama.defter()
        pencere.update()


if __name__ == "__main__":
    unittest.main()
