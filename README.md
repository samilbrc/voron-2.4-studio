# Voron 2.4 Studio

Voron 2.4'ünü parçaları basmadan önce tarayıcıda gör: ölçüsünü gir, kabinini kapat, kafasını seç, renklerini dene. CAD programı, kurulum ve güçlü bir bilgisayar gerekmez.

![Voron 2.4 Studio](docs/ekran.png)

*In short: a browser preview of the Voron 2.4 3D printer. Set the build volume, enclosure, toolhead, base extrusion, display position and skirt, then try colours part by part. No CAD software needed. The interface is in Turkish.*

## Açmak

- **İnternetten:** depoda GitHub Pages açıksa `https://samilbrc.github.io/voron-2.4-studio/`
- **Bilgisayarından:** `index.html` dosyasını indirip çift tıkla. Tek dosyadır, internetsiz de çalışır.

Güncel bir Chrome, Edge, Firefox ya da Safari yeterlidir. Seçimlerin yalnızca kendi tarayıcında saklanır.

## Neler yapabilirsin?

| | |
|---|---|
| **Ölçü** | X, Y ve Z'yi ayrı ayrı gir. Baskı alanını ya da gövdenin dış ölçüsünü yazabilirsin, diğeri ve tabla kendiliğinden değişir. |
| **Kabin** | Şeffaf ön kapılar, yan ve üst paneller ile siyah arka paneli tak ya da çıkar. |
| **Taban profili** | En alttaki dört profil 20 × 20 ya da 40 × 20 olabilir. |
| **Kafa** | Stealthburner ya da Afterburner |
| **Ekran** | Sol, orta ya da sağ |
| **Alt etek** | Izgaralı eteği göster ya da gizle |
| **Renk** | Ana rengi ve vurgu rengini seç. **Kapsamı seç** düğmesine basıp parçalara tıklayarak hangi parçanın hangi renge ait olduğunu belirle. Tek bir parçaya özel renk de verebilirsin. Camın arkasındaki parçalara da tıklanır. |
| **Profiller** | Gümüş ya da siyah profil seç. Profil kanallarını renkli şeritle kapatıp şeridin rengini değiştirebilirsin. |

## Ölçüler nasıl hesaplanıyor?

[Resmi Voron 2.4 yapılandırıcısının](https://vorondesign.com/voron2.4) formülü kullanılır:

- Gövde genişliği ve derinliği = baskı alanı + 160 mm
- Gövde yüksekliği = baskı yüksekliği + 200 mm (40 × 20 tabanda + 220 mm)

Standart ölçü 250 × 250 × 230 mm baskı alanı ve 410 × 410 × 430 mm gövdedir. Resmi 300'lük sürüm için 300 × 300 × 280, 350'lik için 350 × 350 × 330 yaz.

## Bilmen gerekenler

Bu bir **ön izlemedir**, üretim çizimi değildir. Parça ya da panel kesmeden ve baskıya başlamadan önce resmi dosyalara bak.

- Resmi CAD montajı (2.4r2) 250'liktir. Diğer ölçülerde profiller, raylar, paneller, kayışlar ve tabla uzatılır, kalan parçalar yerine kaydırılır. Sonuç bütünüyle 300 ve 350 montajlarıyla karşılaştırılmadı.
- Voron 2.4'te tabla sabittir, köprü inip çıkar. Köprü burada CAD'deki gibi tablanın hemen üstünde durur.
- Etekteki petekler ölçüye göre çoğaltılır.
- 250 mm'den dar ya da kısa gövdede alttaki güç kaynağı motorlara ve profillere girer. Sayfa bunu uyarı olarak gösterir.
- 40 × 20 taban resmi Voron 2.4 tasarımında yoktur. Ekranın sol ve sağ konumu da öyledir: ekran köşedeki Z motoruna kadar kayar, yanındaki etek parçalarını buna göre kendin uyarlaman gerekir.
- 2.4r2'nin CAD dosyasında yalnızca Stealthburner vardır. Afterburner, X arabasındaki vida yerlerine göre yerleştirildi, gerçek yazıcıda denenmedi.
- CAD'deki seçeneklerden Octopus anakart, filtreli elektrik girişi, 9 mm Z kayışı, 3 delikli kablo zinciri ve mikro anahtarlı XY yuvası gösterilir.
- Filament borusunun yolu temsilidir, boyunu buradan ölçme. Kablolar çizilmez.
- Kanal şeritleri 6 mm'lik kanallara göre bu proje için çizildi, bütün 20 × 20 profillerin dört yüzünde de gösterilir. Gerçekte bağlantı parçalarının, vidaların ve kabloların geldiği yerlerde kesmen gerekir.

## Geliştirmek

`index.html`, `src/` ve `data/` klasörlerinden üretilir. Değişiklikten sonra (Node.js 20+):

```
npm install
npm run build
```

<details>
<summary>Modeli CAD dosyalarından yeniden üretmek</summary>

[uv](https://docs.astral.sh/uv/) gerekir. Voron-2 deposundaki `CAD/Voron_2.4r2_Assembly_STEP.zip` arşivini aç, STEP dosyalarını `sources/` içine koy. `work` klasörünü oluştur.

```
uv run --no-project --python 3.12 --with "cadquery-ocp<7.9" --with numpy python tools/extract.py sources/Voron_2.4r2_Assembly.step work/v24.pkl 0.15 0.45
uv run --no-project --python 3.12 --with "cadquery-ocp<7.9" --with numpy python tools/extract.py sources/Afterburner_Assembly.step work/ab.pkl 0.15 0.45
uv run --no-project --python 3.12 --with "cadquery-ocp<7.9" --with numpy python tools/extract.py sources/Stealthburner_CW2_Assembly.step work/sb.pkl 0.15 0.45
uv run --no-project --python 3.12 --with numpy --with manifold3d python tools/skirt.py work
uv run --no-project --python 3.12 --with numpy --with fast-simplification python tools/pack.py work data
npm run build
```

Bir parçanın ölçüyle nasıl hareket ettiği `tools/pack.py` içindeki `rule` fonksiyonunda tanımlıdır.

</details>

## Kaynaklar ve lisans

3B modeller VORON Design'ın GPL-3.0 lisanslı depolarından alınıp tarayıcı için sadeleştirildi:
[Voron-2](https://github.com/VoronDesign/Voron-2),
[Voron-Stealthburner](https://github.com/VoronDesign/Voron-Stealthburner),
[Voron-Afterburner](https://github.com/VoronDesign/Voron-Afterburner).
Görüntüleyici [three.js](https://threejs.org) (MIT) kullanır.

Bu proje de [GPL-3.0](LICENSE) ile lisanslıdır. VORON Design'ın resmi bir projesi değildir ve onlarla bağlantısı yoktur.
