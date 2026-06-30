# 🌤️ Interactive Weather Dashboard

## Project Description
A comprehensive, feature-rich weather dashboard application built with Flask, Python, and modern web technologies. This application provides real-time weather data, interactive charts, weather alerts, favorites management, and much more. It fetches live weather data, historical weather, and forecasts from WeatherAPI.com, presenting everything in a beautiful, responsive, and highly interactive interface.

## ✨ Key Features

### 🌡️ **Core Weather Features**
- **Current Weather:** Live temperature, conditions, humidity, visibility, wind speed, and atmospheric pressure
- **Yesterday's Weather:** Historical weather data with detailed metrics
- **Tomorrow's Forecast:** Comprehensive forecast with high/low temperatures and conditions
- **5-Day Forecast:** Interactive cards showing detailed weather for the next 5 days
- **Weather Alerts:** Real-time weather warnings and alerts with dismissible notifications
- **Auto-Location Detection:** Automatic geolocation detection on page load
- **Interactive Weather Map:** Click anywhere on the map to get weather for that location

### 📊 **Interactive Visualizations**
- **Temperature Comparison Charts:** Bar and line charts comparing current, yesterday, and tomorrow temperatures
- **Hourly Forecast Charts:** Interactive line charts showing temperature trends over 72 hours
- **7-Day Forecast Charts:** Visual representation of weekly temperature patterns
- **Chart Type Toggle:** Switch between bar and line chart visualizations
- **Enhanced Tooltips:** Detailed hover information on all charts
- **Interactive Weather Map:** Leaflet.js-powered map with weather icons and temperature heatmap
- **Weather Icons on Map:** Visual weather conditions displayed as interactive markers
- **Temperature Heatmap:** Color-coded temperature visualization across geographic regions

### ❤️ **Favorites & Personalization**
- **Favorite Cities:** Save and manage your favorite cities with persistent storage
- **Quick Access Sidebar:** Slide-in panel for easy favorites management
- **One-Click Search:** Search weather for any favorite city instantly
- **Visual Feedback:** Heart icons and animations for favorite actions

### 🔔 **Smart Notifications**
- **Browser Notifications:** Request permission for weather alerts
- **Toast Notifications:** Beautiful slide-in notifications for user actions
- **Alert Management:** Dismissible weather alerts with smooth animations
- **Success/Error Feedback:** Visual confirmation for all user interactions

### 📱 **Advanced UI/UX**
- **Responsive Design:** Optimized for desktop, tablet, and mobile devices
- **Smooth Animations:** Fade-in, slide, and hover effects throughout
- **Loading States:** Skeleton screens and spinners during data fetching
- **Temperature Toggle:** Switch between Celsius and Fahrenheit
- **Expandable Details:** Click any weather card to see comprehensive information
- **Modern Gradient Design:** Beautiful color schemes and visual hierarchy

### 📈 **Additional Weather Data**
- **UV Index:** Visual UV index with progress bars and safety indicators
- **Air Quality:** EPA air quality index with health recommendations
- **Atmospheric Pressure:** Real-time pressure readings
- **Precipitation Data:** Rain and snow measurements
- **Wind Information:** Speed, direction, and gust data
- **Visibility:** Current visibility conditions

### 💾 **Data Management**
- **Export Functionality:** Download weather data as JSON files
- **Local Storage:** Persistent favorites and user preferences
- **Refresh Capability:** One-click weather data refresh
- **Error Handling:** Graceful error management with user-friendly messages

## 🛠️ Technologies Used

### **Backend**
- **Python 3.x** - Core programming language
- **Flask** - Web framework
- **Requests** - HTTP library for API calls
- **DateTime** - Date and time manipulation

### **Frontend**
- **HTML5** - Semantic markup
- **TailwindCSS** - Utility-first CSS framework
- **JavaScript (ES6+)** - Interactive functionality
- **Chart.js** - Interactive charts and graphs
- **Font Awesome** - Icon library
- **Leaflet.js** - Interactive maps and geolocation
- **Leaflet Heatmap Plugin** - Temperature heatmap visualization

### **APIs & Services**
- **WeatherAPI.com** - Weather data provider
- **BigDataCloud** - Reverse geocoding service
- **Browser APIs** - Notifications, Local Storage, File Download, Geolocation

## 🚀 Setup and Installation

### **Prerequisites**
- Python 3.7 or higher
- pip (Python package installer)
- Modern web browser

### **1. Clone the Repository**
```bash
git clone <repository-url>
cd WeatherAPP
```

### **2. Install Dependencies**
```bash
pip install Flask requests
```

### **3. API Configuration**
The application uses WeatherAPI.com. The API key is embedded in `app.py` for demonstration purposes:
```python
WEATHER_API_KEY = "62fab68cd72048e3b3b191153251909"
```

**Note:** For production use, store API keys in environment variables:
```bash
export WEATHER_API_KEY="your_api_key_here"
```

### **4. Run the Application**
```bash
python app.py
```

### **5. Access the Dashboard**
Open your web browser and navigate to:
```
http://127.0.0.1:5000/
```

## 📖 Usage Guide

### **Basic Usage**
1. **Search Weather:** Enter a city name in the search field
2. **Auto-Location:** Click "My Location" to automatically detect and get weather for your current location
3. **Interactive Map:** Click anywhere on the map to get weather for that location
4. **View Data:** Explore current weather, forecasts, and historical data
5. **Interact:** Click on weather cards to see detailed information
6. **Toggle Units:** Switch between Celsius and Fahrenheit
7. **Manage Favorites:** Add cities to favorites for quick access

### **Advanced Features**
1. **Favorites Management:**
   - Click the heart icon to add/remove favorites
   - Use the favorites sidebar to manage saved cities
   - Quick search from the favorites list

2. **Data Export:**
   - Click the download button to export weather data
   - Data is saved as JSON files with timestamps

3. **Notifications:**
   - Enable browser notifications for weather alerts
   - Receive real-time weather warnings

4. **Chart Interaction:**
   - Toggle between bar and line chart types
   - Hover over data points for detailed information
   - Responsive charts that adapt to screen size

5. **Interactive Map Features:**
   - Click anywhere on the map to get weather for that location
   - Toggle between weather icons and temperature heatmap views
   - Hover over weather markers for quick weather information
   - Click markers to get full weather details

## 🎨 Interface Overview

### **Header Section**
- Weather dashboard title with icon
- Temperature unit toggle (Celsius/Fahrenheit)
- Refresh button for real-time updates
- Search form with enhanced styling
- "My Location" button for automatic geolocation detection

### **Weather Cards**
- **Current Weather:** Blue gradient card with comprehensive data
- **Yesterday's Weather:** Green gradient card with historical data
- **Tomorrow's Forecast:** Yellow/orange gradient card with predictions
- **5-Day Forecast:** Grid of interactive forecast cards

### **Charts Section**
- Temperature comparison charts
- Hourly forecast visualizations
- 7-day temperature trends
- Interactive tooltips and animations

### **Interactive Weather Map**
- Leaflet.js-powered interactive map
- Weather icons showing current conditions for major cities
- Temperature heatmap with color-coded regions
- Click-to-search functionality for any location
- Toggle between weather icons and heatmap views

### **Sidebar & Actions**
- Favorites management sidebar
- Floating action buttons
- Quick access to key features

## 🔧 Configuration

### **Environment Variables**
Create a `.env` file for production:
```env
WEATHER_API_KEY=your_api_key_here
FLASK_ENV=production
```

### **Customization**
- Modify colors in the CSS section
- Adjust chart configurations in JavaScript
- Update API endpoints if needed
- Customize notification settings

## 🐛 Troubleshooting

### **Common Issues**
1. **API Errors:** Check your internet connection and API key
2. **Charts Not Loading:** Ensure JavaScript is enabled
3. **Favorites Not Saving:** Check browser local storage permissions
4. **Notifications Not Working:** Grant notification permissions in browser

### **Browser Compatibility**
- Chrome 60+
- Firefox 55+
- Safari 12+
- Edge 79+

## 📝 API Information

### **WeatherAPI.com Integration**
- **Current Weather:** Real-time conditions and data
- **Historical Data:** Yesterday's weather information
- **Forecasts:** 3-day and 7-day weather predictions
- **Alerts:** Weather warnings and advisories
- **Air Quality:** EPA air quality index data

### **Rate Limits**
- Free tier: 1 million calls per month
- No authentication required for basic usage
- API key included for demonstration purposes

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## 📄 License

This project is open source and available under the MIT License.

## 🙏 Acknowledgments

- **WeatherAPI.com** for providing comprehensive weather data
- **TailwindCSS** for the beautiful UI framework
- **Chart.js** for interactive data visualizations
- **Font Awesome** for the icon library

---

**Built with ❤️ for weather enthusiasts and developers**
