import phonenumbers
from phonenumbers import geocoder, carrier, timezone
import folium
import os
from geopy.geocoders import Nominatim
import json

def track_phone_number(number: str):
    """
    Track a specific phone number's region, carrier, and city-level coordinates.
    """
    try:
        # Parse the phone number
        parsed_number = phonenumbers.parse(number)
        
        # Validate
        if not phonenumbers.is_valid_number(parsed_number):
            return {"error": "Invalid phone number.", "success": False}
        
        # Get basic info
        location = geocoder.description_for_number(parsed_number, "en")
        service_provider = carrier.name_for_number(parsed_number, "en")
        timezones = timezone.time_zones_for_number(parsed_number)
        
        # Find coordinates for the location (City/Region)
        geolocator = Nominatim(user_agent="HexStrikePhoneTracker")
        geo_location = geolocator.geocode(location)
        
        results = {
            "success": True,
            "number": number,
            "parsed_e164": phonenumbers.format_number(parsed_number, phonenumbers.PhoneNumberFormat.E164),
            "location": location,
            "carrier": service_provider if service_provider else "Unknown/Multiple",
            "timezones": list(timezones),
            "coordinates": {
                "latitude": geo_location.latitude if geo_location else None,
                "longitude": geo_location.longitude if geo_location else None
            }
        }
        
        # Generate Map
        if geo_location:
            m = folium.Map(location=[geo_location.latitude, geo_location.longitude], zoom_start=11)
            folium.Marker([geo_location.latitude, geo_location.longitude], 
                          popup=f"Approximate Location: {location}",
                          icon=folium.Icon(color='red', icon='info-sign')).add_to(m)
            
            map_name = "phone_location_map.html"
            m.save(map_name)
            results["map_file"] = map_name
            results["map_path"] = os.path.abspath(map_name)
            
        return results

    except Exception as e:
        return {"error": str(e), "success": False}

if __name__ == "__main__":
    import sys
    if len(sys.argv) < 2:
        print("Usage: python phone_tracker.py <phone_number>")
        sys.exit(1)
        
    target_number = sys.argv[1]
    data = track_phone_number(target_number)
    print(json.dumps(data, indent=2))
