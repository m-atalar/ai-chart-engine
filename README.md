# AI Chart Engine

"From Data to Viz" metodolojisine dayalı akıllı veri görselleştirme motoru. Veri setinizi yükleyin, sistem otomatik olarak en uygun grafikleri R (ggplot2) ile üretsin!

## Özellikler

- **Otomatik Veri Analizi**: Pandas ile sütun tiplerini otomatik tespit eder
- **Akıllı Grafik Seçimi**: "From Data to Viz" kurallarına göre en uygun grafikleri belirler
- **Profesyonel Görselleştirme**: R (ggplot2) ile yüksek kaliteli grafikler
- **Maksimum 10 Grafik**: Kullanıcı tercihine göre en önemli 10 grafiği gösterir
- **Büyük Veri Desteği**: 10,000+ satırlık veri setleri için otomatik örnekleme
- **Modern Tema**: theme_minimal() ile temiz ve profesyonel görünüm
- **R Otomatik Tespit**: Windows'ta R'ı otomatik bulur, manuel path de belirtilebilir

## Desteklenen Grafik Türleri

### Tek Sayısal Değişken
- Histogram
- Density Plot

### İki Sayısal Değişken
- Scatterplot (Dağılım Grafiği)
- Hexbin
- Line Plot (Zaman Serisi)
- Area Plot (Alan Grafiği)

### Üç Sayısal Değişken
- Bubble Plot (Baloncuk Grafiği)

### Çoklu Sayısal Değişken
- Correlogram (Korelogram)
- Heatmap (Isı Haritası)

### Sayısal + Kategorik
- **Tek Gözlem**: Barplot, Lollipop
- **Çoklu Gözlem**: Boxplot, Violin Plot

### Kategorik + Çoklu Sayısal
- Parallel Coordinates (Paralel Koordinatlar)

## Kurulum

### 1. Python Bağımlılıkları

```bash
pip install -r requirements.txt
```

### 2. R Kurulumu

R'ı indirin ve kurun: https://cran.r-project.org/

### 3. R Paketlerini Yükleyin

R konsolunda:

```r
install.packages(c(
    "tidyverse",      # ggplot2, dplyr, tidyr
    "viridis",        # Renk paleti
    "GGally",         # ggpairs, ggparcoord
    "reshape2"        # melt
))
```

**Not:** hrbrthemes paketi bazı R versiyonlarında mevcut değil, bu yüzden `theme_minimal()` kullanıyoruz.

## Kullanım

```bash
streamlit run app.py
```

Tarayıcınızda otomatik olarak açılacaktır (genellikle http://localhost:8501)

## Proje Yapısı

```
AI_Chart_Engine4/
├── app.py                           # Ana Streamlit uygulaması
├── requirements.txt                  # Python bağımlılıkları
├── README.md                        # Bu dosya
│
├── config/
│   └── settings.py                  # Konfigürasyon ayarları
│
├── core/
│   ├── data_analyzer.py             # Veri tipi analizi
│   ├── chart_decision_engine.py     # Grafik karar motoru
│   ├── r_executor.py                # R subprocess yönetimi
│   └── file_manager.py              # Dosya işlemleri
│
├── r_templates/
│   ├── base_template.py             # Ortak R setup
│   ├── single_numeric.py            # Tek sayısal değişken grafikleri
│   ├── two_numeric.py               # İki sayısal değişken grafikleri
│   ├── time_series.py               # Zaman serisi grafikleri
│   ├── three_numeric.py             # Üç sayısal değişken grafikleri
│   ├── multi_numeric.py             # Çoklu sayısal değişken grafikleri
│   ├── num_cat_single.py            # Sayısal+Kategorik (tek gözlem)
│   ├── num_cat_multi.py             # Sayısal+Kategorik (çoklu gözlem)
│   └── cat_multi_num.py             # Kategorik+Çoklu Sayısal
│
└── output/
    ├── charts/                      # Üretilen grafikler
    ├── temp_data/                   # Geçici CSV dosyaları
    └── r_scripts/                   # Debug için R scriptleri
```

## Nasıl Çalışır?

1. **Veri Yükleme**: CSV veya Excel dosyanızı yükleyin
2. **Otomatik Analiz**:
   - Sütun tipleri tespit edilir (numeric, categorical, date)
   - Zaman serisi kontrolü yapılır
   - Grup gözlem sayıları hesaplanır
3. **Grafik Karar Motoru**: "From Data to Viz" kurallarına göre uygun grafikler belirlenir
4. **R ile Üretim**:
   - Her grafik için R kodu üretilir
   - subprocess ile R çalıştırılır
   - Grafikler PNG olarak kaydedilir
5. **Görüntüleme**: Grafikler Streamlit arayüzünde gösterilir

## Konfigürasyon

`config/settings.py` dosyasından ayarları özelleştirebilirsiniz:

- `MAX_ROWS_FOR_PROCESSING = 10000`: Maksimum işlenecek satır sayısı
- `MAX_CHARTS_TO_GENERATE = 10`: Maksimum grafik sayısı
- `R_TIMEOUT = 60`: R script timeout süresi (saniye)
- `DEFAULT_WIDTH = 10`: Grafik genişliği
- `DEFAULT_HEIGHT = 6`: Grafik yüksekliği
- `DEFAULT_DPI = 150`: Grafik çözünürlüğü

## Hata Giderme

### R bulunamıyor

1. R'ın kurulu olduğundan emin olun: https://cran.r-project.org/
2. Sidebar'da "R Path" kısmına manuel path girin:
   - Örnek: `C:/Program Files/R/R-4.3.2/bin/Rscript.exe`

### R paketi eksik hatası

R konsolunda eksik paketi yükleyin:

```r
install.packages("paket_adi")
```

### Grafik oluşturulamıyor

- "R Hata Detayları" kısmını açıp hatayı inceleyin
- Veri setinizin uygun formatta olduğundan emin olun
- Eksik değerler (NA) çok fazlaysa temizleyin

## Katkıda Bulunma

Bu proje "From Data to Viz" (https://www.data-to-viz.com/) metodolojisini kullanmaktadır.

## Lisans

Bu proje eğitim amaçlıdır.

## İletişim

Sorularınız için issue açabilirsiniz.
