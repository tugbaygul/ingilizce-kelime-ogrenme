# Kelime Defterim

Programlamaya Giriş dersi için hazırlanmış Türkçe bir masaüstü uygulamasıdır.
Amacı, İngilizce kelimeleri iki yönde hatırlama ve yanlışları tekrar etme
alışkanlığı kazandırmaktır. Başlangıç listesinde A2 düzeyinde 20 kelime bulunur.

## Çalıştırma

Python 3.12 veya 3.13 ve Tkinter destekli bir masaüstü oturumu gerekir.
Harici Python paketi gerekmez. Terminalde proje klasörüne geçin ve çalıştırın.

```bash
python main.py
```

Sisteminizde Python komutu farklıysa Windows'ta `py main.py`, Linux veya
macOS'ta `python3 main.py` kullanın. `python -m tkinter` küçük bir deneme
penceresi açmalıdır. Ubuntu ve Debian'da sistem Python'u için Tkinter
eksikse `sudo apt install python3-tk` ile kurulabilir.

## Kullanım

1. İngilizce kelimeyi ve Türkçe anlamını yazıp **Kelime ekle** düğmesine basın.
   Boş alanlar ve aynı İngilizce kelimenin tekrar eklenmesi engellenir.
2. **Ara** alanına iki dilden birinde kelimenin bir bölümünü yazın.
   Kaydı kaldırmak için satırı seçin, **Seçileni sil** düğmesine basıp onaylayın.
3. **İngilizce → Türkçe** veya **Türkçe → İngilizce** yönünü seçin.
   Arama yalnızca tabloyu filtreler. Test tüm kayıtları rastgele sırayla sorar.
4. Cevabı yazıp Enter'a veya **Kontrol et** düğmesine basın.
   Kayıtlı karşılık aranır. Büyük ve küçük harf farkı ile fazla boşluklar
   önemsenmez. Eş anlamlılar otomatik tanınmaz.
5. Son sorudan sonra **Sonucu gör** düğmesiyle puanı inceleyin.
   Her turda doğru sayısı soru sayısına bölünür, 100 ile çarpılır ve
   en yakın tam sayıya yuvarlanır. Örneğin 20 soruda 16 doğru 80 puandır.
   **Yanlışları tekrar çöz** aynı yönde yalnızca yanlışlarla yeni bir tur açar.

## Dosyalar ve veri güvenliği

- `main.py` kelime işlemlerini, test turunu ve Tkinter ekranlarını içerir.
- `kelimeler.json` her kelimeyi İngilizce ve Türkçe alanları olan bir sözlük
  olarak saklar. Ekleme ve silme anında kaydedilir. Dosya eksikse liste
  boş açılır ve ilk eklemede dosya oluşturulur. Bozuksa uygulama uyarı
  verip kapanır. Dosyanın bir kopyasını alıp hatayı düzeltin.
- `test_main.py` geçici dosyalarla çalışır ve kendi kelimelerinizi değiştirmez.

## Testler

```bash
python -m unittest -v
```

Testler giriş doğrulamasını, aramayı, dosya işlemlerini, karıştırmayı,
iki yönü, puanı ve yanlışları sınar. Grafik testi ayrıca ekleme, filtreli
silme ve tekrar turunu kontrol eder. Ekransız oturumda bu test atlanır.

## Yapay zekâ kullanımı

OpenAI Codex, verilen özelliklere göre uygulama kodunu, başlangıç listesini,
testleri ve bu belgeyi hazırladı. Kodun anlaşılır olması için Türkçe adlar
ve açıklamalar kullandı. Testleri iki Python sürümünde çalıştırdı ve
bulut masaüstünde uygulamanın açılışını kontrol etti.

ChatGPT, proje konusunun belirlenmesi, uygulama özelliklerinin planlanması, GitHub ve Codex bağlantısının kurulması, Codex'e verilen komutların hazırlanması ve uygulamanın test edilmesi süreçlerinde rehberlik amacıyla kullanıldı. Geliştirilen uygulama kendi bilgisayarımda çalıştırılarak özellikleri kontrol edildi.
