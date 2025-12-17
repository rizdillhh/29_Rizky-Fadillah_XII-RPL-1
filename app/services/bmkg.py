from flask import current_app
import requests
import json
from datetime import datetime, timedelta
from .location import find_location_by_name, get_location_service


def fetch_weather_by_location(location: str) -> dict:
    adm4_code = find_location_by_name(location)
    if not adm4_code:
        return {"error": f"Location '{location}' not found in administrative database"}
    
    return fetch_weather_by_adm4(adm4_code)


def fetch_latest_earthquakes() -> dict:
    try:
        url = "https://data.bmkg.go.id/DataMKG/TEWS/autogempa.xml"
        resp = requests.get(url, timeout=15)
        resp.raise_for_status()
        
        import xml.etree.ElementTree as ET
        root = ET.fromstring(resp.content)
        
        gempa = root.find('gempa')
        if gempa is not None:
            dirasakan_text = gempa.find('Dirasakan').text if gempa.find('Dirasakan') is not None else "N/A"
            mmi_scale = extract_mmi_scale(dirasakan_text)
            
            earthquake_data = {
                "tanggal": gempa.find('Tanggal').text if gempa.find('Tanggal') is not None else "N/A",
                "jam": gempa.find('Jam').text if gempa.find('Jam') is not None else "N/A",
                "datetime": gempa.find('DateTime').text if gempa.find('DateTime') is not None else "N/A",
                "magnitude": gempa.find('Magnitude').text if gempa.find('Magnitude') is not None else "N/A",
                "kedalaman": gempa.find('Kedalaman').text if gempa.find('Kedalaman') is not None else "N/A",
                "lintang": gempa.find('Lintang').text if gempa.find('Lintang') is not None else "N/A",
                "bujur": gempa.find('Bujur').text if gempa.find('Bujur') is not None else "N/A",
                "wilayah": gempa.find('Wilayah').text if gempa.find('Wilayah') is not None else "N/A",
                "potensi": gempa.find('Potensi').text if gempa.find('Potensi') is not None else "N/A",
                "dirasakan": dirasakan_text,
                "mmi_scale": mmi_scale,
                "shakemap": gempa.find('Shakemap').text if gempa.find('Shakemap') is not None else "N/A",
                "coordinates": gempa.find('point/coordinates').text if gempa.find('point/coordinates') is not None else "N/A"
            }
            return earthquake_data
        else:
            return {"error": "No earthquake data found in XML response"}
            
    except requests.exceptions.RequestException as e:
        return {"error": f"Failed to fetch earthquake data: {str(e)}"}
    except ET.ParseError as e:
        return {"error": f"Failed to parse XML response: {str(e)}"}
    except Exception as e:
        return {"error": f"Unexpected error: {str(e)}"}


def get_major_cities_weather() -> list:
    major_cities = [
        {"name": "Jakarta", "timezone": "WIB", "time": "07.50", "adm4": "31.71.01.1001"},  # Gambir, Jakarta Pusat
        
        {"name": "Ambon", "timezone": "WIT", "time": "09.50", "adm4": "81.71.01.1001"},    # Jambula, Ambon
        
        {"name": "Balikpapan", "timezone": "WIB", "time": "07.50", "adm4": "64.71.01.1001"}, # Manggar, Balikpapan
        {"name": "Bandung", "timezone": "WIB", "time": "07.50", "adm4": "32.73.01.1001"},  # Sukarasa, Bandung
        {"name": "Banjarmasin", "timezone": "WIB", "time": "07.50", "adm4": "63.71.01.1001"}, # Mantuil, Banjarmasin
        
        {"name": "Denpasar", "timezone": "WITA", "time": "08.50", "adm4": "51.71.01.1001"}, # Serangan, Denpasar
        
        {"name": "Gorontalo", "timezone": "WITA", "time": "08.50", "adm4": "75.71.01.1001"}, # Dembe I, Gorontalo
        
        {"name": "Jambi", "timezone": "WIB", "time": "07.50", "adm4": "15.71.01.1001"},    # Simpang IV Sipin, Jambi
        {"name": "Jayapura", "timezone": "WIT", "time": "09.50", "adm4": "91.71.01.1001"}, # Gurabesi, Jayapura
        
        {"name": "Kupang", "timezone": "WITA", "time": "08.50", "adm4": "53.71.01.1001"},   # Namosain, Kupang
        
        {"name": "Makassar", "timezone": "WITA", "time": "08.50", "adm4": "73.71.01.1001"}, # Bontorannu, Makassar
        {"name": "Manado", "timezone": "WITA", "time": "08.50", "adm4": "71.71.01.1001"},   # Molas, Manado
        {"name": "Mataram", "timezone": "WITA", "time": "08.50", "adm4": "52.71.01.1001"},  # Namosain, Mataram
        {"name": "Medan", "timezone": "WIB", "time": "07.50", "adm4": "12.71.01.1001"},    # Pasar Baru, Medan
        
        {"name": "Palembang", "timezone": "WIB", "time": "07.50", "adm4": "16.71.01.1001"}, # 35 Ilir, Palembang
        {"name": "Pontianak", "timezone": "WIB", "time": "07.50", "adm4": "61.71.01.1001"}, # Mantuil, Pontianak
        
        {"name": "Samarinda", "timezone": "WIB", "time": "07.50", "adm4": "64.72.01.1001"}, # Rawa Makmur, Samarinda
        {"name": "Semarang", "timezone": "WIB", "time": "07.50", "adm4": "33.74.01.1001"},  # Miroto, Semarang
        {"name": "Sorong", "timezone": "WIT", "time": "09.50", "adm4": "92.71.01.1001"},   # Remu Utara, Sorong
        {"name": "Surabaya", "timezone": "WIB", "time": "07.50", "adm4": "35.78.01.1001"},  # Karang Pilang, Surabaya
        
        {"name": "Ternate", "timezone": "WIT", "time": "09.50", "adm4": "82.71.01.1001"},  # Jambula, Ternate
        
        {"name": "Yogyakarta", "timezone": "WIB", "time": "07.50", "adm4": "34.71.01.1001"}, # Kricak, Yogyakarta
    ]
    
    cities_weather = []
    
    cities_to_fetch = major_cities  # All cities
    
    for city in cities_to_fetch:
        try:
            import time
            
            if cities_to_fetch.index(city) > 0:  # Skip first delay
                time.sleep(1.5)
            
            forecast_response = fetch_weather_forecast_by_adm4(city["adm4"])
            
            if forecast_response and forecast_response.get("success"):
                forecast_data = forecast_response.get("forecast_data", {})
                
                current = get_forecast_for_day(forecast_data, 0)  # Today current
                today = get_forecast_for_day(forecast_data, 0)    # Today
                tomorrow = get_forecast_for_day(forecast_data, 1)  # Tomorrow
                day_after = get_forecast_for_day(forecast_data, 2) # Day after
                
                def format_forecast(forecast):
                    if forecast:
                        return {
                            "temp": forecast.get("temp", "28"),
                            "condition": forecast.get("condition", "Berawan"),
                            "icon": get_forecast_icon(forecast.get("condition", "Berawan")),
                            "humidity": forecast.get("humidity", "75"),
                            "wind_speed": forecast.get("wind_speed", "10"),
                            "wind_direction": forecast.get("wind_direction", "Timur")
                        }
                    return get_fallback_weather_data(city["name"])
                
                city_weather = {
                    "name": city["name"],
                    "timezone": city["timezone"],
                    "time": city["time"],
                    "current": format_forecast(current),
                    "today": format_forecast(today),
                    "tomorrow": format_forecast(tomorrow),
                    "day_after_tomorrow": format_forecast(day_after)
                }
            else:
                fallback_data = get_fallback_weather_data(city["name"])
                city_weather = {
                    "name": city["name"],
                    "timezone": city["timezone"],
                    "time": city["time"],
                    "current": fallback_data,
                    "today": fallback_data,
                    "tomorrow": fallback_data,
                    "day_after_tomorrow": fallback_data
                }
            
            cities_weather.append(city_weather)
            
        except Exception as e:
            print(f"Error fetching weather for {city['name']}: {str(e)}")
            fallback_data = get_fallback_weather_data(city["name"])
            city_weather = {
                "name": city["name"],
                "timezone": city["timezone"],
                "time": city["time"],
                "current": fallback_data,
                "today": fallback_data,
                "tomorrow": fallback_data,
                "day_after_tomorrow": fallback_data
            }
            cities_weather.append(city_weather)
    
    return cities_weather


def fetch_weather_forecast_by_adm4(adm4_code: str) -> dict:
    """Fetch weather forecast data from BMKG API for specific ADM4 code"""
    try:
        url = f"https://api.bmkg.go.id/publik/prakiraan-cuaca?adm4={adm4_code}"
        print(f"Fetching forecast from: {url}")
        
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        
        data = response.json()
        
        forecast_data = {}
        
        if 'data' in data and len(data['data']) > 0:
            cuaca_data = data['data'][0]['cuaca']
            
            for day_index, day_data in enumerate(cuaca_data):
                if isinstance(day_data, list):
                    for hour_data in day_data:
                        if isinstance(hour_data, dict):
                            local_datetime = hour_data.get('local_datetime', '')
                            
                            temp = hour_data.get('t', 28)
                            condition = hour_data.get('weather_desc', 'Berawan')
                            humidity = hour_data.get('hu', 75)
                            wind_speed = hour_data.get('ws', 10)
                            wind_direction = convert_wind_direction_to_indonesian(hour_data.get('wd', 'Timur'))
                            
                            if local_datetime:
                                try:
                                    from datetime import datetime
                                    dt = datetime.strptime(local_datetime, '%Y-%m-%d %H:%M:%S')
                                    date_str = dt.strftime('%Y-%m-%d')
                                    time_str = dt.strftime('%H:%M')
                                    
                                    forecast_key = f"{date_str}_{time_str}"
                                    forecast_data[forecast_key] = {
                                        'date': date_str,
                                        'time': time_str,
                                        'temp': str(temp),
                                        'condition': condition,
                                        'humidity': str(humidity),
                                        'wind_speed': str(wind_speed),
                                        'wind_direction': wind_direction,
                                        'day_index': day_index
                                    }
                                except ValueError:
                                    continue
        
        print(f"Forecast data retrieved: {len(forecast_data)} entries")
        return {
            'success': True,
            'forecast_data': forecast_data
        }
        
    except requests.exceptions.RequestException as e:
        print(f"Request error fetching forecast: {str(e)}")
        return {"error": f"Request failed: {str(e)}"}
    except Exception as e:
        print(f"Unexpected error: {str(e)}")
        return {"error": f"Unexpected error: {str(e)}"}


def get_forecast_for_day(forecast_data: dict, day_offset: int = 0) -> dict:
    """Get forecast data for specific day (0=today, 1=tomorrow)"""
    from datetime import datetime, timedelta
    
    target_date = (datetime.now() + timedelta(days=day_offset)).strftime('%Y-%m-%d')
    
    day_forecasts = []
    for key, data in forecast_data.items():
        if data['date'] == target_date:
            day_forecasts.append(data)
    
    if not day_forecasts:
        return None
    
    temps = [int(f['temp']) for f in day_forecasts]
    humidities = [int(f['humidity']) for f in day_forecasts]
    wind_speeds = [float(f['wind_speed']) for f in day_forecasts]
    
    conditions = [f['condition'] for f in day_forecasts]
    most_common_condition = max(set(conditions), key=conditions.count)
    
    wind_dirs = [f['wind_direction'] for f in day_forecasts]
    most_common_wind_dir = max(set(wind_dirs), key=wind_dirs.count)
    
    return {
        'temp': str(round(sum(temps) / len(temps))),
        'condition': most_common_condition,
        'humidity': str(round(sum(humidities) / len(humidities))),
        'wind_speed': str(round(sum(wind_speeds) / len(wind_speeds), 1)),
        'wind_direction': most_common_wind_dir,
        'icon': get_forecast_icon(most_common_condition)
    }


def convert_wind_direction_to_indonesian(wind_direction: str) -> str:
    """Convert wind direction abbreviation to Indonesian full name"""
    if not wind_direction:
        return "Tidak Diketahui"
    
    wd = wind_direction.upper().strip()
    
    wind_direction_map = {
        'N': 'Utara',
        'S': 'Selatan', 
        'E': 'Timur',
        'W': 'Barat',
        
        'NE': 'Timur Laut',
        'NW': 'Barat Laut',
        'SE': 'Tenggara',
        'SW': 'Barat Daya',
        
        'NNE': 'Utara-Timur Laut',
        'NNW': 'Utara-Barat Laut',
        'ENE': 'Timur-Timur Laut',
        'ESE': 'Timur-Tenggara',
        'SSE': 'Selatan-Tenggara',
        'SSW': 'Selatan-Barat Daya',
        'WNW': 'Barat-Barat Laut',
        'WSW': 'Barat-Barat Daya',
        
        'TIMUR': 'Timur',
        'BARAT': 'Barat',
        'UTARA': 'Utara',
        'SELATAN': 'Selatan',
        'TIMUR LAUT': 'Timur Laut',
        'BARAT LAUT': 'Barat Laut',
        'TENGGARA': 'Tenggara',
        'BARAT DAYA': 'Barat Daya',
        
        'TIMUR-LAUT': 'Timur Laut',
        'BARAT-LAUT': 'Barat Laut',
        'BARAT-DAYA': 'Barat Daya',
        'TIMUR-TENGGARA': 'Tenggara',
    }
    
    return wind_direction_map.get(wd, wind_direction)


def get_forecast_icon(condition: str) -> str:
    """Get appropriate icon for weather condition"""
    condition_lower = condition.lower()
    
    if 'cerah' in condition_lower:
        return 'sun'
    elif 'hujan' in condition_lower:
        return 'rain'
    elif 'berawan' in condition_lower:
        return 'cloud'
    elif 'kabur' in condition_lower or 'mist' in condition_lower:
        return 'cloud'
    else:
        return 'cloud'


def get_fallback_weather_data(city_name: str) -> dict:
    """Get realistic fallback weather data for cities when API fails"""
    fallback_data = {
        "Jakarta": {"temp": "30", "condition": "Berawan", "icon": "cloud", "humidity": "80", "wind_speed": "12", "wind_direction": "Timur"},
        
        "Ambon": {"temp": "28", "condition": "Berawan", "icon": "cloud", "humidity": "85", "wind_speed": "12", "wind_direction": "Timur"},
        
        "Balikpapan": {"temp": "30", "condition": "Berawan", "icon": "cloud", "humidity": "80", "wind_speed": "12", "wind_direction": "Timur"},
        "Bandung": {"temp": "24", "condition": "Berawan", "icon": "cloud", "humidity": "85", "wind_speed": "8", "wind_direction": "Selatan"},
        "Banjarmasin": {"temp": "31", "condition": "Berawan", "icon": "cloud", "humidity": "80", "wind_speed": "10", "wind_direction": "Timur"},
        
        "Denpasar": {"temp": "28", "condition": "Cerah", "icon": "sun", "humidity": "75", "wind_speed": "12", "wind_direction": "Timur"},
        
        "Gorontalo": {"temp": "29", "condition": "Berawan", "icon": "cloud", "humidity": "80", "wind_speed": "10", "wind_direction": "Timur"},
        
        "Jambi": {"temp": "30", "condition": "Berawan", "icon": "cloud", "humidity": "80", "wind_speed": "10", "wind_direction": "Timur"},
        "Jayapura": {"temp": "27", "condition": "Berawan", "icon": "cloud", "humidity": "85", "wind_speed": "8", "wind_direction": "Timur"},
        
        "Kupang": {"temp": "30", "condition": "Berawan", "icon": "cloud", "humidity": "75", "wind_speed": "15", "wind_direction": "Timur"},
        
        "Makassar": {"temp": "32", "condition": "Berawan", "icon": "cloud", "humidity": "75", "wind_speed": "15", "wind_direction": "Timur"},
        "Manado": {"temp": "28", "condition": "Berawan", "icon": "cloud", "humidity": "80", "wind_speed": "12", "wind_direction": "Timur"},
        "Mataram": {"temp": "29", "condition": "Berawan", "icon": "cloud", "humidity": "80", "wind_speed": "10", "wind_direction": "Timur"},
        "Medan": {"temp": "28", "condition": "Hujan Ringan", "icon": "rain", "humidity": "90", "wind_speed": "10", "wind_direction": "Barat"},
        
        "Palembang": {"temp": "32", "condition": "Berawan", "icon": "cloud", "humidity": "85", "wind_speed": "12", "wind_direction": "Timur"},
        "Pontianak": {"temp": "29", "condition": "Berawan", "icon": "cloud", "humidity": "85", "wind_speed": "8", "wind_direction": "Barat"},
        
        "Samarinda": {"temp": "29", "condition": "Berawan", "icon": "cloud", "humidity": "85", "wind_speed": "10", "wind_direction": "Timur"},
        "Semarang": {"temp": "31", "condition": "Cerah Berawan", "icon": "clouds", "humidity": "75", "wind_speed": "12", "wind_direction": "Timur"},
        "Sorong": {"temp": "28", "condition": "Berawan", "icon": "cloud", "humidity": "80", "wind_speed": "10", "wind_direction": "Timur"},
        "Surabaya": {"temp": "33", "condition": "Berawan", "icon": "cloud", "humidity": "75", "wind_speed": "15", "wind_direction": "Timur"},
        
        "Ternate": {"temp": "29", "condition": "Berawan", "icon": "cloud", "humidity": "80", "wind_speed": "10", "wind_direction": "Timur"},
        
        "Yogyakarta": {"temp": "29", "condition": "Cerah", "icon": "sun", "humidity": "70", "wind_speed": "8", "wind_direction": "Timur"},
    }
    
    return fallback_data.get(city_name, {
        "temp": "28", 
        "condition": "Berawan", 
        "icon": "cloud", 
        "humidity": "75", 
        "wind_speed": "10", 
        "wind_direction": "Timur"
    })


def extract_current_weather(weather_data: dict) -> dict:
    """Extract current weather information from BMKG API response"""
    try:
        if not weather_data or weather_data.get("error"):
            return {"temp": "28", "condition": "Berawan", "icon": "cloud"}
        
        if "data" in weather_data and weather_data["data"]:
            first_data = weather_data["data"][0]
            if "cuaca" in first_data and first_data["cuaca"]:
                first_day = first_data["cuaca"][0]
                if first_day and len(first_day) > 0:
                    current = first_day[0]
                    
                    weather_desc = current.get("weather_desc", "Berawan").lower()
                    if "cerah" in weather_desc or "sunny" in weather_desc or "clear" in weather_desc:
                        icon = "sun"
                    elif "hujan" in weather_desc or "rain" in weather_desc or "hujan ringan" in weather_desc:
                        icon = "rain"
                    elif "berawan" in weather_desc or "cloud" in weather_desc or "berawan tebal" in weather_desc:
                        icon = "cloud"
                    elif "cerah berawan" in weather_desc or "partly cloudy" in weather_desc:
                        icon = "clouds"
                    else:
                        icon = "cloud"
                    
                    temp = current.get("t", "28")
                    if isinstance(temp, (int, float)):
                        temp = str(int(temp))
                    
                    humidity = current.get("hu", "75")
                    if isinstance(humidity, (int, float)):
                        humidity = str(int(humidity))
                    
                    wind_speed = current.get("ws", "10")
                    if isinstance(wind_speed, (int, float)):
                        wind_speed = str(int(wind_speed))
                    
                    return {
                        "temp": temp,
                        "condition": current.get("weather_desc", "Berawan"),
                        "icon": icon,
                        "humidity": humidity,
                        "wind_speed": wind_speed,
                        "wind_direction": current.get("wd", "Timur")
                    }
        
        return {"temp": "28", "condition": "Berawan", "icon": "cloud"}
        
    except Exception as e:
        return {"temp": "28", "condition": "Berawan", "icon": "cloud"}


def fetch_weather_by_adm4(adm4_code: str) -> dict:
    """Fetch weather data for specific location using adm4 code"""
    try:
        url = f"https://api.bmkg.go.id/publik/prakiraan-cuaca?adm4={adm4_code}"
        resp = requests.get(url, timeout=10)
        resp.raise_for_status()
        
        weather_data = resp.json()
        
        if 'data' in weather_data and len(weather_data['data']) > 0:
            current_data = weather_data['data'][0]
            
            if 'cuaca' in current_data and len(current_data['cuaca']) > 0:
                current_weather = current_data['cuaca'][0][0]  # First day, first time slot
                
                result = {
                    "success": True,
                    "temp": str(current_weather.get('t', '28')),
                    "condition": current_weather.get('weather_desc', 'Berawan'),
                    "humidity": str(current_weather.get('hu', '75')),
                    "wind_speed": str(current_weather.get('ws', '10')),
                    "wind_direction": convert_wind_direction_to_indonesian(current_weather.get('wd', 'Timur'))
                }
                
                weather_desc = current_weather.get('weather_desc', '').lower()
                if "cerah" in weather_desc or "sunny" in weather_desc:
                    result["icon"] = "sun"
                elif "hujan" in weather_desc or "rain" in weather_desc:
                    result["icon"] = "rain"
                elif "berawan" in weather_desc or "cloud" in weather_desc:
                    result["icon"] = "cloud"
                elif "cerah berawan" in weather_desc or "partly cloudy" in weather_desc:
                    result["icon"] = "cloud-sun"
                else:
                    result["icon"] = "cloud"
                
                return result
            else:
                return {"success": False, "error": "No weather data found in cuaca array"}
        else:
            return {"success": False, "error": "No data found in response"}
        
    except requests.exceptions.RequestException as e:
        return {"success": False, "error": f"Failed to fetch weather data: {str(e)}"}
    except json.JSONDecodeError as e:
        return {"success": False, "error": f"Failed to parse weather data: {str(e)}"}
    except Exception as e:
        return {"success": False, "error": f"Unexpected error: {str(e)}"}


def parse_weather_xml(root) -> dict:
    """Parse XML weather data from BMKG API"""
    try:
        area = root.find('.//area')
        if area is None:
            return {"error": "No weather data found"}
        
        parameters = area.find('.//parameter')
        if parameters is None:
            return {"error": "No weather parameters found"}
        
        weather_data = {
            "data": []
        }
        
        temp_elem = parameters.find('.//parameter[@id="t"]')
        humidity_elem = parameters.find('.//parameter[@id="hu"]')
        wind_elem = parameters.find('.//parameter[@id="ws"]')
        wind_dir_elem = parameters.find('.//parameter[@id="wd"]')
        weather_elem = parameters.find('.//parameter[@id="weather"]')
        
        if temp_elem is not None:
            timeranges = temp_elem.findall('.//timerange')
            if timeranges:
                first_timerange = timeranges[0]
                values = first_timerange.findall('.//value')
                if values:
                    weather_data["temp"] = values[0].text or "28"
        
        if humidity_elem is not None:
            timeranges = humidity_elem.findall('.//timerange')
            if timeranges:
                first_timerange = timeranges[0]
                values = first_timerange.findall('.//value')
                if values:
                    weather_data["humidity"] = values[0].text or "75"
        
        if wind_elem is not None:
            timeranges = wind_elem.findall('.//timerange')
            if timeranges:
                first_timerange = timeranges[0]
                values = first_timerange.findall('.//value')
                if values:
                    weather_data["wind_speed"] = values[0].text or "10"
        
        if wind_dir_elem is not None:
            timeranges = wind_dir_elem.findall('.//timerange')
            if timeranges:
                first_timerange = timeranges[0]
                values = first_timerange.findall('.//value')
                if values:
                    weather_data["wind_direction"] = values[0].text or "Timur"
        
        if weather_elem is not None:
            timeranges = weather_elem.findall('.//timerange')
            if timeranges:
                first_timerange = timeranges[0]
                values = first_timerange.findall('.//value')
                if values:
                    weather_desc = values[0].text or "Berawan"
                    weather_data["condition"] = weather_desc
                    
                    if "cerah" in weather_desc.lower():
                        weather_data["icon"] = "sun"
                    elif "hujan" in weather_desc.lower():
                        weather_data["icon"] = "rain"
                    elif "berawan" in weather_desc.lower():
                        weather_data["icon"] = "cloud"
                    else:
                        weather_data["icon"] = "cloud"
        
        weather_data.setdefault("temp", "28")
        weather_data.setdefault("humidity", "75")
        weather_data.setdefault("wind_speed", "10")
        weather_data.setdefault("wind_direction", "Timur")
        weather_data.setdefault("condition", "Berawan")
        weather_data.setdefault("icon", "cloud")
        
        return weather_data
        
    except Exception as e:
        return {"error": f"Failed to parse weather XML: {str(e)}"}


def get_location_weather(location_name: str) -> dict:
    """Get weather data for a specific location by name"""
    from .location import find_location_by_name
    
    adm4_code = find_location_by_name(location_name)
    if not adm4_code:
        return {"error": f"Location '{location_name}' not found"}
    
    weather_data = fetch_weather_by_adm4(adm4_code)
    
    if "error" not in weather_data:
        weather_data["location_name"] = location_name
        weather_data["adm4_code"] = adm4_code
    
    return weather_data


def fetch_recent_earthquakes() -> list:
    """Fetch recent earthquakes (15 terakhir) from BMKG"""
    try:
        url = "https://data.bmkg.go.id/DataMKG/TEWS/gempaterkini.xml"
        resp = requests.get(url, timeout=15)
        resp.raise_for_status()
        
        import xml.etree.ElementTree as ET
        root = ET.fromstring(resp.content)
        
        earthquakes = []
        for gempa in root.findall('gempa'):
            earthquake_data = {
                "tanggal": gempa.find('Tanggal').text if gempa.find('Tanggal') is not None else "N/A",
                "jam": gempa.find('Jam').text if gempa.find('Jam') is not None else "N/A",
                "datetime": gempa.find('DateTime').text if gempa.find('DateTime') is not None else "N/A",
                "magnitude": gempa.find('Magnitude').text if gempa.find('Magnitude') is not None else "N/A",
                "kedalaman": gempa.find('Kedalaman').text if gempa.find('Kedalaman') is not None else "N/A",
                "lintang": gempa.find('Lintang').text if gempa.find('Lintang') is not None else "N/A",
                "bujur": gempa.find('Bujur').text if gempa.find('Bujur') is not None else "N/A",
                "wilayah": gempa.find('Wilayah').text if gempa.find('Wilayah') is not None else "N/A",
                "potensi": gempa.find('Potensi').text if gempa.find('Potensi') is not None else "N/A",
                "dirasakan": gempa.find('Dirasakan').text if gempa.find('Dirasakan') is not None else "N/A",
                "shakemap": gempa.find('Shakemap').text if gempa.find('Shakemap') is not None else "N/A",
                "coordinates": gempa.find('point/coordinates').text if gempa.find('point/coordinates') is not None else "N/A"
            }
            earthquakes.append(earthquake_data)
        
        return earthquakes
        
    except requests.exceptions.RequestException as e:
        return [{"error": f"Failed to fetch recent earthquakes: {str(e)}"}]
    except ET.ParseError as e:
        return [{"error": f"Failed to parse recent earthquakes XML: {str(e)}"}]
    except Exception as e:
        return [{"error": f"Unexpected error: {str(e)}"}]


def fetch_approved_earthquake_statistics():
    """Fetch earthquake statistics from approved database records only"""
    try:
        from ..models import EarthquakeRecord
        from datetime import datetime, timedelta
        import json
        
        approved_earthquakes = EarthquakeRecord.query.filter_by(is_approved=True).order_by(EarthquakeRecord.approved_at.desc()).all()
        
        if not approved_earthquakes:
            return {
                "total_recent": 0,
                "total_felt": 0,
                "total_major": 0,
                "recent_earthquakes": [],
                "felt_earthquakes": [],
                "major_earthquakes": [],
                "magnitude_distribution": {},
                "monthly_stats": {},
                "depth_distribution": {},
                "daily_chart_data": {"labels": [], "total_earthquakes": [], "major_earthquakes": []},
                "monthly_chart_data": {"labels": [], "total_earthquakes": [], "major_earthquakes": []}
            }
        
        recent_earthquakes = []
        felt_earthquakes = []
        major_earthquakes = []
        
        for eq in approved_earthquakes:
            try:
                data = json.loads(eq.data_json) if isinstance(eq.data_json, str) else eq.data_json
            except:
                data = {}
            
            earthquake_obj = {
                "datetime": data.get("datetime", ""),
                "tanggal": data.get("tanggal", ""),
                "jam": data.get("jam", ""),
                "magnitude": eq.magnitude,
                "kedalaman": data.get("kedalaman", f"{eq.depth_km} km"),
                "lintang": data.get("lintang", ""),
                "bujur": data.get("bujur", ""),
                "wilayah": eq.location,
                "potensi": data.get("potensi", ""),
                "dirasakan": data.get("dirasakan", ""),
                "shakemap": data.get("shakemap", ""),
                "coordinates": data.get("coordinates", ""),
                "mmi_scale": data.get("mmi_scale", "")
            }
            
            recent_earthquakes.append(earthquake_obj)
            
            if earthquake_obj.get("dirasakan") and earthquake_obj["dirasakan"] != "N/A":
                felt_earthquakes.append(earthquake_obj)
            
            try:
                magnitude = float(eq.magnitude)
                if magnitude >= 5.0:
                    major_earthquakes.append(earthquake_obj)
            except:
                pass
        
        total_recent = len(recent_earthquakes)
        total_felt = len(felt_earthquakes)
        total_major = len(major_earthquakes)
        
        magnitude_distribution = {
            '1-1.9': 0,
            '2-2.9': 0,
            '3-3.9': 0,
            '4-4.9': 0,
            '5-5.9': 0,
            '6-6.9': 0,
            '7+': 0
        }
        
        for eq in recent_earthquakes:
            try:
                mag = float(eq["magnitude"])
                if 1.0 <= mag < 2.0:
                    magnitude_distribution['1-1.9'] += 1
                elif 2.0 <= mag < 3.0:
                    magnitude_distribution['2-2.9'] += 1
                elif 3.0 <= mag < 4.0:
                    magnitude_distribution['3-3.9'] += 1
                elif 4.0 <= mag < 5.0:
                    magnitude_distribution['4-4.9'] += 1
                elif 5.0 <= mag < 6.0:
                    magnitude_distribution['5-5.9'] += 1
                elif 6.0 <= mag < 7.0:
                    magnitude_distribution['6-6.9'] += 1
                elif mag >= 7.0:
                    magnitude_distribution['7+'] += 1
            except:
                pass
        
        monthly_stats = {}
        for eq in recent_earthquakes:
            try:
                if eq["datetime"]:
                    dt = datetime.fromisoformat(eq["datetime"].replace("+00:00", ""))
                    month_key = f"{dt.year}-{dt.month:02d}"
                    monthly_stats[month_key] = monthly_stats.get(month_key, 0) + 1
            except:
                pass
        
        depth_distribution = {
            '0-10': 0,
            '10-30': 0,
            '30-70': 0,
            '70-300': 0,
            '300+': 0
        }
        
        for db_eq in approved_earthquakes:
            try:
                depth = None
                if hasattr(db_eq, 'depth_km') and db_eq.depth_km:
                    depth = float(db_eq.depth_km)
                else:
                    try:
                        data = json.loads(db_eq.data_json) if isinstance(db_eq.data_json, str) else db_eq.data_json
                        depth_str = data.get("kedalaman", "")
                        if isinstance(depth_str, str) and "km" in depth_str:
                            depth_str = depth_str.replace(" km", "").strip()
                            if depth_str and depth_str != "N/A":
                                depth = float(depth_str)
                    except:
                        pass
                
                if depth is not None:
                    if 0 <= depth < 10:
                        depth_distribution['0-10'] += 1
                    elif 10 <= depth < 30:
                        depth_distribution['10-30'] += 1
                    elif 30 <= depth < 70:
                        depth_distribution['30-70'] += 1
                    elif 70 <= depth < 300:
                        depth_distribution['70-300'] += 1
                    elif depth >= 300:
                        depth_distribution['300+'] += 1
            except Exception as e:
                pass
        
        daily_chart_data = calculate_daily_earthquake_chart_data(recent_earthquakes, felt_earthquakes)
        monthly_chart_data = calculate_monthly_earthquake_chart_data(recent_earthquakes, felt_earthquakes)
        
        return {
            "total_recent": total_recent,
            "total_felt": total_felt,
            "total_major": total_major,
            "recent_earthquakes": recent_earthquakes[:10],  # Limit to 10
            "felt_earthquakes": felt_earthquakes[:10],
            "major_earthquakes": major_earthquakes[:10],
            "magnitude_distribution": magnitude_distribution,
            "monthly_stats": monthly_stats,
            "depth_distribution": depth_distribution,
            "daily_chart_data": daily_chart_data,
            "monthly_chart_data": monthly_chart_data
        }
        
    except Exception as e:
        return {
            "error": str(e),
            "total_recent": 0,
            "total_felt": 0,
            "total_major": 0,
            "recent_earthquakes": [],
            "felt_earthquakes": [],
            "major_earthquakes": [],
            "magnitude_distribution": {},
            "monthly_stats": {},
            "depth_distribution": {},
            "daily_chart_data": {"labels": [], "total_earthquakes": [], "major_earthquakes": []},
            "monthly_chart_data": {"labels": [], "total_earthquakes": [], "major_earthquakes": []}
        }


def fetch_latest_earthquake() -> dict:
    try:
        url = "https://data.bmkg.go.id/DataMKG/TEWS/autogempa.json"
        resp = requests.get(url, timeout=15)
        resp.raise_for_status()
        
        data = resp.json()
        
        if "Infogempa" in data and "gempa" in data["Infogempa"]:
            quake = data["Infogempa"]["gempa"]
            
            dirasakan_text = quake.get("Dirasakan", "")
            mmi_scale = "N/A"
            if dirasakan_text:
                import re
                mmi_match = re.search(r'(\w+-\w+|\w+)\s*MMI', dirasakan_text, re.IGNORECASE)
                if mmi_match:
                    mmi_scale = mmi_match.group(0)
            
            tanggal = quake.get("Tanggal", "")
            jam = quake.get("Jam", "")
            datetime_str = f"{tanggal} {jam}"
            
            try:
                month_map = {
                    'Januari': '01', 'Februari': '02', 'Maret': '03', 'April': '04',
                    'Mei': '05', 'Juni': '06', 'Juli': '07', 'Agustus': '08',
                    'September': '09', 'Oktober': '10', 'November': '11', 'Desember': '12'
                }
                
                for month_name, month_num in month_map.items():
                    if month_name in datetime_str:
                        datetime_str = datetime_str.replace(month_name, month_num)
                        break
                
                datetime_str = datetime_str.replace(" WIB", "").replace(" WIT", "").replace(" WITA", "").strip()
                
                parsed_dt = datetime.strptime(datetime_str, "%d %m %Y %H:%M:%S")
                iso_datetime = parsed_dt.isoformat(timespec='seconds') + "+00:00"
            except ValueError:
                iso_datetime = quake.get("DateTime", datetime_str)
            
            return {
                "datetime": iso_datetime,
                "tanggal": quake.get("Tanggal", ""),
                "jam": quake.get("Jam", ""),
                "magnitude": quake.get("Magnitude", ""),
                "kedalaman": quake.get("Kedalaman", ""),
                "lintang": quake.get("Lintang", ""),
                "bujur": quake.get("Bujur", ""),
                "wilayah": quake.get("Wilayah", ""),
                "potensi": quake.get("Potensi", ""),
                "dirasakan": dirasakan_text,
                "shakemap": quake.get("Shakemap", ""),
                "coordinates": f"{quake.get('Lintang', '')},{quake.get('Bujur', '')}",
                "mmi_scale": mmi_scale
            }
        else:
            return {"error": "Invalid data structure from BMKG autogempa API"}
            
    except requests.exceptions.RequestException as e:
        return {"error": f"Failed to fetch latest earthquake: {str(e)}"}
    except Exception as e:
        return {"error": f"Unexpected error: {str(e)}"}


def fetch_felt_earthquakes() -> list:
    try:
        url = "https://data.bmkg.go.id/DataMKG/TEWS/gempadirasakan.xml"
        resp = requests.get(url, timeout=15)
        resp.raise_for_status()
        
        import xml.etree.ElementTree as ET
        root = ET.fromstring(resp.content)
        
        earthquakes = []
        for gempa in root.findall('gempa'):
            dirasakan_text = gempa.find('Dirasakan').text if gempa.find('Dirasakan') is not None else "N/A"
            mmi_scale = extract_mmi_scale(dirasakan_text)
            
            earthquake_data = {
                "tanggal": gempa.find('Tanggal').text if gempa.find('Tanggal') is not None else "N/A",
                "jam": gempa.find('Jam').text if gempa.find('Jam') is not None else "N/A",
                "datetime": gempa.find('DateTime').text if gempa.find('DateTime') is not None else "N/A",
                "magnitude": gempa.find('Magnitude').text if gempa.find('Magnitude') is not None else "N/A",
                "kedalaman": gempa.find('Kedalaman').text if gempa.find('Kedalaman') is not None else "N/A",
                "lintang": gempa.find('Lintang').text if gempa.find('Lintang') is not None else "N/A",
                "bujur": gempa.find('Bujur').text if gempa.find('Bujur') is not None else "N/A",
                "wilayah": gempa.find('Wilayah').text if gempa.find('Wilayah') is not None else "N/A",
                "potensi": gempa.find('Potensi').text if gempa.find('Potensi') is not None else "N/A",
                "dirasakan": dirasakan_text,
                "mmi_scale": mmi_scale,
                "shakemap": gempa.find('Shakemap').text if gempa.find('Shakemap') is not None else "N/A",
                "coordinates": gempa.find('point/coordinates').text if gempa.find('point/coordinates') is not None else "N/A"
            }
            earthquakes.append(earthquake_data)
        
        return earthquakes
        
    except requests.exceptions.RequestException as e:
        return [{"error": f"Failed to fetch felt earthquakes: {str(e)}"}]
    except ET.ParseError as e:
        return [{"error": f"Failed to parse felt earthquakes XML: {str(e)}"}]
    except Exception as e:
        return [{"error": f"Unexpected error: {str(e)}"}]


def extract_mmi_scale(dirasakan_text):
    if not dirasakan_text or dirasakan_text == "N/A":
        return {
            "scale": "N/A",
            "description": "Tidak ada informasi intensitas",
            "locations": []
        }
    
    try:
        import re
        
        mmi_pattern = r'\b([IVX]+)\s*-\s*([IVX]+)\b|\b([IVX]+)\b'
        matches = re.findall(mmi_pattern, dirasakan_text)
        
        if not matches:
            return {
                "scale": "N/A",
                "description": "Tidak dapat menentukan skala MMI",
                "locations": []
            }
        
        locations = []
        scale_ranges = []
        
        for match in matches:
            if match[0] and match[1]:  # Range format (e.g., "III - IV")
                scale_ranges.append(f"{match[0]} - {match[1]}")
            elif match[2]:  # Single scale (e.g., "II")
                scale_ranges.append(match[2])
        
        clean_text = dirasakan_text
        for scale_range in scale_ranges:
            clean_text = clean_text.replace(scale_range, "").strip()
        
        location_parts = [part.strip() for part in clean_text.split(',') if part.strip()]
        locations = [loc for loc in location_parts if loc and not re.match(r'^[IVX\s-]+$', loc)]
        
        primary_scale = scale_ranges[0] if scale_ranges else "N/A"
        
        mmi_description = get_mmi_description(primary_scale)
        
        return {
            "scale": primary_scale,
            "description": mmi_description,
            "locations": locations,
            "all_scales": scale_ranges
        }
        
    except Exception as e:
        return {
            "scale": "N/A",
            "description": f"Error parsing MMI: {str(e)}",
            "locations": []
        }


def get_mmi_description(mmi_scale):
    mmi_descriptions = {
        "I": "Tidak dirasakan",
        "II": "Dirasakan oleh beberapa orang",
        "III": "Dirasakan nyata dalam rumah",
        "IV": "Dirasakan oleh banyak orang dalam rumah",
        "V": "Dirasakan oleh hampir semua orang",
        "VI": "Dirasakan oleh semua orang",
        "VII": "Semua orang keluar rumah",
        "VIII": "Kerusakan ringan pada bangunan",
        "IX": "Kerusakan sedang pada bangunan",
        "X": "Kerusakan berat pada bangunan",
        "XI": "Hampir semua bangunan runtuh",
        "XII": "Kerusakan total"
    }
    
    if " - " in mmi_scale:
        parts = mmi_scale.split(" - ")
        if len(parts) == 2:
            start_desc = mmi_descriptions.get(parts[0].strip(), "Tidak diketahui")
            end_desc = mmi_descriptions.get(parts[1].strip(), "Tidak diketahui")
            return f"{start_desc} hingga {end_desc}"
    
    return mmi_descriptions.get(mmi_scale.strip(), "Tidak diketahui")


def fetch_weather_by_coordinates(lat: float, lon: float) -> dict:
    try:
        location_service = get_location_service()
        nearest_location = location_service.find_nearest_location(lat, lon)
        
        if nearest_location:
            weather_data = fetch_weather_by_adm4(nearest_location)
            return weather_data
        else:
            return {"error": "No weather station found near this location"}
            
    except Exception as e:
        return {"error": f"Failed to fetch weather by coordinates: {str(e)}"}


def get_user_location_weather(lat: float, lon: float) -> dict:
    try:
        weather_data = fetch_weather_by_coordinates(lat, lon)
        
        if weather_data and not weather_data.get("error"):
            location_service = get_location_service()
            location_name = location_service.get_location_name_by_coordinates(lat, lon)
            
            location_code = location_service.find_nearest_location(lat, lon)
            
            forecast_data = None
            if location_code:
                forecast_response = fetch_weather_forecast_by_adm4(location_code)
                if forecast_response.get("success") and forecast_response.get("forecast_data"):
                    forecast_raw = forecast_response["forecast_data"]
                    today_forecast = get_forecast_for_day(forecast_raw, 0)
                    tomorrow_forecast = get_forecast_for_day(forecast_raw, 1)
                    day_after_tomorrow_forecast = get_forecast_for_day(forecast_raw, 2)
                    
                    forecast_data = {
                        "today": today_forecast,
                        "tomorrow": tomorrow_forecast,
                        "day_after_tomorrow": day_after_tomorrow_forecast
                    }
            
            return {
                "success": True,
                "location": location_name or "Lokasi Anda",
                "kodewilayah_adm4": location_code or "",
                "coordinates": {"lat": lat, "lon": lon},
                "temp": weather_data.get("temp", "28"),
                "condition": weather_data.get("condition", "Berawan"),
                "icon": weather_data.get("icon", "cloud"),
                "humidity": weather_data.get("humidity", "75"),
                "wind_speed": weather_data.get("wind_speed", "10"),
                "wind_direction": weather_data.get("wind_direction", "Timur"),
                "time": get_current_time(),
                "timezone": get_timezone_by_coordinates(lat, lon),
                "forecast": forecast_data
            }
        else:
            return {
                "success": False,
                "location": "Lokasi Anda",
                "coordinates": {"lat": lat, "lon": lon},
                "temp": "28",
                "condition": "Berawan",
                "icon": "cloud",
                "humidity": "75",
                "wind_speed": "10",
                "wind_direction": "Timur",
                "time": get_current_time(),
                "timezone": get_timezone_by_coordinates(lat, lon),
                "error": weather_data.get("error", "Unable to fetch weather data")
            }
            
    except Exception as e:
        return {
            "success": False,
            "location": "Lokasi Anda",
            "coordinates": {"lat": lat, "lon": lon},
            "temp": "28",
            "condition": "Berawan",
            "icon": "cloud",
            "humidity": "75",
            "wind_speed": "10",
            "wind_direction": "Timur",
            "time": get_current_time(),
            "timezone": "WIB",
            "error": f"Failed to get weather data: {str(e)}"
        }


def get_current_time() -> str:
    """Get current time in HH.MM format"""
    from datetime import datetime
    now = datetime.now()
    return now.strftime("%H.%M")


def get_timezone_by_coordinates(lat: float, lon: float) -> str:
    """Determine timezone based on coordinates"""
    if lon < 108:  # Western Indonesia
        return "WIB"
    elif lon < 120:  # Central Indonesia
        return "WITA"
    else:  # Eastern Indonesia
        return "WIT"


def fetch_earthquake_statistics() -> dict:
    """Fetch earthquake statistics for admin dashboard"""
    try:
        recent_earthquakes = fetch_recent_earthquakes()
        
        felt_earthquakes = fetch_felt_earthquakes()
        
        major_earthquakes = []
        if recent_earthquakes and not recent_earthquakes[0].get("error"):
            for eq in recent_earthquakes:
                try:
                    magnitude = float(eq.get("magnitude", "0"))
                    if magnitude >= 5.0:
                        major_earthquakes.append(eq)
                except (ValueError, TypeError):
                    continue
        
        stats = {
            "total_recent": len(recent_earthquakes) if recent_earthquakes and not recent_earthquakes[0].get("error") else 0,
            "total_felt": len(felt_earthquakes) if felt_earthquakes and not felt_earthquakes[0].get("error") else 0,
            "total_major": len(major_earthquakes),
            "felt_earthquakes": felt_earthquakes[:15] if felt_earthquakes and not felt_earthquakes[0].get("error") else [],
            "major_earthquakes": major_earthquakes[:15],
            "magnitude_distribution": calculate_magnitude_distribution(recent_earthquakes),
            "monthly_stats": calculate_monthly_stats(recent_earthquakes),
            "depth_distribution": calculate_depth_distribution(recent_earthquakes),
            "daily_chart_data": calculate_daily_earthquake_chart_data(recent_earthquakes, felt_earthquakes),
            "monthly_chart_data": calculate_monthly_earthquake_chart_data(recent_earthquakes, felt_earthquakes)
        }
        
        return stats
        
    except Exception as e:
        return {
            "error": f"Failed to fetch earthquake statistics: {str(e)}",
            "total_recent": 0,
            "total_felt": 0,
            "total_major": 0,
            "recent_earthquakes": [],
            "felt_earthquakes": [],
            "major_earthquakes": [],
            "magnitude_distribution": {},
            "monthly_stats": {},
            "depth_distribution": {},
            "daily_chart_data": {"labels": [], "total_earthquakes": [], "major_earthquakes": []},
            "monthly_chart_data": {"labels": [], "total_earthquakes": [], "major_earthquakes": []}
        }


def calculate_magnitude_distribution(earthquakes: list) -> dict:
    """Calculate magnitude distribution from earthquake data"""
    distribution = {
        "1-1.9": 0,
        "2-2.9": 0,
        "3-3.9": 0,
        "4-4.9": 0,
        "5-5.9": 0,
        "6-6.9": 0,
        "7+": 0
    }
    
    if not earthquakes or earthquakes[0].get("error"):
        return distribution
    
    for eq in earthquakes:
        try:
            magnitude = float(eq.get("magnitude", "0"))
            if 1 <= magnitude < 2:
                distribution["1-1.9"] += 1
            elif 2 <= magnitude < 3:
                distribution["2-2.9"] += 1
            elif 3 <= magnitude < 4:
                distribution["3-3.9"] += 1
            elif 4 <= magnitude < 5:
                distribution["4-4.9"] += 1
            elif 5 <= magnitude < 6:
                distribution["5-5.9"] += 1
            elif 6 <= magnitude < 7:
                distribution["6-6.9"] += 1
            elif magnitude >= 7:
                distribution["7+"] += 1
        except (ValueError, TypeError):
            continue
    
    return distribution


def calculate_monthly_stats(earthquakes: list) -> dict:
    """Calculate monthly earthquake statistics"""
    monthly_stats = {}
    
    if not earthquakes or earthquakes[0].get("error"):
        return monthly_stats
    
    for eq in earthquakes:
        try:
            datetime_str = eq.get("datetime", "")
            if datetime_str and datetime_str != "N/A":
                from datetime import datetime
                dt = datetime.strptime(datetime_str, "%Y-%m-%d %H:%M:%S")
                month_key = dt.strftime("%Y-%m")
                
                if month_key not in monthly_stats:
                    monthly_stats[month_key] = 0
                monthly_stats[month_key] += 1
        except (ValueError, TypeError):
            continue
    
    return monthly_stats


def calculate_depth_distribution(earthquakes: list) -> dict:
    distribution = {
        "0-10": 0,
        "10-30": 0,
        "30-70": 0,
        "70-300": 0,
        "300+": 0
    }
    
    if not earthquakes or earthquakes[0].get("error"):
        return distribution
    
    for eq in earthquakes:
        try:
            kedalaman = eq.get("kedalaman", "0 km")
            depth_str = kedalaman.replace(" km", "").strip()
            depth = float(depth_str)
            
            if 0 <= depth < 10:
                distribution["0-10"] += 1
            elif 10 <= depth < 30:
                distribution["10-30"] += 1
            elif 30 <= depth < 70:
                distribution["30-70"] += 1
            elif 70 <= depth < 300:
                distribution["70-300"] += 1
            elif depth >= 300:
                distribution["300+"] += 1
        except (ValueError, TypeError):
            continue
    
    return distribution


def calculate_daily_earthquake_chart_data(recent_earthquakes: list, felt_earthquakes: list) -> dict:
    from datetime import datetime, timedelta
    
    current_date = datetime.now()
    days_data = []
    
    for i in range(7):
        day_date = current_date - timedelta(days=i)
        day_name = day_date.strftime("%d/%m")
        days_data.append(day_name)
    
    days_data.reverse()
    
    total_earthquakes = [0] * 7
    major_earthquakes = [0] * 7
    
    all_earthquakes = []
    
    if recent_earthquakes and not recent_earthquakes[0].get("error"):
        all_earthquakes.extend(recent_earthquakes)
    
    if felt_earthquakes and not felt_earthquakes[0].get("error"):
        all_earthquakes.extend(felt_earthquakes)
    
    processed_earthquakes = set()
    
    for eq in all_earthquakes:
        try:
            datetime_str = eq.get("datetime", "")
            magnitude_str = eq.get("magnitude", "0")
            wilayah = eq.get("wilayah", "")
            
            if datetime_str and datetime_str != "N/A":
                try:
                    if 'T' in datetime_str:
                        eq_date = datetime.fromisoformat(datetime_str.replace('Z', '+00:00'))
                    else:
                        eq_date = datetime.strptime(datetime_str, "%Y-%m-%d %H:%M:%S")
                except ValueError:
                    continue
                
                days_ago = (current_date.date() - eq_date.date()).days
                
                if 0 <= days_ago < 7:
                    eq_id = f"{datetime_str}_{magnitude_str}_{wilayah}"
                    
                    if eq_id not in processed_earthquakes:
                        processed_earthquakes.add(eq_id)
                        total_earthquakes[6-days_ago] += 1
                        
                        magnitude = float(magnitude_str)
                        if magnitude >= 5.0:
                            major_earthquakes[6-days_ago] += 1
        except (ValueError, TypeError):
            continue
    
    return {
        "labels": days_data,
        "total_earthquakes": total_earthquakes,
        "major_earthquakes": major_earthquakes
    }


def calculate_monthly_earthquake_chart_data(recent_earthquakes: list, felt_earthquakes: list) -> dict:
    from datetime import datetime, timedelta
    import calendar
    
    current_date = datetime.now()
    months_data = []
    
    for i in range(7):
        month_date = current_date - timedelta(days=30*i)
        month_name = calendar.month_abbr[month_date.month]
        months_data.append(month_name)
    
    months_data.reverse()
    
    total_earthquakes = [0] * 7
    major_earthquakes = [0] * 7
    
    all_earthquakes = []
    
    if recent_earthquakes and not recent_earthquakes[0].get("error"):
        all_earthquakes.extend(recent_earthquakes)
    
    if felt_earthquakes and not felt_earthquakes[0].get("error"):
        all_earthquakes.extend(felt_earthquakes)
    
    processed_earthquakes = set()
    
    for eq in all_earthquakes:
        try:
            datetime_str = eq.get("datetime", "")
            magnitude_str = eq.get("magnitude", "0")
            wilayah = eq.get("wilayah", "")
            
            if datetime_str and datetime_str != "N/A":
                try:
                    if 'T' in datetime_str:
                        eq_date = datetime.fromisoformat(datetime_str.replace('Z', '+00:00'))
                    else:
                        eq_date = datetime.strptime(datetime_str, "%Y-%m-%d %H:%M:%S")
                except ValueError:
                    continue
                
                months_ago = (current_date.year - eq_date.year) * 12 + (current_date.month - eq_date.month)
                
                if 0 <= months_ago < 7:
                    eq_id = f"{datetime_str}_{magnitude_str}_{wilayah}"
                    
                    if eq_id not in processed_earthquakes:
                        processed_earthquakes.add(eq_id)
                        total_earthquakes[6-months_ago] += 1
                        
                        magnitude = float(magnitude_str)
                        if magnitude >= 5.0:
                            major_earthquakes[6-months_ago] += 1
        except (ValueError, TypeError):
            continue
    
    return {
        "labels": months_data,
        "total_earthquakes": total_earthquakes,
        "major_earthquakes": major_earthquakes
    }
