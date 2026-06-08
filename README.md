Projen İçin Hazır README Şablonu (README.md)
Markdown

# CARLA Simülatörü ile Otonom Şerit Takip Sistemi

Bu proje, otonom sürüş tekniklerini öğrenmek ve test etmek amacıyla **CARLA Simülatörü** üzerinde geliştirilmiş bir şerit takip (Lane Keeping) sistemidir. Proje kapsamında görüntü işleme için **OpenCV** ve aracın direksiyon kontrolü için **PID Kontrolcü** entegrasyonu gerçekleştirilmiştir.

## 🚀 Proje Özellikleri
* **Algılama (Perception):** CARLA üzerindeki RGB kamera sensöründen alınan anlık görüntüler HSV renk uzayına çevrilerek yol üzerindeki beyaz/sarı şeritler filtrelenir. ROI (Bölge Belirleme) ve HoughLinesP algoritmaları kullanılarak şerit çizgileri ve yolun merkez noktası tespit edilir.
* **Kontrol (Control):** Aracın merkezden sapma miktarı ($error$) hesaplanır. Bu hata değeri, özel olarak optimize edilmiş bir **PID Kontrolcü** mekanizmasına beslenerek aracın yumuşak ve kararlı bir şekilde şeritte kalmasını sağlayacak direksiyon açısı ($steer$) üretilir.

## 🛠️ Kullanılan Teknolojiler
* **Ubuntu** (İşletim Sistemi)
* **CARLA Simulator** (Otonom Sürüş Ortamı)
* **Python 3.7+** (Anaconda Ortamı)
* **OpenCV** (Görüntü İşleme)
* **NumPy** (Matematiksel ve Matris İşlemleri)

## 📦 Kurulum ve Çalıştırma

### 1. CARLA Simülatörünü Başlatın
Öncelikle arka planda CARLA sunucusunun çalıştığından emin olun:
```bash
cd ~/carla
./CarlaUE4.sh

2. Proje Ortamını Aktif Edin ve Kodu Çalıştırın

Terminalde proje dizinine giderek sanal ortamınızı aktif edin ve ana betiği çalıştırın:
Bash

conda activate carla_py37
cd ~/otonom_lane
QT_QPA_PLATFORM=xcb python main.py

📝 Algoritma Mantığı

    Görüntü Önişleme: Kamera görüntüsü gürültülerden arındırılır (Gaussian Blur) ve HSV renk filtrelemesiyle asfalt üzerindeki gölgeler elenir.

    Hata Hesaplama: Yolun geometrik merkezi ile kameranın (aracın) merkez çizgisi arasındaki piksel farkı (error) bulunur.

    PID Çıktısı:
    u(t)=Kp​e(t)+Ki​∫e(t)dt+Kd​dtde(t)​

    Formülü kullanılarak direksiyon komutu anlık olarak güncellenir.


---

### Projeni Bir Adım Öne Geçirecek İpucu 📸
Otonom sürüş esnasında OpenCV ekranının (`image_0d4a98.jpg` görüntüsündeki gibi açılan o pencerenin) bir ekran görüntüsünü alıp bu README dosyasının içine resim olarak eklersen projen tam bir mühendislik portfolyosu gibi durur.

README dosyasını eklerken veya CARLA kodunun son HSV güncel halini test ederken sormak istediğin bir yer var mı?
