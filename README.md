# Python Uzay Uydu Simülatörü

Gerçek fizik yasalarına dayanan, klavye ile kontrol edilebilen 3 boyutlu uydu yörünge simülatörü. Dünya'nın kütlesi, yarıçapı ve evrensel yerçekimi sabiti kullanılarak hesaplanan yörünge dinamikleri, `matplotlib` ile gerçek zamanlı olarak görselleştirilir.

---

## Genel Bakis

Bu proje, bir uyduyu yerçekimi altında yörüngede tutar ve kullanıcının klavye girdileriyle uyduya anlık hız degisimi (Delta-V) uygulamasina imkan verir. Simülasyon her animasyon karesi için 15 fizik alt-adimi hesaplar; bu sayede hem akici bir görsel hem de hassas fizik hesaplamasi elde edilir.

---

## Özellikler

- Gercek fiziksel sabitler kullanilarak hesaplanan yerçekimi ivmesi
- Euler-Cromer sayisal integrasyon yöntemi ile konum ve hiz güncellemesi
- 3 boyutlu yörünge izi ve Dünya küresi görseli
- Kaçis hizi ve Dünya'ya çarpma algilama mekanizmalari
- Canli telemetri paneli (irtifa, hiz, konum, durum)
- Klavye ile uydu manevra kontrolü

---

## Kullanilan Teknolojiler

| Kutuphane | Kullanim Amaci |
|---|---|
| `numpy` | Vektör hesaplamalari, yerçekimi ivmesi, hiz büyüklügü |
| `matplotlib` | 3B görsellestime, animasyon, telemetri paneli |
| `matplotlib.animation.FuncAnimation` | Gerçek zamanli animasyon döngüsü |

---

## Kurulum

### Gereksinimler

- Python 3.8 veya üzeri
- `numpy`
- `matplotlib`

### Bagimliliklari Yükleme

```bash
pip install numpy matplotlib
```

### Çalistirma

```bash
git clone https://github.com/TurkerAlbayrak/python-space-satellite-sim.git
cd python-space-satellite-sim
python main.py
```

---

## Kullanim

Uygulama açildiginda simülasyon otomatik olarak baslar. Uydu, Dünya'nin 2.000 km üzerinde çembersel bir yörüngede stabil sekilde hareket eder.

### Klavye Kontrolleri

| Tus | Etki |
|---|---|
| `Yukari Yön Tusu` | Ileri itis — uyduyu hizlandirir ve yörüngeyi büyütür |
| `Asagi Yön Tusu` | Retrograde fren — uyduyu yavaslatar ve yörüngeyi küçültür |
| `Sol Yön Tusu` | Radial In — uyduyu Dünya merkezine dogru iter |

### Senaryo Önerisi

Asagi yön tusuna art arda basarak uyduyu yavaslatin. Hiz, kritik esik degerin altina düstügünde uydu atmosfere girer ve Dünya yüzeyine çarpar. Bu manevraya gerçek uzaycilikta "deorbit yakmasi" denir.

---

## Fizik Modeli

### Kullanilan Sabitler

| Sabit | Deger |
|---|---|
| Evrensel Yerçekimi Sabiti (G) | 6.674 × 10⁻¹¹ m³ kg⁻¹ s⁻² |
| Dünya Kütlesi (M) | 5.972 × 10²⁴ kg |
| Dünya Yarıçapı (R) | 6.371.000 m |

### Çembersel Yörünge Hizi

Baslangiçta uyduya atanan hiz, çembersel yörünge kosuluyla hesaplanir:

```
v = sqrt(G * M / r)
```

Burada `r`, Dünya merkezinden uyduya olan mesafedir.

### Yerçekimi Ivmesi

Her fizik adiminda uygulanacak ivme sunun gibi hesaplanir:

```
a = -(G * M / r³) * r_vektoru
```

### Euler-Cromer Integrasyonu

Konum ve hiz her adimda su sirada güncellenir:

```
v(t+dt) = v(t) + a(t) * dt
r(t+dt) = r(t) + v(t+dt) * dt
```

Standart Euler yönteminin aksine, güncellenmiş hiz değeri konum güncellemesinde kullanılır. Bu yaklaşım orbital mekanik simülasyonlarında enerji korunumunu daha iyi saglar.

### Kaçis Hizi Kontrolü

Her adimda uyduya ait toplam hiz, o andaki kaçis hizi değeriyle karsilastirilir:

```
v_escape = sqrt(2 * G * M / r)
```

Toplam hiz bu degerin üzerine çikarsa uydu yörüngeden çikip uzaya dalar.

---

## Proje Yapisi

```
python-space-satellite-sim/
└── main.py          # Tüm simülasyon kodu tek dosyada
```

---

## Gelistirme Fikirleri

- Birden fazla uydu destegi ve uydu arasi mesafe hesabi
- Hohmann transfer yörüngesi manEvralari için önceden tanimlanmis sekanslar
- Atmosferik sürükleme kuvveti modeli (LEO için)
- Gerçek TLE (Two-Line Element) verisi ile uydu konumlama
- Simülasyon hizini kullanici arayüzünden ayarlama

---

## Lisans

Bu proje MIT Lisansi altinda dagitilmaktadir. Detaylar için `LICENSE` dosyasina bakiniz.
