import pandas as pd
import requests
from datetime import datetime
import pytz
import time
import json

# ALL 26 Andhra Pradesh districts with coordinates
districts = [
    {"name": "Anantapur", "lat": 14.68, "lon": 77.60},
    {"name": "Chittoor", "lat": 13.22, "lon": 79.10},
    {"name": "Tirupati", "lat": 13.63, "lon": 79.42},
    {"name": "Sri Sathya Sai", "lat": 14.13, "lon": 77.80},
    {"name": "YSR Kadapa", "lat": 14.47, "lon": 78.82},
    {"name": "Kurnool", "lat": 15.83, "lon": 78.05},
    {"name": "Nandyal", "lat": 15.48, "lon": 78.48},
    {"name": "Sri Balaji", "lat": 17.72, "lon": 83.30},
    {"name": "Annamayya", "lat": 14.25, "lon": 79.07},
    {"name": "Nellore", "lat": 14.45, "lon": 79.99},
    {"name": "Prakasam", "lat": 15.50, "lon": 79.50},
    {"name": "Bapatla", "lat": 15.90, "lon": 80.47},
    {"name": "Guntur", "lat": 16.30, "lon": 80.45},
    {"name": "Palnadu", "lat": 16.53, "lon": 79.80},
    {"name": "Krishna", "lat": 16.58, "lon": 80.65},
    {"name": "NTR", "lat": 16.51, "lon": 80.52},
    {"name": "Eluru", "lat": 16.70, "lon": 81.10},
    {"name": "West Godavari", "lat": 17.05, "lon": 81.78},
    {"name": "East Godavari", "lat": 17.00, "lon": 81.90},
    {"name": "Kakinada", "lat": 16.96, "lon": 82.25},
    {"name": "Konaseema", "lat": 16.54, "lon": 82.05},
    {"name": "Alluri Sitharama Raju", "lat": 17.69, "lon": 82.60},
    {"name": "Visakhapatnam", "lat": 17.69, "lon": 83.22},
    {"name": "Anakapalli", "lat": 17.69, "lon": 83.00},
    {"name": "Vizianagaram", "lat": 18.12, "lon": 83.40},
    {"name": "Srikakulam", "lat": 18.30, "lon": 83.90}
]

def get_weather_data(lat, lon):
    """Fetch weather data from Open-Meteo API"""
    url = "https://api.open-meteo.com/v1/forecast"
    params = {
        "latitude": lat,
        "longitude": lon,
        "current": "temperature_2m,relative_humidity_2m,rain",
        "hourly": "temperature_2m,precipitation_probability,rain",
        "forecast_days": 2,  # Get 2 days for better 24h forecast
        "timezone": "Asia/Kolkata"
    }
    
    try:
        response = requests.get(url, params=params, timeout=10)
        response.raise_for_status()
        return response.json()
    except Exception as e:
        print(f"  ⚠️ Error fetching data for lat={lat}, lon={lon}: {e}")
        return None

def get_next_24h_data(hourly_data, current_time_str):
    """Extract next 24 hours data from hourly forecast"""
    try:
        # Convert current time to datetime
        current_time = datetime.fromisoformat(current_time_str.replace('Z', '+00:00'))
        
        # Find index of current hour
        times = hourly_data['time']
        temp_idx = None
        for i, t in enumerate(times):
            forecast_time = datetime.fromisoformat(t.replace('Z', '+00:00'))
            if forecast_time >= current_time:
                temp_idx = i
                break
        
        if temp_idx is not None:
            # Get next 24 hours (current hour + next 23)
            end_idx = min(temp_idx + 24, len(times))
            temps = hourly_data['temperature_2m'][temp_idx:end_idx]
            rain_probs = hourly_data['precipitation_probability'][temp_idx:end_idx]
            
            return {
                'temps': temps,
                'rain_probs': rain_probs
            }
    except Exception as e:
        print(f"  ⚠️ Error processing time data: {e}")
    
    # Fallback: use first 24 hours
    return {
        'temps': hourly_data['temperature_2m'][:24],
        'rain_probs': hourly_data['precipitation_probability'][:24]
    }

def process_district_data():
    """Process weather data for all districts"""
    all_data = []
    
    print("\n" + "="*60)
    print(f"FETCHING WEATHER DATA FOR {len(districts)} DISTRICTS")
    print("="*60)
    
    successful_count = 0
    
    for i, district in enumerate(districts, 1):
        print(f"\n[{i}/{len(districts)}] Processing {district['name']}...")
        
        data = get_weather_data(district["lat"], district["lon"])
        
        if data:
            try:
                current_temp = data["current"]["temperature_2m"]
                current_humidity = data["current"]["relative_humidity_2m"]
                current_rain = data["current"].get("rain", 0)
                current_time = data["current"]["time"]
                
                # Get next 24h data
                next_24h = get_next_24h_data(data["hourly"], current_time)
                temps = next_24h['temps']
                rain_probs = next_24h['rain_probs']
                
                min_temp = min(temps) if temps else None
                max_temp = max(temps) if temps else None
                max_rain_prob = max(rain_probs) if rain_probs else 0
                
                # Get IST time
                ist = pytz.timezone('Asia/Kolkata')
                updated_at = datetime.now(ist).strftime("%Y-%m-%d %H:%M:%S")
                
                all_data.append({
                    "District": district["name"],
                    "Current Temp (°C)": round(current_temp, 1),
                    "Current Humidity (%)": int(current_humidity) if current_humidity else "N/A",
                    "24h Min Temp (°C)": round(min_temp, 1) if min_temp else "N/A",
                    "24h Max Temp (°C)": round(max_temp, 1) if max_temp else "N/A",
                    "Max Rain Prob (%)": int(max_rain_prob),
                    "Updated At (IST)": updated_at
                })
                
                successful_count += 1
                print(f"  ✓ Current: {round(current_temp, 1)}°C | Humidity: {current_humidity}% | Rain Prob: {max_rain_prob}%")
                
            except Exception as e:
                print(f"  ✗ Data processing error for {district['name']}: {e}")
        else:
            print(f"  ✗ Failed to get data for {district['name']}")
            
        # Small delay to avoid rate limiting
        if i < len(districts):
            time.sleep(0.3)
    
    print(f"\n✅ Successfully fetched data for {successful_count}/{len(districts)} districts")
    return pd.DataFrame(all_data)

def calculate_summary_stats(df):
    """Calculate state-wide min/max temperatures"""
    if df.empty or len(df) == 0:
        return {
            "state_min": "N/A", 
            "state_max": "N/A", 
            "rain_summary": "N/A",
            "total_districts": 0
        }
    
    # Filter out N/A values
    valid_temps = df[df["Current Temp (°C)"] != "N/A"]["Current Temp (°C)"]
    
    if len(valid_temps) > 0:
        state_min = valid_temps.min()
        state_max = valid_temps.max()
    else:
        state_min = state_max = "N/A"
    
    # Rain forecast summary
    rain_probs = df[df["Max Rain Prob (%)"] != "N/A"]["Max Rain Prob (%)"]
    
    if len(rain_probs) > 0:
        high_rain = (rain_probs > 70).sum()
        moderate_rain = ((rain_probs > 30) & (rain_probs <= 70)).sum()
        low_rain = (rain_probs <= 30).sum()
        
        rain_summary = f"{high_rain} districts high (>70%), {moderate_rain} moderate (30-70%), {low_rain} low (<30%)"
    else:
        rain_summary = "No rain data available"
    
    return {
        "state_min": round(state_min, 1) if state_min != "N/A" else "N/A",
        "state_max": round(state_max, 1) if state_max != "N/A" else "N/A",
        "rain_summary": rain_summary,
        "total_districts": len(df)
    }

def generate_html(df, summary):
    """Generate the HTML dashboard"""
    ist = pytz.timezone('Asia/Kolkata')
    current_time = datetime.now(ist).strftime("%a, %d %b %Y %I:%M:%S %p, IST")
    
    # Create HTML table rows
    table_rows = ""
    for _, row in df.iterrows():
        # Highlight row if high rain probability
        try:
            rain_prob = int(row['Max Rain Prob (%)']) if row['Max Rain Prob (%)'] != "N/A" else 0
            row_bg = 'style="background-color: #e8f4fd;"' if rain_prob > 70 else ''
        except:
            row_bg = ''
        
        table_rows += f"""
        <tr {row_bg}>
            <td>{row['District']}</td>
            <td>{row['Current Temp (°C)']}</td>
            <td>{row['Current Humidity (%)']}</td>
            <td>{row['24h Min Temp (°C)']}</td>
            <td>{row['24h Max Temp (°C)']}</td>
            <td><strong>{row['Max Rain Prob (%)']}%</strong></td>
            <td>{row['Updated At (IST)']}</td>
        </tr>
        """
    
    # Read HTML template
    with open('index.html', 'r') as f:
        html_template = f.read()
    
    # Replace placeholders
        # Replace placeholders - Use HTML entity for degree symbol
    html_template = html_template.replace('{{CURRENT_TIME}}', current_time)
    html_template = html_template.replace('{{STATE_MIN}}', f"{summary['state_min']}&deg;C")
    html_template = html_template.replace('{{STATE_MAX}}', f"{summary['state_max']}&deg;C")
    html_template = html_template.replace('{{RAIN_SUMMARY}}', summary['rain_summary'])
    html_template = html_template.replace('{{TABLE_ROWS}}', table_rows)
    html_template = html_template.replace('{{DISTRICT_COUNT}}', str(summary['total_districts']))    
    # Save final HTML
    with open('index.html', 'w', encoding='utf-8') as f:
        f.write(html_template)
    
    # Also save raw data as JSON for debugging
    with open('weather_data.json', 'w') as f:
        json.dump(df.to_dict('records'), f, indent=2)
    
    print("\n" + "="*60)
    print("✅ HTML DASHBOARD GENERATED SUCCESSFULLY!")
    print(f"   File: index.html")
    print(f"   Districts: {summary['total_districts']}")
    print("="*60)

def main():
    print("\n🚀 ANDHRA PRADESH WEATHER DASHBOARD (26 DISTRICTS)")
    print("="*60)
    
    print("1. Checking internet connection and API...")
    try:
        # Test API with a simple request
        test_url = "https://api.open-meteo.com/v1/forecast"
        test_params = {"latitude": 17.00, "longitude": 81.90, "current": "temperature_2m"}
        response = requests.get(test_url, params=test_params, timeout=10)
        if response.status_code == 200:
            print("   ✓ Open-Meteo API is accessible")
        else:
            print(f"   ⚠️ API returned status {response.status_code}")
    except Exception as e:
        print(f"   ✗ Cannot connect to API: {e}")
        print("   Please check your internet connection")
        return
    
    print(f"\n2. Fetching weather data for {len(districts)} districts...")
    print("   This may take 15-20 seconds...")
    
    df = process_district_data()
    
    if df.empty:
        print("\n❌ ERROR: No data retrieved.")
        print("   Possible issues:")
        print("   - API rate limiting")
        print("   - Internet connection problems")
        print("   - API service temporarily down")
        return
    
    print("\n3. Calculating summary statistics...")
    summary = calculate_summary_stats(df)
    
    print("\n4. Generating HTML dashboard...")
    generate_html(df, summary)
    
    # Display summary
    print("\n" + "="*60)
    print("📊 DASHBOARD SUMMARY")
    print("="*60)
    print(f"   • State Temperature: {summary['state_min']}°C to {summary['state_max']}°C")
    print(f"   • Rain Forecast: {summary['rain_summary']}")
    print(f"   • Total Districts: {summary['total_districts']}")
    
    print("\n" + "="*60)
    print("✅ SETUP COMPLETE!")
    print("="*60)
    print("\n📂 Files created:")
    print("   • index.html - Weather dashboard")
    print("   • weather_data.json - Raw data (for debugging)")
    
    print("\n🌐 TO VIEW THE DASHBOARD:")
    print("   Open 'index.html' in your browser")
    print("   OR run local server: python -m http.server 8000")
    print("   Then visit: http://localhost:8000")
    
    print("\n🔄 To update data: python app.py")
    print("⏰ Data is real-time from Open-Meteo API")

if __name__ == "__main__":
    main()