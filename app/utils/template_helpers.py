import json

def from_json(json_string):
    try:
        if isinstance(json_string, str):
            return json.loads(json_string)
        return json_string
    except (json.JSONDecodeError, TypeError):
        return {}

def get_magnitude_class(magnitude_str):
    try:
        if not magnitude_str or magnitude_str == "N/A":
            return "magnitude-low"
        
        magnitude = float(magnitude_str)
        
        if magnitude >= 7.0:
            return "magnitude-high"
        elif magnitude >= 5.0:
            return "magnitude-medium"
        else:
            return "magnitude-low"
    except (ValueError, TypeError):
        return "magnitude-low"


def format_earthquake_time(datetime_str):
    if not datetime_str or datetime_str == "N/A":
        return "N/A"
    
    try:
        from datetime import datetime
        dt = datetime.fromisoformat(datetime_str.replace('Z', '+00:00'))
        return dt.strftime('%d %B %Y, %H:%M:%S WIB')
    except:
        return datetime_str


def get_earthquake_intensity(magnitude_str):
    try:
        if not magnitude_str or magnitude_str == "N/A":
            return "Tidak diketahui"
        
        magnitude = float(magnitude_str)
        
        if magnitude >= 8.0:
            return "Sangat Besar"
        elif magnitude >= 7.0:
            return "Besar"
        elif magnitude >= 6.0:
            return "Kuat"
        elif magnitude >= 5.0:
            return "Sedang"
        elif magnitude >= 4.0:
            return "Ringan"
        else:
            return "Sangat Ringan"
    except (ValueError, TypeError):
        return "Tidak diketahui"


def parse_coordinates(lintang_str, bujur_str):
    try:
        if not lintang_str or not bujur_str or lintang_str == "N/A" or bujur_str == "N/A":
            return None, None
        
        lintang = float(lintang_str.split()[0])
        if "LS" in lintang_str:
            lintang = -lintang
        
        bujur = float(bujur_str.split()[0])
        if "BB" in bujur_str:
            bujur = -bujur
        
        return lintang, bujur
    except (ValueError, IndexError, AttributeError):
        return None, None


def get_map_center(lintang, bujur):
    if lintang is not None and bujur is not None:
        return [lintang, bujur]
    else:
        return [-2.0, 118.0]


def get_map_zoom_level(magnitude_str):
    try:
        if not magnitude_str or magnitude_str == "N/A":
            return 6
        
        magnitude = float(magnitude_str)
        
        if magnitude >= 7.0:
            return 8
        elif magnitude >= 5.0:
            return 7
        else:
            return 6
    except (ValueError, TypeError):
        return 6


def get_mmi_class(mmi_scale):
    if not mmi_scale or mmi_scale == "N/A":
        return "mmi-unknown"
    
    try:
        import re
        match = re.search(r'\b([IVX]+)\b', mmi_scale)
        if match:
            roman_numeral = match.group(1)
            mmi_value = roman_to_int(roman_numeral)
            
            if mmi_value >= 8:
                return "mmi-high"
            elif mmi_value >= 5:
                return "mmi-medium"
            else:
                return "mmi-low"
    except:
        pass
    
    return "mmi-unknown"


def roman_to_int(roman):
    roman_values = {'I': 1, 'V': 5, 'X': 10, 'L': 50, 'C': 100, 'D': 500, 'M': 1000}
    result = 0
    prev_value = 0
    
    for char in reversed(roman):
        value = roman_values.get(char, 0)
        if value < prev_value:
            result -= value
        else:
            result += value
        prev_value = value
    
    return result


def format_mmi_display(mmi_data):
    if not mmi_data or mmi_data.get("scale") == "N/A":
        return {
            "scale_display": "N/A",
            "description": "Tidak ada informasi intensitas",
            "locations_display": "",
            "has_data": False
        }
    
    scale = mmi_data.get("scale", "N/A")
    description = mmi_data.get("description", "Tidak diketahui")
    locations = mmi_data.get("locations", [])
    
    locations_display = ""
    if locations:
        if len(locations) == 1:
            locations_display = f"di {locations[0]}"
        elif len(locations) == 2:
            locations_display = f"di {locations[0]} dan {locations[1]}"
        else:
            locations_display = f"di {', '.join(locations[:-1])}, dan {locations[-1]}"
    
    return {
        "scale_display": scale,
        "description": description,
        "locations_display": locations_display,
        "has_data": True
    }
