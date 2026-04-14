from flask import Blueprint, render_template, request, jsonify
from flask_login import current_user
from ..services.bmkg import fetch_weather_by_location, get_major_cities_weather, get_location_weather, get_user_location_weather
from ..services.location import get_location_suggestions
from ..utils.logging import log_activity
from ..models import EarthquakeRecord

public_bp = Blueprint("public", __name__)


@public_bp.route("/")
def home():
    try:
        latest_approved = EarthquakeRecord.query.filter_by(is_approved=True).order_by(EarthquakeRecord.fetched_at.desc()).first()
        
        earthquake_data = None
        
        if latest_approved and latest_approved.data_json:
            try:
                import json
                parsed_data = json.loads(latest_approved.data_json) if isinstance(latest_approved.data_json, str) else latest_approved.data_json
                
                earthquake_data = {
                    'magnitude': latest_approved.magnitude,
                    'tanggal': parsed_data.get('tanggal', ''),
                    'jam': parsed_data.get('jam', ''),
                    'wilayah': parsed_data.get('wilayah', latest_approved.location),
                    'kedalaman': parsed_data.get('kedalaman', f"{latest_approved.depth_km} km"),
                    'lintang': parsed_data.get('lintang', ''),
                    'bujur': parsed_data.get('bujur', ''),
                    'dirasakan': parsed_data.get('dirasakan', ''),
                    'potensi': parsed_data.get('potensi', ''),
                    'shakemap': parsed_data.get('shakemap', ''),
                    'mmi_scale': parsed_data.get('mmi_scale', {}),
                    'error': False
                }
                
                print(f"[HOME ROUTE] Earthquake data created:")
                print(f"  Magnitude: {earthquake_data['magnitude']}")
                print(f"  Wilayah: {earthquake_data['wilayah']}")
                print(f"  Error: {earthquake_data['error']}")
                
            except Exception as parse_error:
                import logging
                logging.error(f"Error parsing earthquake data: {parse_error}")
                print(f"[HOME ROUTE] Error parsing: {parse_error}")
                pass
        
        if earthquake_data is None:
            print(f"[HOME ROUTE] No earthquake data to display")
        else:
            print(f"[HOME ROUTE] Sending earthquake data to template")
        
        try:
            cities_weather = get_major_cities_weather()
        except Exception as weather_error:
            print(f"[HOME ROUTE] Error fetching weather: {weather_error}")
            cities_weather = []
        
        return render_template("public/user_dashboard.html", quakes=earthquake_data, cities_weather=cities_weather)
    except Exception as e:
        fallback_quakes = None
        fallback_cities = []
        return render_template("public/user_dashboard.html", quakes=fallback_quakes, cities_weather=fallback_cities)


@public_bp.route("/api/earthquake/latest-published", methods=["GET"])
def api_latest_published_earthquake():
    """Return latest earthquake that has been published/approved by staff (petugas/admin)."""
    try:
        latest = (
            EarthquakeRecord.query.filter_by(is_approved=True)
            .order_by(EarthquakeRecord.approved_at.desc().nullslast(), EarthquakeRecord.fetched_at.desc())
            .first()
        )

        if not latest:
            return jsonify({"ok": True, "earthquake": None})

        import json

        parsed = {}
        if latest.data_json:
            try:
                parsed = json.loads(latest.data_json) if isinstance(latest.data_json, str) else latest.data_json
            except Exception:
                parsed = {}

        published_at = latest.approved_at or latest.fetched_at

        payload = {
            "id": latest.id,
            "magnitude": latest.magnitude,
            "wilayah": parsed.get("wilayah", latest.location),
            "tanggal": parsed.get("tanggal", ""),
            "jam": parsed.get("jam", ""),
            "kedalaman": parsed.get("kedalaman", f"{latest.depth_km} km" if latest.depth_km else ""),
            "lintang": parsed.get("lintang", ""),
            "bujur": parsed.get("bujur", ""),
            "dirasakan": parsed.get("dirasakan", ""),
            "potensi": parsed.get("potensi", ""),
            "shakemap": parsed.get("shakemap", ""),
            "published_at": published_at.isoformat() if published_at else None,
        }

        return jsonify({"ok": True, "earthquake": payload})
    except Exception as e:
        return jsonify({"ok": False, "error": str(e)}), 500


@public_bp.route("/cuaca")
def cuaca():
    location_code = request.args.get('code', '')
    location_name = request.args.get('location', '')
    
    return render_template("public/cuaca.html", 
                         initial_code=location_code,
                         initial_location=location_name)


@public_bp.route("/api/weather/location", methods=["POST"])
def get_weather_by_location():
    """API endpoint untuk mendapatkan cuaca berdasarkan koordinat GPS"""
    try:
        data = request.get_json()
        lat = float(data.get('lat', 0))
        lon = float(data.get('lon', 0))
        
        if lat == 0 and lon == 0:
            return jsonify({"error": "Invalid coordinates"}), 400
        
        weather_data = get_user_location_weather(lat, lon)
        return jsonify(weather_data)
        
    except Exception as e:
        return jsonify({"error": f"Failed to get weather data: {str(e)}"}), 500

@public_bp.route("/test-locations", methods=["GET"])
def test_locations():
    """Test endpoint to check if location data is loaded correctly"""
    try:
        from ..services.location import get_location_service
        location_service = get_location_service()
        
        total_locations = len(location_service.admin_hierarchy)
        adm4_locations = len(location_service.locations_cache)
        
        test_results = location_service.search_locations_autocomplete("jak", limit=5)
        
        return jsonify({
            "status": "success",
            "total_locations": total_locations,
            "adm4_locations": adm4_locations,
            "test_search_results": test_results,
            "sample_data": {
                "first_5_adm4": list(location_service.locations_cache.items())[:5],
                "first_5_all": list(location_service.admin_hierarchy.items())[:5]
            }
        })
    except Exception as e:
        return jsonify({
            "status": "error",
            "error": str(e)
        })

@public_bp.route("/search-locations", methods=["GET"])
def search_locations():
    query = request.args.get('q', '').strip()
    
    print(f"Search locations request for query: '{query}'")
    
    if len(query) < 3:
        print("Query too short, returning empty results")
        return jsonify([])
    
    try:
        from ..services.location import get_location_service
        location_service = get_location_service()
        results = location_service.search_locations_autocomplete(query, limit=20)
        print(f"Found {len(results)} results for query '{query}'")
        print(f"First few results: {results[:3] if results else 'None'}")
        return jsonify(results)
    except Exception as e:
        print(f"Error searching locations: {str(e)}")
        return jsonify([])

@public_bp.route("/search-weather", methods=["POST"])
def search_weather():
    """Get weather data for a specific location"""
    try:
        data = request.get_json()
        location_name = data.get('location', '').strip()
        location_code = data.get('code', '').strip()
        
        print(f"Search weather request for: {location_name}, code: {location_code}")
        
        if not location_name:
            return jsonify({'error': 'Nama lokasi tidak boleh kosong'})
        
        if location_code:
            final_code = location_code
            print(f"Using provided code: {final_code}")
        else:
            from ..services.location import get_location_service
            location_service = get_location_service()
            final_code = location_service.get_location_code_by_name(location_name)
            print(f"Found location code: {final_code}")
        
        if not final_code:
            return jsonify({'error': f'Lokasi "{location_name}" tidak ditemukan'})
        
        from ..services.bmkg import fetch_weather_by_adm4, fetch_weather_forecast_by_adm4, get_forecast_for_day
        weather_data = fetch_weather_by_adm4(final_code)
        
        print(f"Weather data response: {weather_data}")
        
        if weather_data.get('success') or 'temp' in weather_data:
            # Fetch forecast data
            forecast_data = None
            try:
                forecast_response = fetch_weather_forecast_by_adm4(final_code)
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
            except Exception as forecast_error:
                print(f"Error fetching forecast: {forecast_error}")
            
            return jsonify({
                'location_name': location_name,
                'kodewilayah_adm4': final_code,
                'temp': weather_data.get('temp'),
                'condition': weather_data.get('condition'),
                'humidity': weather_data.get('humidity'),
                'wind_speed': weather_data.get('wind_speed'),
                'wind_direction': weather_data.get('wind_direction'),
                'icon': weather_data.get('icon'),
                'forecast': forecast_data
            })
        else:
            return jsonify({'error': 'Tidak dapat mengambil data cuaca'})
            
    except Exception as e:
        print(f"Error getting weather for location: {str(e)}")
        return jsonify({'error': 'Terjadi kesalahan saat mengambil data cuaca'})


@public_bp.route("/gempa")
def gempa():
    """Halaman gempa bumi dengan data yang sudah diproses petugas (TIDAK menggunakan API BMKG)"""
    try:
        latest_earthquake = None
        latest_eq = EarthquakeRecord.query.filter_by(is_approved=True).order_by(EarthquakeRecord.fetched_at.desc()).first()
        
        if latest_eq:
            try:
                import json
                data_json = json.loads(latest_eq.data_json) if isinstance(latest_eq.data_json, str) else latest_eq.data_json
                latest_earthquake = {
                    'id': latest_eq.id,
                    'magnitude': latest_eq.magnitude,
                    'location': latest_eq.location,
                    'depth_km': latest_eq.depth_km,
                    'latitude': latest_eq.latitude,
                    'longitude': latest_eq.longitude,
                    'fetched_at': latest_eq.fetched_at,
                    'data_json': data_json,
                    **data_json  # Spread the data
                }
            except Exception as parse_error:
                pass
        
        approved_earthquakes = EarthquakeRecord.query.filter_by(is_approved=True).order_by(EarthquakeRecord.fetched_at.desc()).limit(15).all()
        
        felt_earthquakes = []
        major_earthquakes = []
        
        all_earthquakes = []
        
        for eq in approved_earthquakes:
            try:
                import json
                data_json = json.loads(eq.data_json) if isinstance(eq.data_json, str) else eq.data_json
                all_earthquakes.append(data_json)
            except Exception as parse_err:
                print(f"Error parsing earthquake for classification: {parse_err}")
                continue
        
        for eq_data in all_earthquakes:
            try:
                magnitude = float(eq_data.get('magnitude', 0)) if eq_data.get('magnitude') else 0
                dirasakan = eq_data.get('dirasakan', '')
                
                if dirasakan and dirasakan != 'N/A' and dirasakan.strip():
                    felt_earthquakes.append(eq_data)
                
                if magnitude >= 5.0:
                    major_earthquakes.append(eq_data)
                    
            except Exception as e:
                print(f"Error classifying earthquake: {e}")
                continue
        
        felt_earthquakes = felt_earthquakes[:10]
        major_earthquakes = major_earthquakes[:10]
        
        return render_template("public/gempa.html", 
                             latest_earthquake=latest_earthquake,
                             recent_earthquakes=all_earthquakes[:15],
                             felt_earthquakes=felt_earthquakes,
                             major_earthquakes=major_earthquakes)
    except Exception as e:
        print(f"Error in gempa route: {e}")
        fallback_data = {
            "latest_earthquake": None,
            "recent_earthquakes": [],
            "felt_earthquakes": [],
            "major_earthquakes": []
        }
        return render_template("public/gempa.html", **fallback_data)


@public_bp.route("/cuaca-detail")
def cuaca_detail():
    location = request.args.get("lokasi") or request.args.get("location") or "jakarta"
    weather = fetch_weather_by_location(location)
    return render_template("public/cuaca.html", weather=weather, location=location)




@public_bp.route("/geolocate", methods=["POST"]) 
def geolocate():
    data = request.get_json(silent=True) or {}
    lat = data.get("lat")
    lon = data.get("lon")
    if lat is None or lon is None:
        return jsonify({"error": "lat/lon required"}), 400
    
    nearest_location = find_nearest_major_city(float(lat), float(lon))
    
    log_activity("geolocate", details=f"lat={lat}, lon={lon}, nearest={nearest_location}", user_id=getattr(current_user, "id", None))
    
    return jsonify({
        "ok": True, 
        "lat": lat, 
        "lon": lon,
        "nearest_location": nearest_location,
        "message": f"Lokasi terdeteksi mendekati {nearest_location}"
    })




@public_bp.route("/peringatan-cuaca")
def weather_warning():
    """Halaman peringatan dini cuaca"""
    return render_template("public/weather_warning.html")


@public_bp.route("/api/weather-warnings", methods=["GET"])
def api_weather_warnings():
    """API endpoint untuk mendapatkan data peringatan dini cuaca dari RSS feed"""
    try:
        from ..services.weather_warning import weather_warning_service
        data = weather_warning_service.get_active_warnings()
        return jsonify(data)
    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'Failed to fetch weather warnings: {str(e)}',
            'warnings': []
        }), 500


@public_bp.route("/api/weather-warning/<cap_code>", methods=["GET"])
def api_weather_warning_detail(cap_code):
    """API endpoint untuk mendapatkan detail peringatan dini cuaca berdasarkan CAP code"""
    try:
        from ..services.weather_warning import weather_warning_service
        data = weather_warning_service.fetch_cap_detail(cap_code)
        return jsonify(data)
    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'Failed to fetch weather warning detail: {str(e)}',
            'data': {}
        }), 500


@public_bp.route("/api/province-suggestions", methods=["GET"])
def api_province_suggestions():
    """API endpoint untuk mendapatkan suggestion provinsi berdasarkan query minimal 3 karakter"""
    try:
        from ..services.weather_warning import weather_warning_service
        
        query = request.args.get('q', '').strip()
        
        if len(query) < 3:
            return jsonify({'suggestions': []})
        
        # Get active warnings to extract available provinces
        warnings_data = weather_warning_service.get_active_warnings()
        
        if not warnings_data.get('success'):
            return jsonify({'suggestions': []})
        
        warnings = warnings_data.get('warnings', [])
        
        # Extract unique provinces from warnings
        unique_provinces = []
        seen_provinces = set()
        
        for warning in warnings:
            province = warning.get('province', '').strip()
            if province and province not in seen_provinces:
                # Check if province matches query (case insensitive)
                if query.lower() in province.lower():
                    unique_provinces.append({
                        'name': province,
                        'display': province
                    })
                    seen_provinces.add(province)
        
        # Sort alphabetically
        unique_provinces.sort(key=lambda x: x['name'].lower())
        
        # Limit to 10 suggestions
        limited_suggestions = unique_provinces[:10]
        
        # If no suggestions found, return "Tidak ditemukan" message
        if not limited_suggestions and len(query) >= 3:
            return jsonify({'suggestions': [{'name': '', 'display': 'Tidak ditemukan'}]})
        
        return jsonify({'suggestions': limited_suggestions})
        
    except Exception as e:
        return jsonify({'suggestions': []}), 500


@public_bp.route("/edukasi")
def edukasi():
    """Halaman edukasi gempa bumi dan tsunami"""
    return render_template("public/edukasi.html")


def find_nearest_major_city(lat: float, lon: float) -> str:
    """Find nearest major city based on coordinates (simplified)"""
    cities = {
        "Jakarta": (-6.2088, 106.8456),
        "Bandung": (-6.9175, 107.6191),
        "Surabaya": (-7.2575, 112.7521),
        "Medan": (3.5952, 98.6722),
        "Yogyakarta": (-7.7956, 110.3695),
        "Semarang": (-6.9667, 110.4167),
        "Makassar": (-5.1477, 119.4327),
        "Palembang": (-2.9909, 104.7565),
        "Denpasar": (-8.6500, 115.2167),
        "Manado": (1.4748, 124.8421),
    }
    
    min_distance = float('inf')
    nearest_city = "Jakarta"  # Default
    
    for city, (city_lat, city_lon) in cities.items():
        distance = ((lat - city_lat) ** 2 + (lon - city_lon) ** 2) ** 0.5
        if distance < min_distance:
            min_distance = distance
            nearest_city = city
    
    return nearest_city