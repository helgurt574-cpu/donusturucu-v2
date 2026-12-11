**Dönüştürücü** — belge, fotoğraf, ses ve video dosyalarını internete yüklemeden dönüştüren, önizleyen ve düzenleyen uygulama.

**Masaüstü 1.9.4 · Android 1.4.4**

## İndir

| Cihaz | Dosya |
| --- | --- |
| Android 9+ (64 bit) | `Donusturucu-Android-arm64.apk` · ya da [Google Play](https://play.google.com/store/apps/details?id=com.donusturucu.app) |
| Linux 64 bit (tüm dağıtımlar) | `Donusturucu-Linux-x86_64.AppImage` |
| Linux ARM (Raspberry Pi 4/5 vb.) | `Donusturucu-Linux-arm64.AppImage` |
| Kali (güncel, Python 3.14) | `donusturucu-kali-amd64.deb` |
| Debian 13 (Python 3.13) | `donusturucu-debian13-amd64.deb` |
| Windows 10 / 11 | `Donusturucu-Windows-x64-Kurulum.exe` |
| macOS 13+ (Apple Silicon M1–M4) | `Donusturucu-macOS-Apple-Silicon-Kurulum.pkg` |
| macOS 13+ (Intel) | `Donusturucu-macOS-Intel-Kurulum.pkg` |

Kullanım kılavuzu: `Donusturucu-Kullanim-Kilavuzu.pdf` · kurulum notları: `KURULUM.txt` · sağlama toplamları: `SHA256SUMS.txt`

## 1.9.4'te düzeltilenler

- **Konuşmayı yazıya dökme (Windows):** çok çekirdekli işlemcilerde (ör. Intel i9 HX) uzun konuşmalı videolar "Dönüştürme aracı hata verdi" ile yarıda kalıyordu. Konuşma motoru artık Windows'ta en fazla 4 iş parçacığı kullanıyor (hız aynı) ve yine de çökerse kendiliğinden daha güvenli ayarla yeniden deniyor
- Bir dönüştürme aracı çökerse işlem kaydında artık gerçek hata ve çıkış kodu görünüyor

## 1.9.3'te düzeltilenler

- **HTML → PDF:** büyük resimler sayfanın sağından taşıp kesiliyordu; artık oranı korunarak sayfaya sığıyor. HTML dosyasının yanındaki resimler ve WebP resimler de artık görünüyor (Word, ODT ve EPUB'a dönüştürmede de)
- **Kali paketi** güncel Kali'nin Python 3.14'üne göre yeniden kuruldu; Python 3.13 kullanan Debian 13 için ayrı paket var
- `.deb` paketine eksik `liblua5.4-0` bağımlılığı eklendi (temiz sistemde e-kitap dönüştürme çalışmıyordu)
- Her paket kendi sisteminde kurulup kendi kendine testten geçirildi: Windows ve macOS (Apple Silicon ve Intel) gerçek makinelerde

## 1.9.2 yenilikleri

- Her platformda aynı yeni tasarım: yuvarlak biçim seçici, araç ızgarası, aydınlık/karanlık tema, 5 vurgu rengi
- İşlemden önce **önizleme**: videoda örnek klip ve tahmini boyut, seste önce/sonra dinleme, PDF ve fotoğrafta kaydırmalı karşılaştırma
- **Filigran / logo silme** (video, fotoğraf, PDF) ve **ses temizleme** (hışırtı, cızırtı, uğultu)
- Video ve PDF küçültme, PDF sayfa araçları, fotoğraf dönüştürme
- Android: Dosyalar uygulamasından dokununca açılan **hızlı önizleme paneli**; panelden tek dokunuşla dönüştürme ve araç kısayolları
- Android 16 (API 36) desteği

## Kurulum notları

- **Linux:** `chmod +x Donusturucu-Linux-x86_64.AppImage` → çalıştırın. Uygulama menüsüne eklemek için `./Donusturucu-Linux-x86_64.AppImage --kur`. FUSE hatasında: Ubuntu 22.04 `sudo apt install libfuse2`, 24.04+ `sudo apt install libfuse2t64`.
- **Windows:** "Windows bilgisayarınızı korudu" uyarısında **Ek bilgi → Yine de çalıştır** (paket imzasız).
- **macOS:** "Geliştirici doğrulanamadı" uyarısında **Sistem Ayarları → Gizlilik ve Güvenlik → Yine de Aç**.
- **Android:** 1.4.4 ile paket adı `com.donusturucu.app` oldu; eski sürüm kuruluysa yeni sürüm ayrı uygulama olarak kurulur, eskisini kaldırabilirsiniz.

Dönüştürme işlemleri internet gerektirmez; dosyalar cihazdan çıkmaz.

