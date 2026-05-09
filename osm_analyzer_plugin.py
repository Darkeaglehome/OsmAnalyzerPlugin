import os
import json
import urllib.request
import urllib.parse
from qgis.PyQt.QtWidgets import QAction, QDialog, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit, QPushButton, QTextEdit, QMessageBox
from qgis.PyQt.QtGui import QIcon
from qgis.PyQt.QtCore import Qt
from qgis.core import (QgsProject, QgsVectorLayer, QgsFeature, 
                       QgsGeometry, QgsPointXY, QgsCoordinateReferenceSystem, 
                       QgsCoordinateTransform, QgsFillSymbol, QgsSingleSymbolRenderer)

class OsmAnalyzerDialog(QDialog):
    def __init__(self, parent=None):
        super(OsmAnalyzerDialog, self).__init__(parent)
        self.setWindowTitle("OSM Neighborhood Analysis")
        self.resize(450, 600)
        
        # Açık mavi modern arayüz stili
        self.setStyleSheet("""
            QDialog {
                background-color: #e1f5fe;
            }
            QLabel {
                color: #01579b;
                font-weight: bold;
                font-size: 12px;
            }
            QLineEdit {
                background-color: #ffffff;
                border: 1px solid #81d4fa;
                border-radius: 4px;
                padding: 4px;
                color: #01579b;
            }
            QPushButton {
                background-color: #0288d1;
                color: white;
                font-weight: bold;
                border-radius: 4px;
                padding: 8px;
            }
            QPushButton:hover {
                background-color: #0277bd;
            }
            QTextEdit {
                background-color: #ffffff;
                border: 1px solid #81d4fa;
                border-radius: 4px;
                color: #000000;
                font-size: 12px;
            }
        """)
        
        layout = QVBoxLayout()
        
        # X Coordinate (Longitude)
        layout_x = QHBoxLayout()
        lbl_x = QLabel("X Coordinate (Longitude):")
        self.edit_x = QLineEdit("28.9784")
        layout_x.addWidget(lbl_x)
        layout_x.addWidget(self.edit_x)
        layout.addLayout(layout_x)
        
        # Y Coordinate (Latitude)
        layout_y = QHBoxLayout()
        lbl_y = QLabel("Y Coordinate (Latitude):")
        self.edit_y = QLineEdit("41.0082")
        layout_y.addWidget(lbl_y)
        layout_y.addWidget(self.edit_y)
        layout.addLayout(layout_y)
        
        # Radius (Meters)
        layout_r = QHBoxLayout()
        lbl_r = QLabel("Radius (Meters):")
        self.edit_r = QLineEdit("500")
        layout_r.addWidget(lbl_r)
        layout_r.addWidget(self.edit_r)
        layout.addLayout(layout_r)
        
        # Buttons
        self.btn_analyze = QPushButton("Analyze")
        self.btn_analyze.clicked.connect(self.run_analysis)
        layout.addWidget(self.btn_analyze)
        
        # Sonuç Alanı
        self.text_result = QTextEdit()
        self.text_result.setReadOnly(True)
        layout.addWidget(self.text_result)
        
        self.setLayout(layout)
        
    def run_analysis(self):
        try:
            x = float(self.edit_x.text().replace(',', '.'))
            y = float(self.edit_y.text().replace(',', '.'))
            radius = float(self.edit_r.text().replace(',', '.'))
        except ValueError:
            QMessageBox.warning(self, "Error", "Please enter valid numerical values.")
            return
            
        self.text_result.setText("Downloading and analyzing data...\nThis might take a few seconds depending on your internet connection.")
        self.text_result.repaint()
        
        # QGIS üzerinde noktayı ve çemberi çiz
        self.create_buffer_layer(x, y, radius)
        
        # Overpass API Sorgusu
        overpass_url = "http://overpass-api.de/api/interpreter"
        overpass_query = f"""
        [out:json][timeout:25];
        (
          node(around:{radius}, {y}, {x})["building"];
          way(around:{radius}, {y}, {x})["building"];
          node(around:{radius}, {y}, {x})["shop"];
          way(around:{radius}, {y}, {x})["shop"];
          node(around:{radius}, {y}, {x})["office"];
          way(around:{radius}, {y}, {x})["office"];
          node(around:{radius}, {y}, {x})["railway"="station"];
          node(around:{radius}, {y}, {x})["station"="subway"];
          node(around:{radius}, {y}, {x})["amenity"];
          way(around:{radius}, {y}, {x})["amenity"];
          node(around:{radius}, {y}, {x})["leisure"];
          way(around:{radius}, {y}, {x})["leisure"];
        );
        out center;
        """
        
        try:
            data = urllib.parse.urlencode({'data': overpass_query}).encode('utf-8')
            headers = {
                'User-Agent': 'QGISOsmAnalyzerPlugin/1.0',
                'Accept': '*/*'
            }
            req = urllib.request.Request(overpass_url, data=data, headers=headers)
            with urllib.request.urlopen(req) as response:
                result = json.loads(response.read().decode('utf-8'))
                
            self.parse_results(result)
            
        except Exception as e:
            self.text_result.setText(f"An error occurred: {str(e)}\n\nPlease check your internet connection or the Overpass API might be busy.")
            
    def create_buffer_layer(self, x, y, radius):
        crs_4326 = QgsCoordinateReferenceSystem("EPSG:4326")
        crs_3857 = QgsCoordinateReferenceSystem("EPSG:3857")
        
        transform_forward = QgsCoordinateTransform(crs_4326, crs_3857, QgsProject.instance())
        transform_backward = QgsCoordinateTransform(crs_3857, crs_4326, QgsProject.instance())
        
        point = QgsPointXY(x, y)
        point_3857 = transform_forward.transform(point)
        
        geom = QgsGeometry.fromPointXY(point_3857)
        buffer_geom_3857 = geom.buffer(radius, 25)
        
        buffer_geom_4326 = buffer_geom_3857
        buffer_geom_4326.transform(transform_backward)
        
        vl = QgsVectorLayer("Polygon?crs=EPSG:4326", f"Analysis Buffer (R={radius}m)", "memory")
        
        # Style settings for transparent fill and blue outline
        symbol = QgsFillSymbol.createSimple({'color': 'transparent', 'outline_color': 'blue', 'outline_width': '0.6'})
        vl.setRenderer(QgsSingleSymbolRenderer(symbol))
        
        pr = vl.dataProvider()
        feat = QgsFeature()
        feat.setGeometry(buffer_geom_4326)
        pr.addFeatures([feat])
        vl.updateExtents()
        
        vl_pt = QgsVectorLayer("Point?crs=EPSG:4326", "Center Point", "memory")
        pr_pt = vl_pt.dataProvider()
        feat_pt = QgsFeature()
        feat_pt.setGeometry(QgsGeometry.fromPointXY(point))
        pr_pt.addFeatures([feat_pt])
        vl_pt.updateExtents()
        
        QgsProject.instance().addMapLayer(vl)
        QgsProject.instance().addMapLayer(vl_pt)
        
    def parse_results(self, result):
        houses = 0
        workplaces = 0
        metro_stations = 0
        
        # Detailed Social Amenities
        education = 0
        health = 0
        food_drink = 0
        worship = 0
        parks = 0
        financial = 0
        public_services = 0
        vehicle_parking = 0
        entertainment = 0
        urban_furniture = 0
        other_amenities = 0
        other_amenities_list = {}
        
        for element in result.get('elements', []):
            tags = element.get('tags', {})
            
            if 'building' in tags:
                b_type = tags['building']
                if b_type in ['commercial', 'office', 'retail']:
                    workplaces += 1
                else:
                    houses += 1
                    
            if 'shop' in tags or 'office' in tags:
                workplaces += 1
                
            if tags.get('railway') == 'station' or tags.get('station') in ['subway', 'light_rail']:
                metro_stations += 1
                
            if 'amenity' in tags:
                a_type = tags['amenity']
                if a_type in ['school', 'university', 'college', 'kindergarten', 'library']:
                    education += 1
                elif a_type in ['hospital', 'clinic', 'doctors', 'pharmacy', 'dentist']:
                    health += 1
                elif a_type in ['cafe', 'restaurant', 'fast_food', 'bar', 'pub']:
                    food_drink += 1
                elif a_type in ['place_of_worship']:
                    worship += 1
                elif a_type in ['bank', 'atm', 'bureau_de_change']:
                    financial += 1
                elif a_type in ['post_office', 'police', 'fire_station', 'townhall', 'courthouse']:
                    public_services += 1
                elif a_type in ['parking', 'fuel', 'car_wash', 'charging_station', 'taxi']:
                    vehicle_parking += 1
                elif a_type in ['cinema', 'theatre', 'arts_centre', 'nightclub', 'casino']:
                    entertainment += 1
                elif a_type in ['bench', 'waste_basket', 'bicycle_parking', 'toilets', 'drinking_water', 'shelter', 'telephone', 'recycling', 'vending_machine', 'post_box', 'fountain']:
                    urban_furniture += 1
                else:
                    other_amenities += 1
                    other_amenities_list[a_type] = other_amenities_list.get(a_type, 0) + 1
                    
            if 'leisure' in tags:
                l_type = tags['leisure']
                if l_type in ['park', 'playground', 'garden', 'pitch', 'sports_centre']:
                    parks += 1

        other_details = ""
        if other_amenities_list:
            sorted_others = sorted(other_amenities_list.items(), key=lambda x: x[1], reverse=True)
            top_others = [f"{k.replace('_', ' ')} ({v})" for k, v in sorted_others[:6]]
            other_details = f"\n   -> Unclassified items: {', '.join(top_others)}"

        summary = (
            f"--- Basic Analysis Results ---\n"
            f"🏡 Total Buildings/Houses: {houses}\n"
            f"🏢 Workplaces/Shops/Offices: {workplaces}\n"
            f"🚇 Metro/Train Stations: {metro_stations}\n\n"
            f"--- Social Amenities Details ---\n"
            f"🎓 Educational Facilities: {education}\n"
            f"🏥 Healthcare Facilities: {health}\n"
            f"☕ Food & Drink (Cafes/Restaurants): {food_drink}\n"
            f"🕌 Places of Worship: {worship}\n"
            f"🌳 Parks and Green Areas: {parks}\n"
            f"💰 Financial (Banks/ATMs): {financial}\n"
            f"🚓 Public Services (Police/Post etc.): {public_services}\n"
            f"🚗 Vehicle & Parking: {vehicle_parking}\n"
            f"🎭 Entertainment & Arts: {entertainment}\n"
            f"🪑 Urban Furniture (Benches/Trash etc.): {urban_furniture}\n"
            f"📌 Other Social Amenities: {other_amenities}{other_details}\n\n"
            f"Note: This data is fetched live from the OpenStreetMap (OSM) database."
        )
        self.text_result.setText(summary)

class OsmAnalyzerPlugin:
    def __init__(self, iface):
        self.iface = iface
        self.plugin_dir = os.path.dirname(__file__)
        self.actions = []
        self.menu = '&OSM Neighborhood Analysis'

    def initGui(self):
        icon_path = os.path.join(self.plugin_dir, 'icon.png')
        self.action = QAction(QIcon(icon_path), "Start Analysis", self.iface.mainWindow())
        self.action.triggered.connect(self.run)
        
        self.iface.addToolBarIcon(self.action)
        self.iface.addPluginToMenu(self.menu, self.action)
        self.actions.append(self.action)

    def unload(self):
        for action in self.actions:
            self.iface.removePluginMenu(self.menu, action)
            self.iface.removeToolBarIcon(action)
            
    def run(self):
        self.dialog = OsmAnalyzerDialog(self.iface.mainWindow())
        self.dialog.show()
