# Perakende Stok Optimizasyonu

<div align="center">

![Python](https://img.shields.io/badge/Python-3.8%2B-blue?logo=python&logoColor=white)
![Pandas](https://img.shields.io/badge/Pandas-2.0%2B-150458?logo=pandas&logoColor=white)
![NumPy](https://img.shields.io/badge/NumPy-1.24%2B-013243?logo=numpy&logoColor=white)
![Matplotlib](https://img.shields.io/badge/Matplotlib-3.7%2B-11557c)
![License](https://img.shields.io/badge/License-MIT-green)
![Status](https://img.shields.io/badge/Status-Active-brightgreen)

**12 farklı optimizasyon algoritması ile perakende stok yönetimini veri odaklı hale getiren kapsamlı analiz sistemi.**

[Özellikler](#-özellikler) • [Kurulum](#-kurulum) • [Kullanım](#-kullanım) • [Analizler](#-analiz-modülleri) • [Mimari](#-sistem-mimarisi)

</div>

---

## Proje Hakkında

Bu proje, perakende sektöründe stok yönetiminin en kritik sorunlarına — stoksuzluk, aşırı stok, tedarikçi riskleri, düşük karlılık — veri bilimi yöntemleriyle çözüm üretir.

500 ürün, 150.000+ satış işlemi ve 188.000+ stok hareketi içeren gerçekçi sentetik veri seti üzerinde çalışır. ABC analizinden EOQ optimizasyonuna, talep tahmininden sepet analizine kadar 12 modül tek bir akışta çalışır.

---

## Özellikler

- **12 analiz modülü** tek `run_complete_analysis()` çağrısıyla çalışır
- **Gerçekçi sentetik veri** — mevsimsellik, fiyat elastikiyeti, promosyon simülasyonu
- **Ağırlıklı risk skorları** — çok kriterli tedarikçi ve stoksuzluk değerlendirmesi
- **Çoklu çıktı formatları** — konsol özeti, Markdown, LaTeX, PDF
- **8 şube, 8 kategori, 6 tedarikçi** bazlı detaylı lokasyon analizi

---

## Kurulum

```bash
# Repoyu klonla
git clone https://github.com/ks123098/perakende-stok-optimizasyonu.git
cd perakende-stok-optimizasyonu

# Bağımlılıkları yükle
pip install -r requirements.txt

# (İsteğe bağlı) Yeni sentetik veri seti üret
python Dataset_generator.py

# Tüm analizleri çalıştır
python stock_analysis.py
```

> **Python 3.8+** gereklidir.

---

## Kullanım

```python
from stock_analysis import StockOptimizationAnalyzer

analyzer = StockOptimizationAnalyzer()
analyzer.load_data()
results = analyzer.run_complete_analysis()

# Belirli bir analizi ayrı çalıştır
abc_df    = analyzer.abc_analysis()
eoq_df    = analyzer.eoq_analysis()
forecast  = analyzer.demand_forecasting()
```

`results` sözlüğü tüm analizlerin DataFrame çıktılarını ve öneri listesini içerir.

---

## Sistem Mimarisi

```mermaid
flowchart TD
    A[Dataset_generator.py\nSentetik Veri Üretimi] --> B[(datasets/)]
    B --> C1[products.csv\n500 ürün]
    B --> C2[sales.csv\n150K işlem]
    B --> C3[stock_movements.csv\n188K hareket]
    B --> C4[suppliers.csv\n500 tedarikçi kaydı]

    C1 & C2 & C3 & C4 --> D[StockOptimizationAnalyzer\nstock_analysis.py]

    D --> E1[ABC Analizi]
    D --> E2[EOQ Analizi]
    D --> E3[Mevsimsellik & Trend]
    D --> E4[Tedarikçi Performans]
    D --> E5[Stok Seviyesi]
    D --> E6[Stok Devir Hızı]
    D --> E7[Talep Tahmini]
    D --> E8[Şube Analizi]
    D --> E9[Karlılık Analizi]
    D --> E10[Stoksuzluk Analizi]
    D --> E11[Sepet Analizi]
    D --> E12[Optimizasyon Önerileri]

    E1 & E2 & E3 & E4 & E5 & E6 & E7 & E8 & E9 & E10 & E11 & E12 --> F[Çıktılar]

    F --> G1[Konsol Özeti]
    F --> G2[Markdown Rapor]
    F --> G3[LaTeX Rapor]
    F --> G4[PDF Rapor]
```

---

## Analiz Akışı

```mermaid
flowchart LR
    START([Başlat]) --> LOAD[Veri Yükle]
    LOAD --> ABC[ABC Analizi\nPareto 80/95]
    ABC --> EOQ[EOQ Hesapla\n√2DS/H]
    EOQ --> SEASON[Mevsimsellik\nZaman Serisi]
    SEASON --> SUPPLIER[Tedarikçi Risk\nAğırlıklı Skor]
    SUPPLIER --> STOCK[Stok Seviyesi\nMin/Max Eşik]
    STOCK --> TURNOVER[Devir Hızı\nCiro/Ort.Stok]
    TURNOVER --> DEMAND[Talep Tahmini\n3 Aylık Ort.]
    DEMAND --> BRANCH[Şube Analizi]
    BRANCH --> PROFIT[Karlılık\nBrüt Marj]
    PROFIT --> STOCKOUT[Stoksuzluk\nRisk Skoru]
    STOCKOUT --> BASKET[Sepet Analizi\nÇapraz Satış]
    BASKET --> RECO[Öneriler Üret]
    RECO --> END([Rapor])
```

---

## ABC Analizi Mantığı

```mermaid
flowchart TD
    A[Tüm Ürünler] --> B[Satış Değerine Göre Sırala]
    B --> C[Kümülatif % Hesapla]
    C --> D{Kümülatif %}
    D -->|≤ %80| E[A Sınıfı\nKritik Ürünler\nMaks. Kontrol]
    D -->|%80 - %95| F[B Sınıfı\nÖnemli Ürünler\nDüzenli Kontrol]
    D -->|> %95| G[C Sınıfı\nDüşük Değerli\nPeriyodik Kontrol]
    E --> H[Stok Önceliği: Yüksek]
    F --> I[Stok Önceliği: Orta]
    G --> J[Stok Önceliği: Düşük]
```

---

## EOQ Optimizasyon Modeli

```mermaid
flowchart LR
    A[Yıllık Talep\nD] --> EOQ
    B[Sipariş Maliyeti\nS = 50 TL] --> EOQ
    C[Stok Tutma Maliyeti\nH = %20 × Fiyat] --> EOQ
    EOQ["EOQ = √(2DS / H)"]
    EOQ --> ROP[Yeniden Sipariş Noktası\nROP = Günlük Talep × Temin Süresi]
    ROP --> ACTION{Stok < ROP?}
    ACTION -->|Evet| ORDER[Sipariş Ver\nMiktar = EOQ]
    ACTION -->|Hayır| WAIT[Bekle]
```

---

## Tedarikçi Risk Değerlendirmesi

```mermaid
flowchart TD
    A[Tedarikçi Verisi] --> B[Teslimat Oranı\nAğırlık: %40]
    A --> C[Kalite Skoru\nAğırlık: %30]
    A --> D[Maliyet Sapması\nAğırlık: %30]
    B & C & D --> E["Risk = (1-Teslimat)×0.4\n+ (1-Kalite)×0.3\n+ |Maliyet Sapması|×0.3"]
    E --> F{Risk Skoru}
    F -->|< 0.15| G[Düşük Risk\nMevcut Tedarikçi Koru]
    F -->|0.15 - 0.30| H[Orta Risk\nİzleme Planı Oluştur]
    F -->|> 0.30| I[Yüksek Risk\nAlternatif Tedarikçi Ara]
```

---

## Stoksuzluk Risk Matrisi

```mermaid
flowchart LR
    A[Mevcut Stok] --> RISK
    B[Minimum Stok] --> RISK
    RISK["Risk = (Min - Mevcut) / Min\n(0 altı = 0)"]
    RISK --> CAT{Risk Skoru}
    CAT -->|> 0.5| HIGH[Yüksek Risk\nAcil Sipariş]
    CAT -->|0.2 - 0.5| MED[Orta Risk\nSipariş Planla]
    CAT -->|0 - 0.2| LOW[Düşük Risk\nİzle]
    CAT -->|= 0| NONE[Risk Yok\nNormal]
```

---

## Analiz Modülleri

| # | Modül | Yöntem | Çıktı |
|---|-------|--------|-------|
| 1 | **ABC Analizi** | Pareto (%80/%95) | Ürün öncelik sınıfları |
| 2 | **EOQ Analizi** | `√(2DS/H)` formülü | Optimal sipariş miktarı |
| 3 | **Mevsimsellik & Trend** | Aylık zaman serisi | Sezonluk satış örüntüleri |
| 4 | **Tedarikçi Performans** | Ağırlıklı risk skoru | Tedarikçi risk sıralaması |
| 5 | **Stok Seviyesi** | Min/Max eşik karşılaştırma | Kritik/Normal/Aşırı sınıfı |
| 6 | **Stok Devir Hızı** | Satış / Ortalama Stok | Hızlı/Yavaş dönen ürünler |
| 7 | **Talep Tahmini** | 3 aylık hareketli ortalama | Gelecek ay talep tahmini |
| 8 | **Şube Analizi** | Lokasyon bazlı agregasyon | Şube performans sıralaması |
| 9 | **Karlılık Analizi** | Brüt kâr marjı | Kârlılık segmentasyonu |
| 10 | **Stoksuzluk Analizi** | Risk skoru hesabı | Riskli ürün listesi |
| 11 | **Sepet Analizi** | Ürün çifti ilişkilendirme | Çapraz satış fırsatları |
| 12 | **Optimizasyon Önerileri** | Kural tabanlı öneri motoru | Öncelikli aksiyon listesi |

---

## Veri Seti

| Dosya | Satır Sayısı | Açıklama |
|-------|-------------|----------|
| `products.csv` | 500 | Ürün kataloğu — kategori, fiyat, stok limitleri, temin süresi |
| `sales.csv` | 150,224 | Satış işlemleri — tarih, miktar, gelir, indirim, lokasyon |
| `stock_movements.csv` | 188,803 | Günlük stok hareketleri — giriş/çıkış, birim maliyet |
| `suppliers.csv` | 500 | Tedarikçi KPI'ları — teslimat, kalite, maliyet sapması |

Veriler `Dataset_generator.py` ile yeniden üretilebilir. Mevsimsellik, fiyat elastikiyeti, promosyon ve hafta sonu etkileri simüle edilmiştir.

---

## Proje Yapısı

```
perakende-stok-optimizasyonu/
├── stock_analysis.py          # Ana analiz motoru (StockOptimizationAnalyzer sınıfı)
├── yontemler.py               # Algoritma kütüphanesi (12 yardımcı fonksiyon)
├── Dataset_generator.py       # Sentetik veri üreteci
├── requirements.txt           # Python bağımlılıkları
├── datasets/
│   ├── products.csv
│   ├── sales.csv
│   ├── stock_movements.csv
│   └── suppliers.csv
├── Perakende_Stok_Optimizasyon_Analiz_Raporu.md
├── Perakende_Stok_Optimizasyon_Raporu.tex
└── Perakende Stok Optimizasyon Analiz Raporu.pdf
```

---

## Temel Bulgular (Örnek Çıktı)

```
ABC Analizi:
  A Sınıfı → 398 ürün, 1.19 Milyar TL gelir (%79.84)
  B Sınıfı →  75 ürün, 0.22 Milyar TL gelir (%15.12)
  C Sınıfı →  27 ürün, 0.07 Milyar TL gelir (% 5.04)

EOQ:
  Ortalama EOQ: 74 adet
  Toplam yıllık stok maliyeti: 2,991,530 TL

Mevsimsellik:
  Zirve ay: Ağustos (129.4M TL)
  En düşük: Haziran (63.3M TL)

Stok Durumu:
  Normal: %71.4 (357 ürün)
  Kritik / Aşırı: %28.6 (acil müdahale gerekli)
```

---

## Lisans

[MIT](LICENSE) — Eyüp Altuğ Tunç
