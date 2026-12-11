# Değişiklikler

Sürümlere göre teknik notlar (en yenisi üstte).

## Masaüstü 1.9.4

- Konuşma → yazı, Windows: CTranslate2 16 iş parçacığı ve dolu toplu işlerde bir iş parçacığı yığınını taşırıp (`0xC00000FD`, i9-14900HX) işçiyi iz bırakmadan kapatıyordu; uzun konuşmalı videolar "Dönüştürme aracı hata verdi" ile bitiyordu. Windows'ta işlemci yolu en fazla 4 iş parçacığı kullanır (aynı makinede 4, 6 ve 8 iş parçacığı aynı hızdaydı; `KMP_STACKSIZE` sorunu çözmedi). İşçi çökerse ikinci deneme `--threads 2` ile yapılır
- `speech_worker.cli`: `faulthandler` yerel çökmelerde Python yığınını, yakalanmayan hatalar `SPEECH_ERROR` ile izini işlem kaydına yazar. `Runner.run` başarısız aracın çıkış kodunu ayrıntıya ekler (Windows'ta NTSTATUS onaltılık)

## Masaüstü 1.9.3

- HTML → PDF (ve DOCX/ODT/EPUB): `html_images.fit_images` HTML'i LibreOffice'e vermeden önce düzenler. Boyutsuz resimler LibreOffice'te 96 dpi piksel boyutuyla yerleşiyor ve sayfadan taşıyordu (1600 px ≈ 42 cm); artık oranı korunarak en fazla 640×900 px (≈16,9×23,8 cm) olur. Başsız LibreOffice bağlantılı resimleri hiç yüklemediği için yerel resimler gömülür, WebP gibi biçimler FFmpeg ile PNG'ye çevrilir, tek başına `width="N%"` piksel genişliğe dönüştürülür (yoksa en-boy oranı bozuluyordu)
- `selftest`'e "HTML→PDF resimler" adımı: gömülü, yanındaki dosyadan ve WebP üç resmin üçü de görünmeli ve hiçbiri 500 pt'den geniş olmamalı (pypdf ile çizim matrisinden ölçülür)
- `.github/workflows/paketleri-yenile.yml`: yayımlanmış paketlerin yalnız `donusturucu/` klasörünü değiştirip her paketi kendi sisteminde kurar ve öz-testten geçirir (Linux AppImage x86_64/ARM64 kapsüllerde, Windows ve macOS Apple Silicon/Intel gerçek makinelerde); hepsi geçince yeni sürümü yayımlar, `SHA256SUMS.txt`'yi GitHub'ın özetlerinden üretir
- `.deb`: konuşma ortamı (`asr-env`) güncel Kali'nin Python 3.14'üyle yeniden kurulur; Python 3.13'lü paket `donusturucu-debian13-amd64.deb`. Gömülü pandoc'un eksik bağımlılığı `liblua5.4-0` eklendi

## Android 1.4.4 ve Google Play

- Paket adı `com.donusturucu.app` (Java paketi `org.local.donusturucu` olarak kaldı; manifestte etkinlik adları tam yazılı), hedef API 36, Android 16 geri hareketi için `OnBackInvokedCallback`
- `android/build_aab.py`: Play için App Bundle. Önce `build_apk.py`'yi çalıştırır, sonra `base` modülü ve konuşma modelini taşıyan install-time asset pack `speech_models`'i bundletool ile birleştirir (bundletool Gradle önbelleğinden, ya da `BUNDLETOOL=/yol/bundletool-all.jar`), `signing/` anahtarıyla imzalar ve doğrular. Çıktı: `dist/Donusturucu-arm64.aab`
- Play mağaza metinleri, görseller ve gizlilik politikası depo dışında `../playstore/` klasöründe

## Android 1.4.2 – 1.4.3

- **Hızlı önizleme** (`QuickView.java`): Dosyalar uygulamasında dokununca seçim listesinde "Önizle" çıkar; dosya yöneticisinin üstünde alttan açılan panelde fotoğraf (yakınlaştırma), PDF ve Word/ODT/EPUB (kaydırarak sayfa geçişi), video, ses ve metin gösterilir; dışına dokunmak veya aşağı çekmek kapatır, tam ekran düğmesi var. "Dönüştür" dosyayı çalışma alanına aktarır, sonuçların "Aç" düğmesi de bu görüntüleyiciyi kullanır
- Yakınlaştırılabilir resim görünümü `Widgets.Zoom`
- 1.4.3: panelde önizleme dosyanın en/boy oranında büyür; altında donut biçim seçici ve araç kısayolları. Seçim `quick_action` / `quick_format` ile `MainActivity`'ye geçer: biçim hemen dönüştürülür, araç ayarlarıyla açılır

## Masaüstü (Linux) 1.9.0

- Yeni GTK penceresi `donusturucu/studio.py` (bileşenler `gtkui.py`); `app.main()` artık bunu açar, eski pencere `app.classic_main()` ile durur
- Yeni araçlar `studio_ops.py` (FFmpeg, pypdf, cairo, pdftoppm) ve `pdf_watermark.py`
- Android'deki tasarım ve özellikler: donut biçim seçici, araç ızgarası, Önizle, filigran silme, ses temizleme, küçültme, PDF sayfa araçları, fotoğraf
- Windows/macOS ve tarayıcı: aynı tasarımın HTML hâli `donusturucu/web/index.html`, yerel sunucu `donusturucu/webapp.py` (yalnız 127.0.0.1 ve rastgele anahtar). Masaüstü kipinde dosyalar yerinde okunur, sonuçlar kayıt klasörüne yazılır, sayfa Edge/Chrome uygulama penceresinde açılır; eski Tk penceresi `launch.py --tk` ile
- Başlat/Önizle mantığı `donusturucu/jobs.py`'de ortak; motor cairo gerektirmez (fotoğraftan PDF doğrudan yazılır)
- `browser-ui/server.py` artık `webapp.serve(desktop=False)` çağırır

## Android 1.4.0

- Yeni arayüz: Ana sayfa / Geçmiş / Ayarlar, dosya küçük resimleri, donut biçim seçici, araç ızgarası, vurgu rengi seçimi
- İşlemden önce **Önizle**: videoda kısa örnek klip ve tahmini boyut, seste orijinal/sonuç dinleme, PDF ve fotoğrafta önce/sonra kaydırıcısı
- **Filigran / logo silme**: video ve fotoğrafta alan çerçeveleyip çevreden doldurma veya bulanıklaştırma (FFmpeg `delogo`/`boxblur`); PDF'de filigran katmanı, açıklaması, yarı saydam eğik yazı veya verilen kelime otomatik silinir, gerekirse alan kapatılır (`PdfWatermark.java`)
- **Sesi temizle**: hışırtı (`afftdn`), cızırtı/tıkırtı (`adeclick`, `adeclip`), uğultu (`highpass`, `bandreject`), konuşmayı netleştirme ve ses seviyesi dengeleme (`loudnorm`); videoda görüntü kopyalanır
- Video ve PDF küçültme, PDF sayfa seçme/silme/sıralama/döndürme, PDF → PNG/JPG, fotoğraf → JPG/PNG/WEBP/BMP/PDF, fotoğraflardan PDF
- Cihaz testi: `adb shell am start -n org.local.donusturucu/.MainActivity --ez tools_test true` (`ToolsSelfTest.java`)
- Diğer dağıtımlar (masaüstü, HTML) değişmedi.
