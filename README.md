# OSM Analyzer Plugin for QGIS

🌍 **English** | [🇹🇷 Türkçe](#osm-çevre-analizi-eklentisi-qgis)

**OSM Analyzer Plugin** is a lightweight, easy-to-use QGIS plugin that dynamically extracts and categorizes real-time OpenStreetMap (OSM) data within a specified radius around a coordinate. 

## Features
- 📍 **Custom Coordinates:** Set any specific Longitude (X) and Latitude (Y).
- ⭕ **Dynamic Buffer:** Define an analysis radius (in meters) to create a search buffer.
- 🏢 **Building Extraction:** Counts commercial buildings, workplaces, offices, and residential houses.
- 🚇 **Transport Check:** Identifies nearby metro, train, and light rail stations.
- 🌳 **Detailed Social Amenities:** Breaks down amenities into Education, Healthcare, Food & Drink, Places of Worship, Financial, Public Services, Entertainment, and Parks.
- 🪑 **Urban Furniture Separation:** Excludes minor elements (like benches, trash cans) from main amenities and groups them as "Urban Furniture".
- 🔍 **Unclassified Items List:** Dynamically lists the top unclassified amenities to provide total transparency on the data found.

## Installation
1. Download or clone this repository.
2. Copy the `OsmAnalyzerPlugin` folder to your QGIS plugins directory:
   - **Windows:** `%APPDATA%\QGIS\QGIS3\profiles\default\python\plugins\`
   - **Linux:** `~/.local/share/QGIS/QGIS3/profiles/default/python/plugins/`
   - **Mac:** `~/Library/Application Support/QGIS/QGIS3/profiles/default/python/plugins/`
3. Restart QGIS.
4. Go to **Plugins > Manage and Install Plugins**, find **OSM Neighborhood Analysis**, and enable it.

## Usage
Click the **OSM Neighborhood Analysis** icon in your toolbar. Enter your desired X/Y coordinates and the radius in meters, then click **Analyze**. The plugin will instantly draw the buffer on your QGIS canvas and display the detailed statistics.

---

# OSM Çevre Analizi Eklentisi (QGIS)

**OSM Çevre Analizi**, QGIS üzerinde belirlediğiniz bir koordinatın etrafındaki belirli bir yarıçapta yer alan OpenStreetMap (OSM) verilerini anlık olarak çeken ve kategorize eden pratik bir eklentidir.

## Özellikler
- 📍 **Özel Koordinat Girişi:** İstediğiniz Boylam (X) ve Enlem (Y) değerini girebilirsiniz.
- ⭕ **Dinamik Çember (Buffer):** Metre cinsinden bir yarıçap belirleyerek arama alanınızı oluşturabilirsiniz.
- 🏢 **Bina Analizi:** Ticari binaları, iş yerlerini, ofisleri ve konut sayısını otomatik tespit eder.
- 🚇 **Ulaşım Kontrolü:** Yakındaki metro, tren ve hafif raylı sistem istasyonlarını sayar.
- 🌳 **Detaylı Sosyal Donatılar:** Olanakları Eğitim, Sağlık, Yeme-İçme, İbadethane, Finans, Kamu Hizmetleri, Eğlence ve Parklar olarak sınıflandırır.
- 🪑 **Kent Mobilyaları Ayrımı:** Banklar, çöp kutuları gibi küçük kentsel donatıları ana analizden ayırarak kendi kategorisinde listeler.
- 🔍 **Sınıflandırılmamış Öğe Listesi:** Hangi kategoriye girmediği anlaşılamayan veya çok spesifik olan öğeleri (örneğin; telefon kulübesi, barınak) sayısıyla birlikte listeler.

## Kurulum
1. Bu projeyi indirin veya klonlayın.
2. `OsmAnalyzerPlugin` klasörünü QGIS eklentiler dizininize kopyalayın:
   - **Windows:** `%APPDATA%\QGIS\QGIS3\profiles\default\python\plugins\`
3. QGIS'i yeniden başlatın.
4. **Eklentiler > Eklentileri Yönet ve Kur** menüsüne gidin, **OSM Neighborhood Analysis** eklentisini bulup etkinleştirin.

## Kullanım
Üst menüdeki veya araç çubuğundaki **OSM Neighborhood Analysis** ikonuna tıklayın. Açılan pencerede X/Y koordinatlarını ve yarıçapı metre cinsinden girip **Analyze (Analiz Et)** butonuna basın. Eklenti QGIS ekranında analiz alanınızı çizecek ve detaylı istatistikleri sunacaktır.
