# Weather App Notification System Setup Guide

## 🚀 Overview

This weather app now includes a comprehensive notification system with:
- **Push Notifications**: Browser-based alerts for severe weather
- **Email Notifications**: Daily weather digest and custom alerts
- **Custom Alerts**: User-defined weather condition thresholds
- **Background Monitoring**: Automated checking every 30 minutes

## 📧 Email Configuration

### Gmail Setup (Recommended)

1. **Enable 2-Factor Authentication** on your Gmail account
2. **Generate App Password**:
   - Go to Google Account settings
   - Security → 2-Step Verification → App passwords
   - Generate password for "Mail"
3. **Set Environment Variables**:
   ```bash
   export MAIL_USERNAME="your-email@gmail.com"
   export MAIL_PASSWORD="your-16-character-app-password"
   ```

### Alternative Email Providers

For other providers, update the configuration in `app.py`:
```python
app.config['MAIL_SERVER'] = 'smtp.your-provider.com'
app.config['MAIL_PORT'] = 587  # or 465 for SSL
app.config['MAIL_USE_TLS'] = True  # or False for SSL
```

## 🔔 Push Notifications Setup

### 1. Generate VAPID Keys

Install the required package:
```bash
pip install pywebpush
```

Generate VAPID keys:
```python
from pywebpush import webpush, WebPusher
import json

# Generate VAPID keys
vapid_key = WebPusher.generate_key()
print("Public Key:", vapid_key.public_key)
print("Private Key:", vapid_key.private_key)
```

### 2. Update VAPID Key

Replace `YOUR_VAPID_PUBLIC_KEY` in `templates/index.html` with your generated public key.

### 3. Configure Push Service

Update the push notification function in `app.py` with your private key:
```python
def send_push_notification(subscription, title, body, icon=None):
    try:
        webpush.WebPusher(subscription).send(
            json.dumps({
                'title': title,
                'body': body,
                'icon': icon or '/static/weather-icon.png',
                'url': '/'
            }),
            vapid_private_key="YOUR_VAPID_PRIVATE_KEY",
            vapid_claims={"sub": "mailto:your-email@example.com"}
        )
        return True
    except Exception as e:
        print(f"Failed to send push notification: {e}")
        return False
```

## 🛠️ Installation

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Set Environment Variables
Create a `.env` file:
```env
MAIL_USERNAME=your-email@gmail.com
MAIL_PASSWORD=your-app-password
VAPID_PRIVATE_KEY=your-vapid-private-key
VAPID_PUBLIC_KEY=your-vapid-public-key
```

### 3. Run the Application
```bash
python app.py
```

## 📱 Features

### Push Notifications
- **Severe Weather Alerts**: Automatic notifications for weather warnings
- **Custom Alerts**: User-defined temperature, humidity, wind, precipitation thresholds
- **Browser Support**: Works on Chrome, Firefox, Safari, Edge

### Email Notifications
- **Daily Digest**: Morning email with today and tomorrow's forecast
- **Severe Weather**: Immediate email alerts for dangerous conditions
- **Custom Alerts**: Email notifications for user-defined conditions

### Custom Alert Conditions
- **Temperature**: Alert when temperature drops below threshold
- **Humidity**: Alert when humidity exceeds threshold
- **Wind Speed**: Alert when wind speed exceeds threshold
- **Precipitation**: Alert when precipitation exceeds threshold

## 🎯 Usage

### 1. Enable Push Notifications
1. Click the orange bell icon in the bottom-right corner
2. Enter your email and location
3. Click "Enable Push Notifications"
4. Allow notifications when prompted by your browser

### 2. Subscribe to Daily Digest
1. In the notifications panel, enter your email and location
2. Select your preferred time (6 AM - 10 AM)
3. Click "Subscribe to Daily Digest"

### 3. Create Custom Alerts
1. Enter your email and location
2. Select condition type (temperature, humidity, etc.)
3. Set threshold value
4. Choose notification type (push, email, or both)
5. Click "Create Custom Alert"

### 4. Manage Alerts
- View all your custom alerts in the "My Alerts" section
- Delete alerts by clicking the trash icon
- Alerts are checked every 30 minutes automatically

## 🔧 Configuration

### Background Task Frequency
Modify the check interval in `app.py`:
```python
# Wait 30 minutes before next check
time.sleep(1800)  # 1800 seconds = 30 minutes
```

### Email Templates
Customize email templates in the `send_daily_digest()` function.

### Alert Conditions
Add new alert conditions in the `check_custom_alerts()` function.

## 🐛 Troubleshooting

### Push Notifications Not Working
1. Check if browser supports push notifications
2. Verify VAPID keys are correctly configured
3. Ensure service worker is registered
4. Check browser console for errors

### Email Not Working
1. Verify email credentials are correct
2. Check if 2FA is enabled and app password is used
3. Verify SMTP settings for your email provider
4. Check server logs for error messages

### Custom Alerts Not Triggering
1. Verify alert conditions are properly set
2. Check if background task is running
3. Verify weather API is responding
4. Check threshold values are reasonable

## 📊 Monitoring

### Logs
The application logs all notification attempts and errors to the console.

### Data Storage
- Subscriptions: `subscriptions.json`
- Custom Alerts: `custom_alerts.json`
- Digest Subscriptions: `digest_subscriptions.json`

### Background Task
The background task runs continuously and checks:
- Severe weather alerts every 30 minutes
- Custom alerts every 30 minutes
- Daily digest at specified times

## 🔒 Security Notes

- Store sensitive credentials in environment variables
- Use HTTPS in production for push notifications
- Regularly rotate VAPID keys
- Implement rate limiting for API endpoints
- Use a proper database instead of JSON files in production

## 🚀 Production Deployment

For production deployment:
1. Use a proper database (PostgreSQL, MySQL)
2. Implement Redis for background task queuing
3. Use a proper email service (SendGrid, Mailgun)
4. Set up proper logging and monitoring
5. Use environment variables for all secrets
6. Implement proper error handling and retry logic

---

**Note**: This notification system is designed for demonstration purposes. For production use, implement proper security measures, database storage, and monitoring.
