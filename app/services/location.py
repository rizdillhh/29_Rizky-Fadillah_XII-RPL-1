import csv
import os
import math
import requests
import json
from typing import Dict, List, Optional, Tuple
from flask import current_app


class LocationService:
    def __init__(self):
        self.csv_path = os.path.join(os.path.dirname(__file__), '..', 'kodewilayah.csv')
        self.locations_cache = {}
        self.admin_hierarchy = {}  # Store all administrative levels
        self._load_locations()
    
    def _load_locations(self):
        """Load all administrative codes from CSV file"""
        if not os.path.exists(self.csv_path):
            current_app.logger.warning(f"kodewilayah.csv not found at {self.csv_path}")
            return
        
        try:
            with open(self.csv_path, 'r', encoding='utf-8') as file:
                reader = csv.reader(file)
                for row in reader:
                    if len(row) >= 2:
                        code = row[0].strip()
                        name = row[1].strip()
                        
                        self.admin_hierarchy[code] = name
                        
                        if self._is_adm4_code(code):
                            self.locations_cache[code] = name
                            
        except Exception as e:
            current_app.logger.error(f"Error loading kodewilayah.csv: {e}")
    
    def _is_adm4_code(self, code: str) -> bool:
        """Check if code is a 4-level administrative code (adm4)"""
        parts = code.split('.')
        return len(parts) == 4 and all(part.isdigit() for part in parts)
    
    def get_all_adm4_codes(self) -> Dict[str, str]:
        """Get all available adm4 codes and their names"""
        return self.locations_cache.copy()
    
    def search_locations_autocomplete(self, query: str, limit: int = 20) -> List[Dict[str, str]]:
        query = query.lower().strip()
        print(f"LocationService: Searching for query '{query}' with limit {limit}")
        
        if len(query) < 3:
            print("LocationService: Query too short, returning empty results")
            return []
        
        results = []
        seen_locations = set()
        
        adm4_results = self._search_adm4_locations(query, limit)
        print(f"LocationService: Found {len(adm4_results)} ADM4 results")
        
        if len(adm4_results) < limit:
            matching_adm3_or_adm2 = self._find_matching_admin_levels(query)
            if matching_adm3_or_adm2:
                print(f"LocationService: Found matching admin levels: {matching_adm3_or_adm2}")
                for admin_code, admin_name, admin_level in matching_adm3_or_adm2:
                    if admin_level == 'adm3':
                        kelurahan_in_kecamatan = self._get_all_kelurahan_in_kecamatan(admin_code, limit - len(results))
                        for kelurahan in kelurahan_in_kecamatan:
                            display_text = f"{kelurahan['name']}, {kelurahan['district']} ({kelurahan['city']}, {kelurahan['province']})"
                            if display_text not in seen_locations:
                                seen_locations.add(display_text)
                                results.append(kelurahan)
                                if len(results) >= limit:
                                    break
                    elif admin_level == 'adm2':
                        kelurahan_in_kota = self._get_all_kelurahan_in_kota(admin_code, limit - len(results))
                        for kelurahan in kelurahan_in_kota:
                            display_text = f"{kelurahan['name']}, {kelurahan['district']} ({kelurahan['city']}, {kelurahan['province']})"
                            if display_text not in seen_locations:
                                seen_locations.add(display_text)
                                results.append(kelurahan)
                                if len(results) >= limit:
                                    break
        
        for result in adm4_results:
            display_text = result.get('display', '')
            if display_text and display_text not in seen_locations:
                seen_locations.add(display_text)
                results.append(result)
                if len(results) >= limit:
                    break
        
        results.sort(key=lambda x: (
            0 if query in x['name'].lower() else 1,  # Village name matches first
            0 if query in x.get('district', '').lower() else 2,  # District matches second
            0 if query in x.get('city', '').lower() else 3,  # City matches third
            0 if query in x.get('province', '').lower() else 4,  # Province matches last
            x['name'].lower()  # Alphabetical order
        ))
        
        print(f"LocationService: Returning {len(results)} total results")
        return results[:limit]
    
    def _search_adm4_locations(self, query: str, limit: int) -> List[Dict[str, str]]:
        """Search specifically in ADM4 (kelurahan/desa) locations"""
        results = []
        seen_locations = set()
        
        for code, name in self.locations_cache.items():
            admin_hierarchy = self._get_admin_hierarchy(code)
            if not admin_hierarchy:
                continue
            
            search_text_parts = [
                admin_hierarchy['village'].lower(),
                admin_hierarchy['district'].lower(),
                admin_hierarchy['city'].lower(),
                admin_hierarchy['province'].lower()
            ]
            
            query_words = query.split()
            matches_all_words = all(any(word in part for part in search_text_parts) for word in query_words)
            
            if matches_all_words:
                display_text = f"{admin_hierarchy['village']}, {admin_hierarchy['district']} ({admin_hierarchy['city']}, {admin_hierarchy['province']})"
                
                if display_text not in seen_locations:
                    seen_locations.add(display_text)
                    results.append({
                        'code': code,
                        'name': admin_hierarchy['village'],
                        'district': admin_hierarchy['district'],
                        'city': admin_hierarchy['city'],
                        'province': admin_hierarchy['province'],
                        'display': display_text,
                        'full_name': f"{admin_hierarchy['village']}, {admin_hierarchy['district']}, {admin_hierarchy['city']}, {admin_hierarchy['province']}",
                        'level': 'adm4'
                    })
                    
                    if len(results) >= limit:
                        break
        
        results.sort(key=lambda x: (
            0 if query in x['name'].lower() else 1,  # Village name matches first
            0 if query in x['district'].lower() else 1,  # District matches second
            0 if query in x['city'].lower() else 1,  # City matches third
            0 if query in x['province'].lower() else 1,  # Province matches last
            x['name'].lower()  # Alphabetical order
        ))
        
        return results
    
    def _find_matching_admin_levels(self, query: str) -> List[Tuple[str, str, str]]:
        """Find matching ADM3 (kecamatan) or ADM2 (kota/kabupaten) codes for the query"""
        matches = []
        
        for code, name in self.admin_hierarchy.items():
            if query in name.lower():
                parts = code.split('.')
                
                if len(parts) == 3:  # ADM3 - Kecamatan
                    matches.append((code, name, 'adm3'))
                elif len(parts) == 2:  # ADM2 - Kota/Kabupaten
                    matches.append((code, name, 'adm2'))
        
        return matches
    
    def _get_all_kelurahan_in_kecamatan(self, kecamatan_code: str, limit: int = 20) -> List[Dict[str, str]]:
        """Get all kelurahan (ADM4) in a specific kecamatan (ADM3)"""
        results = []
        kecamatan_parts = kecamatan_code.split('.')
        
        if len(kecamatan_parts) != 3:
            return results
        
        for code, name in self.locations_cache.items():
            if code.startswith(kecamatan_code + '.'):
                admin_hierarchy = self._get_admin_hierarchy(code)
                if admin_hierarchy:
                    display_text = f"{admin_hierarchy['village']}, {admin_hierarchy['district']} ({admin_hierarchy['city']}, {admin_hierarchy['province']})"
                    results.append({
                        'code': code,
                        'name': admin_hierarchy['village'],
                        'village': admin_hierarchy['village'],
                        'district': admin_hierarchy['district'],
                        'city': admin_hierarchy['city'],
                        'province': admin_hierarchy['province'],
                        'display': display_text,
                        'full_name': f"{admin_hierarchy['village']}, {admin_hierarchy['district']}, {admin_hierarchy['city']}, {admin_hierarchy['province']}",
                        'level': 'adm4'
                    })
                    if len(results) >= limit:
                        break
        
        return results
    
    def _get_all_kelurahan_in_kota(self, kota_code: str, limit: int = 20) -> List[Dict[str, str]]:
        """Get all kelurahan (ADM4) in a specific kota/kabupaten (ADM2)"""
        results = []
        kota_parts = kota_code.split('.')
        
        if len(kota_parts) != 2:
            return results
        
        for code, name in self.locations_cache.items():
            if code.startswith(kota_code + '.'):
                admin_hierarchy = self._get_admin_hierarchy(code)
                if admin_hierarchy:
                    display_text = f"{admin_hierarchy['village']}, {admin_hierarchy['district']} ({admin_hierarchy['city']}, {admin_hierarchy['province']})"
                    results.append({
                        'code': code,
                        'name': admin_hierarchy['village'],
                        'village': admin_hierarchy['village'],
                        'district': admin_hierarchy['district'],
                        'city': admin_hierarchy['city'],
                        'province': admin_hierarchy['province'],
                        'display': display_text,
                        'full_name': f"{admin_hierarchy['village']}, {admin_hierarchy['district']}, {admin_hierarchy['city']}, {admin_hierarchy['province']}",
                        'level': 'adm4'
                    })
                    if len(results) >= limit:
                        break
        
        return results

    def _get_admin_hierarchy(self, code: str) -> Optional[Dict[str, str]]:
        """Get complete administrative hierarchy for a given ADM4 code"""
        parts = code.split('.')
        if len(parts) != 4:
            return None
        
        province_code = parts[0]
        city_code = f"{parts[0]}.{parts[1]}"
        district_code = f"{parts[0]}.{parts[1]}.{parts[2]}"
        village_code = code
        
        province_name = self.admin_hierarchy.get(province_code, 'Provinsi Tidak Diketahui')
        city_name = self.admin_hierarchy.get(city_code, 'Kota/Kabupaten Tidak Diketahui')
        district_name = self.admin_hierarchy.get(district_code, 'Kecamatan Tidak Diketahui')
        village_name = self.admin_hierarchy.get(village_code, 'Kelurahan/Desa Tidak Diketahui')
        
        return {
            'province': province_name,
            'city': city_name,
            'district': district_name,
            'village': village_name
        }

    def search_locations(self, query: str, limit: int = 20) -> List[Dict[str, str]]:
        """Search for locations by name"""
        query = query.lower().strip()
        if not query:
            return []
        
        results = []
        for code, name in self.locations_cache.items():
            if query in name.lower():
                results.append({
                    'code': code,
                    'name': name,
                    'display': f"{name} ({code})"
                })
                if len(results) >= limit:
                    break
        
        return results
    
    def get_location_by_code(self, code: str) -> Optional[str]:
        """Get location name by adm4 code"""
        return self.locations_cache.get(code)
    
    def get_code_by_name(self, name: str) -> Optional[str]:
        """Get adm4 code by location name (exact match)"""
        name = name.strip()
        for code, location_name in self.locations_cache.items():
            if location_name.lower() == name.lower():
                return code
        return None
    
    def reverse_geocode_osm(self, lat: float, lon: float) -> Optional[Dict]:
        """Reverse geocoding menggunakan Nominatim OSM"""
        try:
            url = f"https://nominatim.openstreetmap.org/reverse"
            params = {
                'lat': lat,
                'lon': lon,
                'format': 'json',
                'addressdetails': 1,
                'accept-language': 'id,en',
                'zoom': 18  # Level detail yang tinggi untuk mendapatkan kelurahan/desa
            }
            
            headers = {
                'User-Agent': 'CuacaJurnal/1.0 (Weather App)'
            }
            
            response = requests.get(url, params=params, headers=headers, timeout=10)
            response.raise_for_status()
            
            data = response.json()
            
            if data and 'address' in data:
                address = data['address']
                
                location_info = {
                    'display_name': data.get('display_name', ''),
                    'suburb': address.get('suburb', ''),  # Kelurahan/Desa
                    'city_district': address.get('city_district', ''),  # Kecamatan
                    'city': address.get('city', ''),  # Kota/Kabupaten
                    'state': address.get('state', ''),  # Provinsi
                    'country': address.get('country', ''),
                    'postcode': address.get('postcode', ''),
                    'road': address.get('road', ''),  # Nama jalan
                    'house_number': address.get('house_number', ''),
                    'neighbourhood': address.get('neighbourhood', ''),
                    'quarter': address.get('quarter', ''),
                    'hamlet': address.get('hamlet', ''),
                    'village': address.get('village', ''),
                    'town': address.get('town', ''),
                    'municipality': address.get('municipality', ''),
                    'county': address.get('county', ''),
                    'region': address.get('region', ''),
                    'country_code': address.get('country_code', '')
                }
                
                return location_info
                
        except Exception as e:
            print(f"Error in reverse geocoding: {str(e)}")
            return None
        
        return None
    
    def find_nearest_location(self, lat: float, lon: float) -> Optional[str]:
        """Find nearest location by GPS coordinates using OSM reverse geocoding"""
        try:
            location_info = self.reverse_geocode_osm(lat, lon)
            
            if location_info:
                location_name = self._extract_location_name(location_info)
                
                if location_name:
                    matching_code = self._find_location_code_by_name(location_name)
                    if matching_code:
                        return matching_code
                
                city_name = location_info.get('city', '') or location_info.get('town', '')
                if city_name:
                    city_code = self._find_location_code_by_name(city_name)
                    if city_code:
                        return city_code
            
            return "31.71.01.1001"
            
        except Exception as e:
            print(f"Error finding nearest location: {str(e)}")
            return "31.71.01.1001"
    
    def _extract_location_name(self, location_info: Dict) -> Optional[str]:
        """Extract the most specific location name from OSM data"""
        location_fields = [
            'suburb',      # Kelurahan/Desa
            'neighbourhood', # Lingkungan
            'quarter',     # RW
            'hamlet',      # Dusun
            'village',     # Desa
            'city_district', # Kecamatan
            'municipality', # Kabupaten/Kota
            'city',        # Kota
            'town'         # Kota kecil
        ]
        
        for field in location_fields:
            value = location_info.get(field, '').strip()
            if value:
                return value
        
        return None
    
    def search_locations(self, query: str) -> List[Dict]:
        """Search locations by name with detailed information - shows ALL matching locations"""
        if not query or len(query) < 2:
            return []
        
        query_lower = query.lower().strip()
        results = []
        
        for code, name in self.locations_cache.items():
            if query_lower in name.lower():
                parts = code.split('.')
                if len(parts) >= 4:
                    province_code = parts[0]
                    city_code = parts[1] 
                    district_code = parts[2]
                    village_code = parts[3]
                    
                    province_name = self._get_province_name(province_code)
                    
                    city_name = self._get_city_name(province_code, city_code)
                    
                    district_name = self._get_district_name(province_code, city_code, district_code)
                    
                    results.append({
                        'name': name,
                        'code': code,
                        'province': province_name,
                        'city': city_name,
                        'district': district_name,
                        'full_name': f"{name}, {district_name} ({city_name}, {province_name})"
                    })
        
        results.sort(key=lambda x: (
            0 if query_lower == x['name'].lower() else 1,
            x['name'].lower().find(query_lower)
        ))
        
        return results
    
    def get_location_code_by_name(self, name: str) -> Optional[str]:
        """Get location code by exact name match - returns first match"""
        name_lower = name.lower().strip()
        
        for code, location_name in self.locations_cache.items():
            if location_name.lower() == name_lower:
                return code
        
        return None
    
    def get_location_code_by_full_name(self, full_name: str) -> Optional[str]:
        """Get location code by full name (name, district, city, province)"""
        parts = full_name.split(',')
        if parts:
            location_name = parts[0].strip()
            return self.get_location_code_by_name(location_name)
        
        return None
    
    def _get_province_name(self, province_code: str) -> str:
        """Get province name by code"""
        province_names = {
            '31': 'DKI Jakarta',
            '32': 'Jawa Barat',
            '33': 'Jawa Tengah',
            '34': 'DI Yogyakarta',
            '35': 'Jawa Timur',
            '36': 'Banten',
            '51': 'Bali',
            '52': 'Nusa Tenggara Barat',
            '53': 'Nusa Tenggara Timur',
            '61': 'Kalimantan Barat',
            '62': 'Kalimantan Tengah',
            '63': 'Kalimantan Selatan',
            '64': 'Kalimantan Timur',
            '65': 'Kalimantan Utara',
            '71': 'Sulawesi Utara',
            '72': 'Sulawesi Tengah',
            '73': 'Sulawesi Selatan',
            '74': 'Sulawesi Tenggara',
            '75': 'Gorontalo',
            '76': 'Sulawesi Barat',
            '81': 'Maluku',
            '82': 'Maluku Utara',
            '91': 'Papua',
            '92': 'Papua Barat',
            '94': 'Papua Selatan',
            '95': 'Papua Tengah',
            '96': 'Papua Pegunungan',
            '97': 'Papua Barat Daya'
        }
        return province_names.get(province_code, 'Provinsi Tidak Diketahui')
    
    def _get_city_name(self, province_code: str, city_code: str) -> str:
        """Get city name by province and city code - simplified version"""
        search_pattern = f"{province_code}.{city_code}."
        for code, name in self.locations_cache.items():
            if code.startswith(search_pattern):
                return f"Kota/Kabupaten {name.split()[0] if name.split() else 'Tidak Diketahui'}"
        return f"Kota/Kabupaten Tidak Diketahui"
    
    def _get_district_name(self, province_code: str, city_code: str, district_code: str) -> str:
        """Get district name by codes"""
        district_mapping = {
            ('31', '71', '01'): 'Gambir',
            ('31', '71', '02'): 'Sawah Besar',
            ('31', '71', '03'): 'Kemayoran',
            ('31', '71', '04'): 'Senen',
            ('31', '71', '05'): 'Cempaka Putih',
            ('31', '71', '06'): 'Menteng',
            ('31', '71', '07'): 'Tanah Abang',
            ('31', '71', '08'): 'Johar Baru',
            ('32', '73', '01'): 'Coblong',
            ('32', '73', '02'): 'Sumur Bandung',
            ('32', '73', '03'): 'Cicendo',
            ('32', '73', '04'): 'Bandung Wetan',
            ('32', '73', '05'): 'Cibeunying Kidul',
            ('32', '73', '06'): 'Cibeunying Kaler',
            ('32', '73', '07'): 'Sukasari',
            ('32', '73', '08'): 'Sukajadi',
            ('32', '73', '09'): 'Cidadap',
            ('32', '73', '10'): 'Bandung Kulon',
            ('32', '73', '11'): 'Babakan Ciparay',
            ('32', '73', '12'): 'Bojongloa Kaler',
            ('32', '73', '13'): 'Bojongloa Kidul',
            ('32', '73', '14'): 'Astanaanyar',
            ('32', '73', '15'): 'Regol',
            ('32', '73', '16'): 'Lengkong',
            ('32', '73', '17'): 'Bandung Kidul',
            ('32', '73', '18'): 'Buahbatu',
            ('32', '73', '19'): 'Rancasari',
            ('32', '73', '20'): 'Gedebage',
            ('32', '73', '21'): 'Cibiru',
            ('32', '73', '22'): 'Panyileukan',
            ('32', '73', '23'): 'Ujungberung',
            ('32', '73', '24'): 'Cinambo',
            ('32', '73', '25'): 'Arcamanik',
            ('32', '73', '26'): 'Antapani',
            ('32', '73', '27'): 'Mandalajati',
            ('32', '73', '28'): 'Kiaracondong',
            ('32', '73', '29'): 'Batununggal',
            ('32', '73', '30'): 'Sumur Bandung'
        }
        return district_mapping.get((province_code, city_code, district_code), 'Kecamatan Tidak Diketahui')
    
    def get_location_name_by_coordinates(self, lat: float, lon: float) -> Optional[str]:
        """Get location name by GPS coordinates using OSM reverse geocoding"""
        try:
            location_info = self.reverse_geocode_osm(lat, lon)
            
            if location_info:
                location_name = self._extract_location_name(location_info)
                
                if location_name:
                    return location_name
                
                city_name = location_info.get('city', '') or location_info.get('town', '')
                if city_name:
                    return city_name
                
                display_name = location_info.get('display_name', '')
                if display_name:
                    parts = display_name.split(',')
                    if parts:
                        return parts[0].strip()
            
            return "Lokasi Anda"
            
        except Exception as e:
            print(f"Error getting location name: {str(e)}")
            return "Lokasi Anda"
    
    def _get_approximate_coordinates(self, province_code: int, city_code: int) -> tuple:
        """Get approximate coordinates based on province and city codes"""
        province_coords = {
            11: (-3.5, 98.7),   # Aceh
            12: (3.6, 98.7),    # Sumatera Utara
            13: (-0.9, 100.4),  # Sumatera Barat
            14: (-0.5, 101.4),  # Riau
            15: (-1.6, 103.6),  # Jambi
            16: (-2.9, 104.8),  # Sumatera Selatan
            17: (-5.4, 105.3),  # Bengkulu
            18: (-5.4, 105.3),  # Lampung
            19: (-8.7, 115.2),  # Bali
            21: (1.0, 104.0),   # Kepulauan Riau
            31: (-6.2, 106.8),  # DKI Jakarta
            32: (-6.9, 107.6),  # Jawa Barat
            33: (-6.9, 110.4),  # Jawa Tengah
            34: (-7.8, 110.4),  # DI Yogyakarta
            35: (-7.2, 112.7),  # Jawa Timur
            36: (-6.1, 106.2),  # Banten
            51: (-8.7, 115.2),  # Bali
            52: (-8.6, 116.1),  # Nusa Tenggara Barat
            53: (-10.2, 123.6), # Nusa Tenggara Timur
            61: (-0.0, 109.3),  # Kalimantan Barat
            62: (-2.2, 113.9),  # Kalimantan Tengah
            63: (-3.3, 114.6),  # Kalimantan Selatan
            64: (-1.2, 116.9),  # Kalimantan Timur
            65: (2.2, 117.5),   # Kalimantan Utara
            71: (1.5, 124.8),   # Sulawesi Utara
            72: (-0.9, 119.9),  # Sulawesi Tengah
            73: (-5.1, 119.4),  # Sulawesi Selatan
            74: (-3.9, 122.4),  # Sulawesi Tenggara
            75: (0.5, 123.1),   # Gorontalo
            76: (-2.6, 121.4),  # Sulawesi Barat
            81: (-3.7, 128.2),  # Maluku
            82: (0.8, 127.4),   # Maluku Utara
            91: (-2.5, 140.7),  # Papua
            92: (-0.9, 131.3),  # Papua Barat
        }
        
        base_lat, base_lon = province_coords.get(province_code, (-6.2, 106.8))
        
        lat_offset = (city_code % 10) * 0.1
        lon_offset = (city_code % 10) * 0.1
        
        return (base_lat + lat_offset, base_lon + lon_offset)


MAJOR_CITIES = {
    "jakarta": "31.71.01.1001",  # Gambir, Jakarta Pusat
    "bandung": "32.73.01.1001",  # Bandung
    "surabaya": "35.78.01.1001", # Surabaya
    "medan": "12.71.01.1001",    # Medan
    "yogyakarta": "34.71.01.1001", # Yogyakarta
    "semarang": "33.74.01.1001", # Semarang
    "makassar": "73.71.01.1001", # Makassar
    "palembang": "16.71.01.1001", # Palembang
    "denpasar": "51.71.01.1001", # Denpasar
    "manado": "71.71.01.1001",   # Manado
}


def get_location_service() -> LocationService:
    """Get singleton instance of LocationService"""
    if not hasattr(get_location_service, '_instance'):
        get_location_service._instance = LocationService()
    return get_location_service._instance


def find_location_by_name(location_name: str) -> Optional[str]:
    """Find adm4 code by location name"""
    service = get_location_service()
    
    code = MAJOR_CITIES.get(location_name.lower())
    if code:
        return code
    
    code = service.get_code_by_name(location_name)
    if code:
        return code
    
    results = service.search_locations(location_name, limit=1)
    if results:
        return results[0]['code']
    
    return None


def get_location_suggestions(query: str, limit: int = 10) -> List[Dict[str, str]]:
    """Get location suggestions for autocomplete"""
    service = get_location_service()
    return service.search_locations(query, limit)


def find_nearest_location_by_coordinates(lat: float, lon: float) -> Optional[str]:
    """Find nearest location by GPS coordinates"""
    service = get_location_service()
    return service.find_nearest_location(lat, lon)


def get_location_name_by_coordinates(lat: float, lon: float) -> Optional[str]:
    """Get location name by GPS coordinates"""
    service = get_location_service()
    return service.get_location_name_by_coordinates(lat, lon)