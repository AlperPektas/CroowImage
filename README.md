# Croow — CroowImage

**Croow — Alper Pektas tarafından kurumlardan bağımsız olarak geliştirilmiştir.**

Croow, kendi renk hafızası ve öğrenilmiş piksel yollarıyla çalışan bir görüntü motorudur.

- **CRW7 formatı:** Görüntüyü kayıpsız saklar. Palet, motorun renk hafızasındaki köklerden kurulur.
- **Detaylandır:** Görüntüyü öğrenilmiş piksel yollarıyla ×2, ×4, ×8 … büyütür. Orijinalin ötesindeki pikseller motorun tahminidir.
- **Motorla yeniden çiz:** Görüntüyü yarı boyuttan, pikselleri motorun kendi yollarıyla üreterek yeniden çizer.
- **Detaylı CRW:** Orijinali, uygulanan adımları ve o anki piksel yollarını tek dosyada taşır. Açıldığında aynı sonuç aynen yeniden üretilir.

## Croow App (Linux · Windows · macOS)

[Releases](https://github.com/AlperPe/CroowImage/releases/latest) sayfasından indirin:

| Sistem | Dosya |
|---|---|
| Linux (x86_64) | `CroowApp-linux-x86_64` |
| Windows (x86_64) | `CroowApp-windows-x86_64.exe` |
| macOS (Apple Silicon) | `CroowApp-macos-arm64` |

Uygulama bilgisayarınızda yerel bir Croow motoru başlatır ve arayüzü tarayıcıda açar. Her şey sizin bilgisayarınızda çalışır, internete hiçbir şey gönderilmez. Tarayıcı sekmesi kapanınca uygulama kendiliğinden kapanır.

- **Linux:** `chmod +x CroowApp-linux-x86_64 && ./CroowApp-linux-x86_64 dosya.crw`
- **Windows:** Dosya imzasız olduğu için SmartScreen uyarı verebilir: "Ek bilgi" → "Yine de çalıştır". `.crw` dosyalarına sağ tıklayıp "Birlikte aç" ile uygulamayı seçebilirsiniz.
- **macOS:** Dosya imzasız olduğu için ilk açılışta Terminal'de şunu çalıştırın:
  `xattr -d com.apple.quarantine CroowApp-macos-arm64 && chmod +x CroowApp-macos-arm64`

**Hafıza (isteğe bağlı):** `universal_roots.crwm` dosyası uygulamanın yanına ya da `~/.croow/` klasörüne konursa, Detaylandır o hafızanın piksel yollarını kullanır. Detaylı CRW dosyaları kendi yollarını taşıdığı için hafıza olmadan da aynen açılır. Eğitilmiş hafıza dosyaları bu depoda yer almaz.

## Kaynaktan çalıştırma

```bash
pip install pillow numpy
python app/croow_app.py            # Croow App
python api/croow_server.py         # sunucu motoru (nginx arkasında, 127.0.0.1:8080)
python egitim/croow_egit.py <foto_klasoru> --hafiza universal_roots.crwm   # hafıza eğitimi
```

## Depo düzeni

| Klasör | İçerik |
|---|---|
| `api/` | Motor: CRW kodlayıcı/açıcı, renk hafızası (`roots_memory.py`), piksel yolları (`paths_memory.py`), web API |
| `site/` | Web arayüzü |
| `app/` | Croow App (masaüstü) |
| `egitim/` | Hafıza eğitim betiği |
| `deploy/` | nginx ve systemd örnek ayarları |
| `.github/workflows/` | Her `v*` etiketinde üç sistem için otomatik derleme |

## Teşekkür
Croow'un geliştirilmesinde Anthropic'in yapay zekâ asistanı Claude'dan
kodlama desteği alınmıştır. Proje fikri, tasarım kararları ve tüm haklar
Alper Pektas'a aittir.

## Lisans

Copyright (C) 2026 Alper Pektas

Bu program **GNU Affero Genel Kamu Lisansı sürüm 3 (AGPLv3)** ile lisanslıdır (`LICENSE`). Ek koşullar `NOTICE` dosyasındadır:

- Yazar bildirimi ("Croow — Alper Pektas tarafından geliştirilmiştir.") kaynakta, her kopyada, belgelerde ve kullanıcı arayüzünde korunmalıdır.
- Değiştirilmiş sürümler orijinal Croow gibi sunulamaz.
- Bu programı ya da değiştirilmiş bir sürümünü ağ hizmeti olarak sunan herkes, kullanıcılarına tam kaynak kodunu sunmak zorundadır (AGPLv3 Madde 13).
