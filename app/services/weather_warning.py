import requests
import xml.etree.ElementTree as ET
from datetime import datetime
from typing import Dict, List, Optional, Tuple
import re

class WeatherWarningService:
    def __init__(self):
        self.rss_url = "https://www.bmkg.go.id/alerts/nowcast/id/rss.xml"
        self.cap_base_url = "https://www.bmkg.go.id/alerts/nowcast/id/"
    
    def fetch_rss_warnings(self) -> Dict:
        """Fetch RSS feed from BMKG"""
        try:
            response = requests.get(self.rss_url, timeout=10)
            response.raise_for_status()
            
            root = ET.fromstring(response.content)
            
            warnings = []
            channel = root.find('channel')
            
            if channel is not None:
                for item in channel.findall('item'):
                    warning = {
                        'title': self._get_text(item, 'title'),
                        'link': self._get_text(item, 'link'),
                        'description': self._get_text(item, 'description'),
                        'author': self._get_text(item, 'author'),
                        'pub_date': self._get_text(item, 'pubDate'),
                        'guid': self._get_text(item, 'guid')
                    }
                    
                    # Extract CAP code from link or GUID
                    cap_code = self._extract_cap_code(warning['link'] or warning['guid'])
                    if cap_code:
                        warning['cap_code'] = cap_code
                        warning['detail_url'] = f"{self.cap_base_url}{cap_code}_alert.xml"
                    
                    warnings.append(warning)
            
            return {
                'success': True,
                'warnings': warnings,
                'total': len(warnings),
                'last_updated': datetime.now().isoformat()
            }
            
        except requests.RequestException as e:
            return {
                'success': False,
                'error': f'Failed to fetch RSS feed: {str(e)}',
                'warnings': []
            }
        except ET.ParseError as e:
            return {
                'success': False,
                'error': f'Failed to parse RSS XML: {str(e)}',
                'warnings': []
            }
    
    def fetch_cap_detail(self, cap_code: str) -> Dict:
        """Fetch detailed CAP alert for specific province"""
        try:
            cap_url = f"{self.cap_base_url}{cap_code}_alert.xml"
            response = requests.get(cap_url, timeout=10)
            response.raise_for_status()
            
            root = ET.fromstring(response.content)
            
            # Register CAP namespace
            namespaces = {
                'cap': 'urn:oasis:names:tc:emergency:cap:1.2'
            }
            
            # Extract info block
            info = root.find('.//cap:info', namespaces)
            if info is None:
                return {
                    'success': False,
                    'error': 'Info block not found in CAP alert',
                    'data': {}
                }
            
            # Extract basic information
            alert_data = {
                'headline': self._get_text(info, 'cap:headline', namespaces),
                'event': self._get_text(info, 'cap:event', namespaces),
                'urgency': self._get_text(info, 'cap:urgency', namespaces),
                'severity': self._get_text(info, 'cap:severity', namespaces),
                'certainty': self._get_text(info, 'cap:certainty', namespaces),
                'effective': self._get_text(info, 'cap:effective', namespaces),
                'expires': self._get_text(info, 'cap:expires', namespaces),
                'sender_name': self._get_text(info, 'cap:senderName', namespaces),
                'description': self._get_text(info, 'cap:description', namespaces),
                'web': self._get_text(info, 'cap:web', namespaces),
                'contact': self._get_text(info, 'cap:contact', namespaces)
            }
            
            # Extract area information
            area_info = []
            areas = info.findall('.//cap:area', namespaces)
            
            for area in areas:
                area_data = {
                    'area_desc': self._get_text(area, 'cap:areaDesc', namespaces),
                    'altitude': self._get_text(area, 'cap:altitude', namespaces),
                    'ceiling': self._get_text(area, 'cap:ceiling', namespaces),
                    'polygons': []
                }
                
                # Extract polygon coordinates
                polygons = area.findall('cap:polygon', namespaces)
                for polygon in polygons:
                    if polygon.text:
                        coords = self._parse_polygon_coords(polygon.text)
                        if coords:
                            area_data['polygons'].append(coords)
                
                # Extract circles (if any)
                circles = area.findall('cap:circle', namespaces)
                for circle in circles:
                    if circle.text:
                        circle_data = self._parse_circle_coords(circle.text)
                        if circle_data:
                            area_data.setdefault('circles', []).append(circle_data)
                
                area_info.append(area_data)
            
            alert_data['areas'] = area_info
            
            # Parse dates
            alert_data['effective_datetime'] = self._parse_datetime(alert_data['effective'])
            alert_data['expires_datetime'] = self._parse_datetime(alert_data['expires'])
            
            return {
                'success': True,
                'data': alert_data,
                'cap_code': cap_code
            }
            
        except requests.RequestException as e:
            return {
                'success': False,
                'error': f'Failed to fetch CAP alert: {str(e)}',
                'data': {}
            }
        except ET.ParseError as e:
            return {
                'success': False,
                'error': f'Failed to parse CAP XML: {str(e)}',
                'data': {}
            }
    
    def _get_text(self, element, tag: str, namespaces: Optional[Dict] = None) -> str:
        """Helper to get text from XML element"""
        if namespaces:
            elem = element.find(tag, namespaces)
        else:
            elem = element.find(tag)
        
        return elem.text if elem is not None and elem.text else ""
    
    def _extract_cap_code(self, url: str) -> Optional[str]:
        """Extract CAP code from URL or GUID"""
        if not url:
            return None
        
        # Pattern: CJB20251013001_alert.xml or similar
        pattern = r'([A-Z]{3}\d{11})'
        match = re.search(pattern, url)
        return match.group(1) if match else None
    
    def _parse_polygon_coords(self, polygon_str: str) -> List[List[float]]:
        """Parse polygon coordinate string"""
        coords = []
        coord_pairs = polygon_str.strip().split()
        
        for pair in coord_pairs:
            if ',' in pair:
                try:
                    lat, lon = map(float, pair.split(','))
                    coords.append([lat, lon])
                except ValueError:
                    continue
        
        return coords if len(coords) >= 3 else []
    
    def _parse_circle_coords(self, circle_str: str) -> Optional[Dict]:
        """Parse circle coordinate string (lat,lon radius)"""
        parts = circle_str.strip().split()
        if len(parts) >= 2 and ',' in parts[0]:
            try:
                lat, lon = map(float, parts[0].split(','))
                radius = float(parts[1]) if len(parts) > 1 else 0
                return {
                    'center': [lat, lon],
                    'radius': radius
                }
            except ValueError:
                pass
        
        return None
    
    def _parse_datetime(self, dt_str: str) -> Optional[datetime]:
        """Parse datetime string"""
        if not dt_str:
            return None
        
        # Try different datetime formats
        formats = [
            '%Y-%m-%dT%H:%M:%S%z',
            '%Y-%m-%dT%H:%M:%SZ',
            '%Y-%m-%d %H:%M:%S',
            '%Y%m%dT%H%M%S%z'
        ]
        
        for fmt in formats:
            try:
                return datetime.strptime(dt_str, fmt)
            except ValueError:
                continue
        
        return None
    
    def get_active_warnings(self) -> Dict:
        """Get all active weather warnings"""
        rss_data = self.fetch_rss_warnings()
        
        if not rss_data['success']:
            return rss_data
        
        # Enhance with additional data
        enhanced_warnings = []
        for warning in rss_data['warnings']:
            enhanced = warning.copy()
            
            # Parse publication date
            try:
                if warning['pub_date']:
                    pub_dt = datetime.strptime(warning['pub_date'], '%a, %d %b %Y %H:%M:%S %Z')
                    enhanced['pub_datetime'] = pub_dt
                    enhanced['time_ago'] = self._get_time_ago(pub_dt)
            except:
                enhanced['pub_datetime'] = None
                enhanced['time_ago'] = 'Unknown'
            
            # Extract province name from title
            enhanced['province'] = self._extract_province_name(warning['title'])
            
            enhanced_warnings.append(enhanced)
        
        rss_data['warnings'] = enhanced_warnings
        return rss_data
    
    def _extract_province_name(self, title: str) -> str:
        """Extract province name from warning title"""
        
        # Mapping untuk singkatan provinsi ke nama lengkap
        province_abbreviations = {
            "Kep. Riau": "Kepulauan Riau",
            "DIY": "DI Yogyakarta", 
            "DKI": "DKI Jakarta",
            "Kep. Bangka Belitung": "Bangka Belitung",
            "Kep. Bangka": "Bangka Belitung",
            "Kep. Belitung": "Bangka Belitung"
        }
        
        # Daftar lengkap provinsi Indonesia untuk matching yang akurat
        provinces = [
            "Aceh", "Sumatera Utara", "Sumatera Barat", "Sumatera Selatan", "Riau", "Kepulauan Riau",
            "Jambi", "Bengkulu", "Lampung", "Bangka Belitung", "Banten", "DKI Jakarta", "Jawa Barat",
            "Jawa Tengah", "DI Yogyakarta", "Jawa Timur", "Bali", "Nusa Tenggara Barat", "Nusa Tenggara Timur",
            "Kalimantan Barat", "Kalimantan Tengah", "Kalimantan Selatan", "Kalimantan Timur", "Kalimantan Utara",
            "Sulawesi Utara", "Sulawesi Tengah", "Sulawesi Selatan", "Sulawesi Tenggara", "Sulawesi Barat",
            "Gorontalo", "Maluku", "Maluku Utara", "Papua", "Papua Barat", "Papua Selatan", "Papua Tengah",
            "Papua Pegunungan", "Papua Barat Daya"
        ]
        
        # Pattern untuk format "Hujan Lebat Disertai Petir Di [Nama Provinsi]"
        di_pattern = r'.*?\s+Di\s+([A-Za-z\s\.]+?)(?:\s+(?:Berlaku|$)|$)'
        match = re.search(di_pattern, title, re.IGNORECASE)
        if match:
            province_candidate = match.group(1).strip()
            # Clean up common weather terms that might appear after province
            province_candidate = re.sub(r'\s+(Hujan|Lebat|Disertai|Petir|Angin|Kencang|Banjir| dll.*)$', '', province_candidate, flags=re.IGNORECASE)
            
            # Cek mapping singkatan terlebih dahulu
            for abbrev, full_name in province_abbreviations.items():
                if province_candidate.lower() == abbrev.lower():
                    return full_name
            
            # Cari provinsi yang cocok dengan daftar lengkap - prioritaskan exact match dulu
            for province in provinces:
                if province.lower() == province_candidate.lower():
                    return province
            
            # Kemudian cari partial match yang lebih spesifik
            # Tapi hindari partial match yang bisa menyebabkan kebingungan antara Riau dan Kepulauan Riau
            best_match = None
            best_score = 0
            for province in provinces:
                # Skip partial match untuk provinsi yang mengandung nama provinsi lain
                # untuk menghindari kebingungan antara "Riau" dan "Kepulauan Riau"
                if province_candidate.lower() == "riau" and province.lower() == "kepulauan riau":
                    continue  # Skip, jangan match "Riau" ke "Kepulauan Riau"
                if province_candidate.lower() == "kepulauan riau" and province.lower() == "riau":
                    continue  # Skip, jangan match "Kepulauan Riau" ke "Riau"
                
                if province_candidate.lower() in province.lower():
                    score = len(province_candidate) / len(province)
                    if score > best_score:
                        best_score = score
                        best_match = province
                elif province.lower() in province_candidate.lower():
                    score = len(province) / len(province_candidate)
                    if score > best_score:
                        best_score = score
                        best_match = province
            
            if best_match:
                return best_match
            
            # Jika tidak ada yang cocok, gunakan yang sudah dibersihkan
            return province_candidate.strip()
        
        # Common patterns for province names in titles
        patterns = [
            r'Peringatan Dini Cuaca\s*(.+?)\s*Berlaku',
            r'Cuaca\s*(.+?)\s*Berlaku',
            r'(.+?)\s*Warning'
        ]
        
        for pattern in patterns:
            match = re.search(pattern, title, re.IGNORECASE)
            if match:
                province_candidate = match.group(1).strip()
                # Clean up common prefixes/suffixes to get pure province name
                province_candidate = re.sub(r'^(Peringatan Dini Cuaca|Cuaca|Warning)\s*', '', province_candidate, flags=re.IGNORECASE)
                province_candidate = re.sub(r'\s*(Berlaku|Warning|Peringatan)', '', province_candidate, flags=re.IGNORECASE)
                
                # Cek mapping singkatan terlebih dahulu
                for abbrev, full_name in province_abbreviations.items():
                    if province_candidate.lower() == abbrev.lower():
                        return full_name
                
                # Cari provinsi yang cocok dengan daftar lengkap
                for province in provinces:
                    if province.lower() == province_candidate.lower() or province_candidate.lower() in province.lower():
                        return province
                
                return province_candidate.strip()
        
        # Fallback: cari provinsi dari daftar lengkap yang ada di title
        for province in provinces:
            if province.lower() in title.lower():
                return province
        
        # Fallback: cari singkatan di title
        for abbrev, full_name in province_abbreviations.items():
            if abbrev.lower() in title.lower():
                return full_name
        
        # Last fallback: try to find province name after "Di " in the title
        di_fallback = r'.*?\s+Di\s+([A-Za-z\s\.]+?)(?:\s|$)'
        match = re.search(di_fallback, title, re.IGNORECASE)
        if match:
            province_candidate = match.group(1).strip()
            
            # Cek mapping singkatan terlebih dahulu
            for abbrev, full_name in province_abbreviations.items():
                if province_candidate.lower() == abbrev.lower():
                    return full_name
            
            # Cari provinsi yang cocok
            for province in provinces:
                if province.lower() in province_candidate.lower():
                    return province
            return province_candidate
        
        return title
    
    def _get_time_ago(self, dt: datetime) -> str:
        """Get human readable time ago string"""
        now = datetime.now()
        diff = now - dt
        
        if diff.days > 0:
            return f"{diff.days} hari yang lalu"
        elif diff.hours > 0:
            return f"{diff.seconds // 3600} jam yang lalu"
        elif diff.seconds > 60:
            return f"{diff.seconds // 60} menit yang lalu"
        else:
            return "Baru saja"

# Singleton instance
weather_warning_service = WeatherWarningService()
