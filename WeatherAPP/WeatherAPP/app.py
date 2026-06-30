import requests
from flask import Flask, render_template, request, jsonify
from datetime import datetime, timedelta
from flask_mail import Mail, Message
import json
import os
from threading import Thread
import time
import re

app = Flask(__name__, static_folder='static', static_url_path='/static')

# Email configuration
app.config['MAIL_SERVER'] = 'smtp.gmail.com'
app.config['MAIL_PORT'] = 587
app.config['MAIL_USE_TLS'] = True
app.config['MAIL_USERNAME'] = os.environ.get('MAIL_USERNAME', 'your-email@gmail.com')
app.config['MAIL_PASSWORD'] = os.environ.get('MAIL_PASSWORD', 'your-app-password')
app.config['MAIL_DEFAULT_SENDER'] = os.environ.get('MAIL_USERNAME', 'your-email@gmail.com')

# Initialize Flask-Mail
mail = Mail(app)

WEATHER_API_KEY = "62fab68cd72048e3b3b191153251909"
WEATHER_CURRENT_API_URL = "http://api.weatherapi.com/v1/current.json"
WEATHER_HISTORY_API_URL = "http://api.weatherapi.com/v1/history.json"
WEATHER_FORECAST_API_URL = "http://api.weatherapi.com/v1/forecast.json"

@app.route('/', methods=['GET', 'POST'])
def index():
    weather_data = None
    yesterday_data = None
    tomorrow_data = None
    hourly_temps = []
    daily_temps = []
    weekly_data = None
    weather_alerts = []
    uv_data = None
    air_quality = None

    if request.method == 'POST':
        city = request.form['city']
        
        # Fetch current weather with additional data
        params_current = {
            "key": WEATHER_API_KEY,
            "q": city,
            "aqi": "yes"  # Include air quality data
        }
        try:
            response_current = requests.get(WEATHER_CURRENT_API_URL, params=params_current, timeout=10)
            response_current.raise_for_status()
            weather_data = response_current.json()
            
            # Extract air quality data
            if 'current' in weather_data and 'air_quality' in weather_data['current']:
                air_quality = weather_data['current']['air_quality']
            
            # Extract UV data
            if 'current' in weather_data and 'uv' in weather_data['current']:
                uv_data = weather_data['current']['uv']
                
        except requests.exceptions.ConnectionError as e:
            print(f"Connection error fetching current weather data: {e}")
            weather_data = {"error": "Network connection failed. Please check your internet connection and try again."}
        except requests.exceptions.Timeout as e:
            print(f"Timeout error fetching current weather data: {e}")
            weather_data = {"error": "Request timed out. Please try again."}
        except requests.exceptions.RequestException as e:
            print(f"Error fetching current weather data: {e}")
            weather_data = {"error": "Could not retrieve current weather data. Please try again."}

        # Fetch yesterday's weather
        yesterday = (datetime.now() - timedelta(days=1)).strftime('%Y-%m-%d')
        params_history = {
            "key": WEATHER_API_KEY,
            "q": city,
            "dt": yesterday
        }
        try:
            response_history = requests.get(WEATHER_HISTORY_API_URL, params=params_history, timeout=10)
            response_history.raise_for_status()
            yesterday_data = response_history.json()
        except requests.exceptions.ConnectionError as e:
            print(f"Connection error fetching yesterday's weather data: {e}")
            yesterday_data = {"error": "Network connection failed. Please check your internet connection and try again."}
        except requests.exceptions.Timeout as e:
            print(f"Timeout error fetching yesterday's weather data: {e}")
            yesterday_data = {"error": "Request timed out. Please try again."}
        except requests.exceptions.RequestException as e:
            print(f"Error fetching yesterday's weather data: {e}")
            yesterday_data = {"error": "Could not retrieve yesterday's weather data. Please try again."}

        # Fetch tomorrow's weather forecast
        tomorrow = (datetime.now() + timedelta(days=1)).strftime('%Y-%m-%d')
        params_forecast = {
            "key": WEATHER_API_KEY,
            "q": city,
            "days": 3  # Requesting 3 days forecast for hourly data
        }
        try:
            response_forecast = requests.get(WEATHER_FORECAST_API_URL, params=params_forecast, timeout=10)
            response_forecast.raise_for_status()
            forecast_data = response_forecast.json()
            tomorrow_data = forecast_data  # Assign to tomorrow_data for consistency in template
            
            hourly_temps = []
            if forecast_data and 'forecast' in forecast_data and 'forecastday' in forecast_data['forecast']:
                for day_data in forecast_data['forecast']['forecastday']:
                    for hour_data in day_data['hour']:
                        hourly_temps.append({
                            'time': datetime.strptime(hour_data['time'], '%Y-%m-%d %H:%M').strftime('%H:%M %d/%m'),
                            'temp_c': hour_data['temp_c']
                        })

        except requests.exceptions.ConnectionError as e:
            print(f"Connection error fetching tomorrow's weather data: {e}")
            tomorrow_data = {"error": "Network connection failed. Please check your internet connection and try again."}
        except requests.exceptions.Timeout as e:
            print(f"Timeout error fetching tomorrow's weather data: {e}")
            tomorrow_data = {"error": "Request timed out. Please try again."}
        except requests.exceptions.RequestException as e:
            print(f"Error fetching tomorrow's weather data: {e}")
            tomorrow_data = {"error": "Could not retrieve tomorrow's weather data. Please try again."}

        # Fetch 7-day forecast for weekly/monthly charts
        params_weekly_forecast = {
            "key": WEATHER_API_KEY,
            "q": city,
            "days": 7  # Requesting 7 days forecast
        }
        weekly_data = None
        try:
            response_weekly_forecast = requests.get(WEATHER_FORECAST_API_URL, params=params_weekly_forecast, timeout=10)
            response_weekly_forecast.raise_for_status()
            weekly_data = response_weekly_forecast.json()

            daily_temps = []
            if weekly_data and 'forecast' in weekly_data and 'forecastday' in weekly_data['forecast']:
                for day_data in weekly_data['forecast']['forecastday']:
                    daily_temps.append({
                        'date': datetime.strptime(day_data['date'], '%Y-%m-%d').strftime('%m/%d'),
                        'avgtemp_c': day_data['day']['avgtemp_c']
                    })

        except requests.exceptions.ConnectionError as e:
            print(f"Connection error fetching weekly forecast data: {e}")
            weekly_data = {"error": "Network connection failed. Please check your internet connection and try again."}
        except requests.exceptions.Timeout as e:
            print(f"Timeout error fetching weekly forecast data: {e}")
            weekly_data = {"error": "Request timed out. Please try again."}
        except requests.exceptions.RequestException as e:
            print(f"Error fetching weekly forecast data: {e}")
            weekly_data = {"error": "Could not retrieve weekly forecast data. Please try again."}

        # Fetch weather alerts
        try:
            alerts_response = requests.get(WEATHER_CURRENT_API_URL, params={
                "key": WEATHER_API_KEY,
                "q": city,
                "alerts": "yes"
            }, timeout=10)
            alerts_response.raise_for_status()
            alerts_data = alerts_response.json()
            
            if 'alerts' in alerts_data and 'alert' in alerts_data['alerts']:
                weather_alerts = alerts_data['alerts']['alert']
                
        except requests.exceptions.ConnectionError as e:
            print(f"Connection error fetching weather alerts: {e}")
            weather_alerts = []
        except requests.exceptions.Timeout as e:
            print(f"Timeout error fetching weather alerts: {e}")
            weather_alerts = []
        except requests.exceptions.RequestException as e:
            print(f"Error fetching weather alerts: {e}")
            weather_alerts = []

    return render_template('index.html', 
                         weather_data=weather_data, 
                         yesterday_data=yesterday_data, 
                         tomorrow_data=tomorrow_data, 
                         hourly_temps=hourly_temps, 
                         weekly_data=weekly_data, 
                         daily_temps=daily_temps,
                         weather_alerts=weather_alerts,
                         uv_data=uv_data,
                         air_quality=air_quality)

@app.route('/add_favorite', methods=['POST'])
def add_favorite():
    data = request.get_json()
    city = data.get('city')
    # In a real app, you'd save this to a database
    # For now, we'll just return success
    return jsonify({'status': 'success', 'message': f'{city} added to favorites'})

@app.route('/remove_favorite', methods=['POST'])
def remove_favorite():
    data = request.get_json()
    city = data.get('city')
    # In a real app, you'd remove this from a database
    return jsonify({'status': 'success', 'message': f'{city} removed from favorites'})

@app.route('/export_data', methods=['POST'])
def export_data():
    data = request.get_json()
    # In a real app, you'd generate and return a file
    return jsonify({'status': 'success', 'message': 'Data exported successfully'})

@app.route('/api/weather/coordinates', methods=['GET'])
def get_weather_by_coordinates():
    lat = request.args.get('lat')
    lng = request.args.get('lng')
    
    if not lat or not lng:
        return jsonify({'error': 'Latitude and longitude are required'}), 400
    
    try:
        # Use coordinates directly with the weather API
        params = {
            "key": WEATHER_API_KEY,
            "q": f"{lat},{lng}",
            "aqi": "yes"
        }
        
        response = requests.get(WEATHER_CURRENT_API_URL, params=params, timeout=10)
        response.raise_for_status()
        weather_data = response.json()
        
        return jsonify(weather_data)
        
    except requests.exceptions.ConnectionError as e:
        print(f"Connection error fetching weather data for coordinates {lat},{lng}: {e}")
        return jsonify({'error': 'Network connection failed. Please check your internet connection and try again.'}), 500
    except requests.exceptions.Timeout as e:
        print(f"Timeout error fetching weather data for coordinates {lat},{lng}: {e}")
        return jsonify({'error': 'Request timed out. Please try again.'}), 500
    except requests.exceptions.RequestException as e:
        print(f"Error fetching weather data for coordinates {lat},{lng}: {e}")
        return jsonify({'error': 'Could not retrieve weather data for this location'}), 500

# AI Weather Chatbot Endpoints

@app.route('/api/chatbot/query', methods=['POST'])
def chatbot_query():
    """Handle AI weather chatbot queries"""
    data = request.get_json()
    user_query = data.get('query', '').strip()
    
    if not user_query:
        return jsonify({'error': 'Query is required'}), 400
    
    try:
        # Parse the user query to extract location and intent
        parsed_query = parse_weather_query(user_query)
        
        if not parsed_query['location']:
            return jsonify({
                'response': "I'd be happy to help with weather information! Please specify a location (e.g., 'What's the weather in Delhi?' or 'Should I carry an umbrella in Mumbai?').",
                'type': 'error'
            })
        
        # Get weather data for the location
        weather_data = get_weather_for_chatbot(parsed_query['location'])
        
        if not weather_data:
            return jsonify({
                'response': f"Sorry, I couldn't get weather data for {parsed_query['location']}. Please check the location name and try again.",
                'type': 'error'
            })
        
        # Generate AI response based on query intent and weather data
        ai_response = generate_weather_response(parsed_query, weather_data)
        
        return jsonify({
            'response': ai_response,
            'type': 'success',
            'location': parsed_query['location'],
            'intent': parsed_query['intent']
        })
        
    except Exception as e:
        print(f"Error in chatbot query: {e}")
        return jsonify({
            'response': "Sorry, I encountered an error processing your request. Please try again.",
            'type': 'error'
        }), 500

def parse_weather_query(query):
    """Parse user query to extract location and intent"""
    query_lower = query.lower()
    
    # Common location patterns
    location_patterns = [
        r'\bin\s+([A-Za-z\s]+?)(?:\?|$|\.|,|!|for|today|tomorrow|weekend)',
        r'\bfor\s+([A-Za-z\s]+?)(?:\?|$|\.|,|!)',
        r'\b([A-Za-z\s]+?)\s+(?:weather|temperature|rain|umbrella|clothes)',
        r'\b(?:weather|temperature|rain|umbrella|clothes)\s+in\s+([A-Za-z\s]+?)(?:\?|$|\.|,|!)',
    ]
    
    location = None
    for pattern in location_patterns:
        match = re.search(pattern, query_lower)
        if match:
            location = match.group(1).strip()
            break
    
    # If no location found, try to extract from common city names
    if not location:
        common_cities = [
            'delhi', 'mumbai', 'bangalore', 'chennai', 'kolkata', 'hyderabad', 
            'pune', 'ahmedabad', 'jaipur', 'lucknow', 'kanpur', 'nagpur',
            'indore', 'thane', 'bhopal', 'visakhapatnam', 'pimpri', 'patna',
            'vadodara', 'ludhiana', 'agra', 'nashik', 'faridabad', 'meerut',
            'rajkot', 'kalyan', 'vasai', 'varanasi', 'srinagar', 'aurangabad',
            'navi mumbai', 'solapur', 'vijayawada', 'kolhapur', 'amritsar',
            'noida', 'ranchi', 'howrah', 'coimbatore', 'raipur', 'jabalpur',
            'gwalior', 'chandigarh', 'tiruchirappalli', 'mysore', 'bhubaneswar',
            'kochi', 'bhavnagar', 'salem', 'mira', 'warangal', 'guntur',
            'bhiwandi', 'amravati', 'nanded', 'kolhapur', 'sangli', 'malegaon',
            'ulhasnagar', 'jalgaon', 'akola', 'latur', 'ahmednagar', 'dhule',
            'ichalkaranji', 'parbhani', 'jalna', 'bhusawal', 'chhatrapati',
            'satara', 'beed', 'yavatmal', 'kamptee', 'gondia', 'barshi',
            'achalpur', 'osmanabad', 'nandurbar', 'wardha', 'udgir', 'hinganghat'
        ]
        
        for city in common_cities:
            if city in query_lower:
                location = city.title()
                break
    
    # Determine intent
    intent = 'general'
    if any(word in query_lower for word in ['umbrella', 'rain', 'raining', 'precipitation']):
        intent = 'umbrella'
    elif any(word in query_lower for word in ['clothes', 'clothing', 'dress', 'wear', 'outfit']):
        intent = 'clothing'
    elif any(word in query_lower for word in ['hot', 'cold', 'temperature', 'warm', 'cool']):
        intent = 'temperature'
    elif any(word in query_lower for word in ['wind', 'windy', 'breeze']):
        intent = 'wind'
    elif any(word in query_lower for word in ['weekend', 'saturday', 'sunday', 'next week']):
        intent = 'forecast'
    elif any(word in query_lower for word in ['today', 'now', 'current']):
        intent = 'current'
    
    return {
        'location': location,
        'intent': intent,
        'original_query': query
    }

def get_weather_for_chatbot(location):
    """Get weather data for chatbot with error handling"""
    try:
        params = {
            "key": WEATHER_API_KEY,
            "q": location,
            "days": 3,  # Get 3 days for better forecasting
            "aqi": "yes"
        }
        
        response = requests.get(WEATHER_CURRENT_API_URL, params=params, timeout=10)
        response.raise_for_status()
        return response.json()
        
    except Exception as e:
        print(f"Error fetching weather for chatbot: {e}")
        return None

def generate_weather_response(parsed_query, weather_data):
    """Generate AI response based on query intent and weather data"""
    location = parsed_query['location']
    intent = parsed_query['intent']
    
    try:
        current = weather_data['current']
        forecast = weather_data['forecast']['forecastday']
        
        # Current weather data
        temp_c = current['temp_c']
        condition = current['condition']['text']
        humidity = current['humidity']
        wind_kph = current['wind_kph']
        precip_mm = current['precip_mm']
        feels_like = current['feelslike_c']
        
        # Tomorrow's weather
        tomorrow = forecast[1]['day'] if len(forecast) > 1 else None
        weekend = forecast[2]['day'] if len(forecast) > 2 else None
        
        if intent == 'umbrella':
            return generate_umbrella_advice(current, tomorrow, weekend, location)
        elif intent == 'clothing':
            return generate_clothing_advice(current, tomorrow, weekend, location)
        elif intent == 'temperature':
            return generate_temperature_info(current, tomorrow, weekend, location)
        elif intent == 'wind':
            return generate_wind_info(current, tomorrow, weekend, location)
        elif intent == 'forecast':
            return generate_forecast_info(forecast, location)
        elif intent == 'current':
            return generate_current_weather_info(current, location)
        else:
            return generate_general_weather_info(current, tomorrow, weekend, location)
            
    except Exception as e:
        print(f"Error generating weather response: {e}")
        return f"Here's the current weather in {location}: {current['condition']['text']}, {current['temp_c']}°C"

def generate_umbrella_advice(current, tomorrow, weekend, location):
    """Generate umbrella advice based on precipitation data"""
    current_precip = current['precip_mm']
    current_condition = current['condition']['text'].lower()
    
    advice = f"🌧️ **Umbrella Advice for {location}:**\n\n"
    
    # Current conditions
    if current_precip > 0 or 'rain' in current_condition or 'drizzle' in current_condition:
        advice += f"**Right now:** It's raining! ☔ Definitely carry an umbrella.\n"
    elif current_precip > 0.5:
        advice += f"**Right now:** Light precipitation ({current_precip}mm) - umbrella recommended.\n"
    else:
        advice += f"**Right now:** No rain expected - umbrella not needed.\n"
    
    # Tomorrow's advice
    if tomorrow:
        tomorrow_precip = tomorrow['totalprecip_mm']
        tomorrow_condition = tomorrow['condition']['text'].lower()
        
        if tomorrow_precip > 2 or 'rain' in tomorrow_condition:
            advice += f"**Tomorrow:** Rain expected ({tomorrow_precip}mm) - carry an umbrella! ☔\n"
        elif tomorrow_precip > 0.5:
            advice += f"**Tomorrow:** Light rain possible ({tomorrow_precip}mm) - umbrella recommended.\n"
        else:
            advice += f"**Tomorrow:** No significant rain expected - umbrella not needed.\n"
    
    # Weekend advice
    if weekend:
        weekend_precip = weekend['totalprecip_mm']
        weekend_condition = weekend['condition']['text'].lower()
        
        if weekend_precip > 2 or 'rain' in weekend_condition:
            advice += f"**This weekend:** Rain expected ({weekend_precip}mm) - plan indoor activities! 🌧️\n"
        elif weekend_precip > 0.5:
            advice += f"**This weekend:** Light rain possible ({weekend_precip}mm) - keep umbrella handy.\n"
        else:
            advice += f"**This weekend:** Clear skies expected - perfect for outdoor plans! ☀️\n"
    
    return advice

def generate_clothing_advice(current, tomorrow, weekend, location):
    """Generate clothing advice based on temperature and conditions"""
    temp = current['temp_c']
    feels_like = current['feelslike_c']
    condition = current['condition']['text']
    
    advice = f"👕 **Clothing Advice for {location}:**\n\n"
    
    # Temperature-based advice
    if temp > 30:
        advice += f"**Current:** Hot weather ({temp}°C, feels like {feels_like}°C) - wear light, breathable clothes. Shorts and t-shirts recommended! 🌞\n"
    elif temp > 25:
        advice += f"**Current:** Warm weather ({temp}°C) - light clothing is perfect. Cotton shirts and light pants work well! ☀️\n"
    elif temp > 20:
        advice += f"**Current:** Pleasant weather ({temp}°C) - comfortable clothing. Light layers are ideal! 🌤️\n"
    elif temp > 15:
        advice += f"**Current:** Cool weather ({temp}°C) - wear light jacket or sweater. Layer up! 🧥\n"
    elif temp > 10:
        advice += f"**Current:** Cold weather ({temp}°C) - warm clothing needed. Jacket and long sleeves recommended! 🧣\n"
    else:
        advice += f"**Current:** Very cold ({temp}°C) - bundle up! Heavy jacket, gloves, and hat needed! 🧤\n"
    
    # Weather condition advice
    if 'rain' in condition.lower():
        advice += "**Rain gear:** Don't forget a raincoat or umbrella! ☔\n"
    elif 'sunny' in condition.lower() or 'clear' in condition.lower():
        advice += "**Sun protection:** Consider sunscreen and a hat! 🧴\n"
    elif 'windy' in condition.lower():
        advice += "**Windy conditions:** Secure your hat and avoid loose clothing! 💨\n"
    
    return advice

def generate_temperature_info(current, tomorrow, weekend, location):
    """Generate temperature-focused information"""
    temp = current['temp_c']
    feels_like = current['feelslike_c']
    max_temp = current.get('temp_c', temp)
    min_temp = current.get('temp_c', temp)
    
    info = f"🌡️ **Temperature Info for {location}:**\n\n"
    info += f"**Current:** {temp}°C (feels like {feels_like}°C)\n"
    
    if tomorrow:
        tomorrow_max = tomorrow['maxtemp_c']
        tomorrow_min = tomorrow['mintemp_c']
        info += f"**Tomorrow:** {tomorrow_min}°C - {tomorrow_max}°C\n"
    
    if weekend:
        weekend_max = weekend['maxtemp_c']
        weekend_min = weekend['mintemp_c']
        info += f"**This weekend:** {weekend_min}°C - {weekend_max}°C\n"
    
    # Temperature interpretation
    if temp > 30:
        info += "\n🌞 **It's quite hot!** Stay hydrated and seek shade."
    elif temp > 25:
        info += "\n☀️ **Warm weather** - perfect for outdoor activities!"
    elif temp > 20:
        info += "\n🌤️ **Pleasant temperature** - very comfortable weather."
    elif temp > 15:
        info += "\n🧥 **Cool weather** - light jacket recommended."
    elif temp > 10:
        info += "\n🧣 **Cold weather** - warm clothing needed."
    else:
        info += "\n🧤 **Very cold!** Bundle up with warm layers."
    
    return info

def generate_wind_info(current, tomorrow, weekend, location):
    """Generate wind information"""
    wind_kph = current['wind_kph']
    wind_dir = current.get('wind_dir', 'N/A')
    
    info = f"💨 **Wind Info for {location}:**\n\n"
    info += f"**Current:** {wind_kph} km/h from {wind_dir}\n"
    
    if tomorrow:
        tomorrow_wind = tomorrow['maxwind_kph']
        info += f"**Tomorrow:** Up to {tomorrow_wind} km/h\n"
    
    if weekend:
        weekend_wind = weekend['maxwind_kph']
        info += f"**This weekend:** Up to {weekend_wind} km/h\n"
    
    # Wind interpretation
    if wind_kph > 30:
        info += "\n💨 **Strong winds** - be careful with umbrellas and loose objects!"
    elif wind_kph > 20:
        info += "\n🌬️ **Moderate winds** - pleasant breeze."
    elif wind_kph > 10:
        info += "\n🍃 **Light winds** - very comfortable conditions."
    else:
        info += "\n🌿 **Calm conditions** - minimal wind."
    
    return info

def generate_forecast_info(forecast, location):
    """Generate forecast information"""
    info = f"📅 **Weather Forecast for {location}:**\n\n"
    
    for i, day in enumerate(forecast[:3]):  # Next 3 days
        date = day['date']
        day_data = day['day']
        
        if i == 0:
            day_name = "Today"
        elif i == 1:
            day_name = "Tomorrow"
        else:
            day_name = f"Day {i+1}"
        
        info += f"**{day_name} ({date}):**\n"
        info += f"• {day_data['condition']['text']}\n"
        info += f"• {day_data['mintemp_c']}°C - {day_data['maxtemp_c']}°C\n"
        info += f"• Rain: {day_data['totalprecip_mm']}mm\n"
        info += f"• Wind: {day_data['maxwind_kph']} km/h\n\n"
    
    return info

def generate_current_weather_info(current, location):
    """Generate current weather information"""
    info = f"🌤️ **Current Weather in {location}:**\n\n"
    info += f"• **Temperature:** {current['temp_c']}°C (feels like {current['feelslike_c']}°C)\n"
    info += f"• **Condition:** {current['condition']['text']}\n"
    info += f"• **Humidity:** {current['humidity']}%\n"
    info += f"• **Wind:** {current['wind_kph']} km/h\n"
    info += f"• **Precipitation:** {current['precip_mm']}mm\n"
    info += f"• **Visibility:** {current['vis_km']}km\n"
    
    return info

def generate_general_weather_info(current, tomorrow, weekend, location):
    """Generate general weather information"""
    info = f"🌤️ **Weather Summary for {location}:**\n\n"
    info += f"**Current:** {current['condition']['text']}, {current['temp_c']}°C\n"
    
    if tomorrow:
        info += f"**Tomorrow:** {tomorrow['condition']['text']}, {tomorrow['mintemp_c']}°C - {tomorrow['maxtemp_c']}°C\n"
    
    if weekend:
        info += f"**This weekend:** {weekend['condition']['text']}, {weekend['mintemp_c']}°C - {weekend['maxtemp_c']}°C\n"
    
    # Add recommendations
    if current['precip_mm'] > 0:
        info += "\n☔ **Rain expected** - carry an umbrella!"
    elif current['temp_c'] > 30:
        info += "\n🌞 **Hot weather** - stay hydrated and seek shade!"
    elif current['temp_c'] < 15:
        info += "\n🧥 **Cool weather** - dress warmly!"
    
    return info

# Custom Weather Alert Management Endpoints

@app.route('/api/alerts/custom', methods=['POST'])
def create_custom_alert():
    """Create a custom weather alert"""
    data = request.get_json()
    user_email = data.get('email')
    location = data.get('location')
    condition = data.get('condition')
    threshold = data.get('threshold')
    alert_type = data.get('alert_type', 'email')  # 'email' only
    
    if not all([user_email, location, condition, threshold]):
        return jsonify({'error': 'All fields are required'}), 400
    
    try:
        alerts = load_custom_alerts()
        alert_id = f"{user_email}_{int(time.time())}"
        
        alerts[alert_id] = {
            'user_email': user_email,
            'location': location,
            'condition': condition,
            'threshold': threshold,
            'alert_type': alert_type,
            'created_at': datetime.now().isoformat(),
            'active': True
        }
        
        save_custom_alerts(alerts)
        return jsonify({'status': 'success', 'message': 'Custom alert created successfully', 'alert_id': alert_id})
    except Exception as e:
        return jsonify({'error': f'Failed to create alert: {str(e)}'}), 500

@app.route('/api/alerts/custom/<alert_id>', methods=['DELETE'])
def delete_custom_alert(alert_id):
    """Delete a custom weather alert"""
    try:
        alerts = load_custom_alerts()
        if alert_id in alerts:
            del alerts[alert_id]
            save_custom_alerts(alerts)
            return jsonify({'status': 'success', 'message': 'Alert deleted successfully'})
        else:
            return jsonify({'error': 'Alert not found'}), 404
    except Exception as e:
        return jsonify({'error': f'Failed to delete alert: {str(e)}'}), 500

@app.route('/api/alerts/custom', methods=['GET'])
def get_custom_alerts():
    """Get all custom alerts for a user"""
    user_email = request.args.get('email')
    if not user_email:
        return jsonify({'error': 'Email is required'}), 400
    
    try:
        alerts = load_custom_alerts()
        user_alerts = {k: v for k, v in alerts.items() if v['user_email'] == user_email}
        return jsonify({'alerts': user_alerts})
    except Exception as e:
        return jsonify({'error': f'Failed to get alerts: {str(e)}'}), 500


# Helper functions for data persistence

def load_custom_alerts():
    try:
        with open('custom_alerts.json', 'r') as f:
            return json.load(f)
    except FileNotFoundError:
        return {}

def save_custom_alerts(alerts):
    with open('custom_alerts.json', 'w') as f:
        json.dump(alerts, f, indent=2)


# Background task functions
def send_email_notification(recipient, subject, body):
    """Send email notification"""
    try:
        msg = Message(
            subject=subject,
            recipients=[recipient],
            body=body,
            html=body
        )
        mail.send(msg)
        return True
    except Exception as e:
        print(f"Failed to send email: {e}")
        return False

def check_weather_alerts():
    """Background task to check for custom weather alerts"""
    while True:
        try:
            # Check custom alerts only
            check_custom_alerts()
            
            # Wait 30 minutes before next check
            time.sleep(1800)
        except Exception as e:
            print(f"Error in weather alert check: {e}")
            time.sleep(300)  # Wait 5 minutes on error


def check_custom_alerts():
    """Check custom weather alerts with proper error handling"""
    alerts = load_custom_alerts()
    
    for alert_id, alert_data in alerts.items():
        if not alert_data.get('active', True):
            continue
            
        try:
            location = alert_data['location']
            condition = alert_data['condition']
            threshold = float(alert_data['threshold'])
            alert_type = alert_data['alert_type']
            
            # Get current weather with retry mechanism
            weather_data = get_weather_with_retry(location)
            if not weather_data:
                print(f"Skipping alert {alert_id} due to API failure for location: {location}")
                continue
            
            current_value = None
            if condition == 'temperature':
                current_value = weather_data['current']['temp_c']
            elif condition == 'humidity':
                current_value = weather_data['current']['humidity']
            elif condition == 'wind_speed':
                current_value = weather_data['current']['wind_kph']
            elif condition == 'precipitation':
                current_value = weather_data['current']['precip_mm']
            
            if current_value is not None:
                should_alert = False
                if condition in ['temperature', 'humidity', 'wind_speed', 'precipitation']:
                    should_alert = current_value < threshold
                
                if should_alert:
                    message = f"Alert: {condition} is {current_value} (threshold: {threshold})"
                    
                    if alert_type == 'email':
                        send_email_notification(
                            alert_data['user_email'],
                            "Custom Weather Alert",
                            f"<h2>Weather Alert</h2><p>{message}</p><p><strong>Location:</strong> {location}</p>"
                        )
                        
        except Exception as e:
            print(f"Error checking custom alert {alert_id}: {e}")

def get_weather_with_retry(location, max_retries=3, timeout=10):
    """Get weather data with retry mechanism and proper error handling"""
    for attempt in range(max_retries):
        try:
            params = {
                "key": WEATHER_API_KEY,
                "q": location
            }
            
            response = requests.get(WEATHER_CURRENT_API_URL, params=params, timeout=timeout)
            response.raise_for_status()
            return response.json()
            
        except requests.exceptions.ConnectionError as e:
            print(f"Connection error for {location} (attempt {attempt + 1}/{max_retries}): {e}")
            if attempt < max_retries - 1:
                time.sleep(5 * (attempt + 1))  # Exponential backoff
                continue
            else:
                print(f"Failed to connect to weather API after {max_retries} attempts for {location}")
                return None
                
        except requests.exceptions.Timeout as e:
            print(f"Timeout error for {location} (attempt {attempt + 1}/{max_retries}): {e}")
            if attempt < max_retries - 1:
                time.sleep(5 * (attempt + 1))
                continue
            else:
                print(f"Timeout after {max_retries} attempts for {location}")
                return None
                
        except requests.exceptions.RequestException as e:
            print(f"Request error for {location} (attempt {attempt + 1}/{max_retries}): {e}")
            if attempt < max_retries - 1:
                time.sleep(5 * (attempt + 1))
                continue
            else:
                print(f"Request failed after {max_retries} attempts for {location}")
                return None
                
        except Exception as e:
            print(f"Unexpected error for {location}: {e}")
            return None
    
    return None


# Start background task
if __name__ == '__main__':
    # Start background task in a separate thread
    background_thread = Thread(target=check_weather_alerts, daemon=True)
    background_thread.start()
    
    app.run(debug=True)
