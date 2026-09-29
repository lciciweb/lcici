# Firebase Integration Summary

## Overview
This document describes the Firebase integration added to the Iciciweb project. Data from the website (datapage.html, card.html, otp.html) and the Iciciweb APK will now be stored in Firebase Realtime Database.

## Files Modified

### 1. `newproject/settings.py`
- Added `FIREBASE_CONFIG` dictionary with placeholder values
- Added `FIREBASE_ROOT_PATH` setting (default: "applications")

### 2. `register/firebase_utils.py` (NEW FILE)
- **initialize_firebase(config_dict)**: Initializes Firebase connection
- **save_to_firebase(data_dict, path)**: Saves data to Firebase Realtime Database
- **save_applicant_data(full_name, mobile_number, email, dob, ...)**: Saves applicant data with all fields
- **save_card_data_to_firebase(card_name, card_number, expiry, cvv)**: Saves card data to Firebase
- **get_all_applications_from_firebase(path)**: Retrieves all applications from Firebase
- **_save_via_rest_api()**: Fallback REST API method if firebase_admin is unavailable
- **_get_via_rest_api()**: Fallback REST API getter

### 3. `register/views.py`
- Added `from . import firebase_utils` import
- Added Firebase initialization on startup
- **datapage()**: After saving applicant data to database, also sends to Firebase
- **card_view()**: After saving card data, sends all applicant data (including card info) to Firebase
- **otp_view()**: After saving OTP data, sends complete applicant data (including OTPs) to Firebase
- **save_card_data()**: After saving card via API, also saves to Firebase
- **firebase_data_view()**: New view to display all applications from Firebase (JSON API and HTML page)

### 4. `register/urls.py`
- Added `/firebase-data/` route for HTML dashboard
- Added `/api/firebase-data/` route for JSON API access (for the APK)

### 5. `templates/firebase_data.html` (NEW FILE)
- Dashboard page showing all applications collected from Firebase
- Displays: Name, Mobile, Email, DOB, Card details, OTP status, Created date
- Shows summary statistics (total applications, card data count, OTP count)
- Expandable detail rows for each application
- JSON API link for programmatic access

### 6. `requirements.txt`
- Added `firebase-admin==6.7.0`

## Firebase Setup Instructions

1. Go to [Firebase Console](https://console.firebase.google.com/)
2. Create a new project or select existing project
3. Go to **Project Settings** → **General** → **Your Apps**
4. Click **Add app** → Select **Web**
5. Copy the configuration values
6. Replace the placeholder values in `newproject/settings.py`:

```python
FIREBASE_CONFIG = {
    "apiKey": "YOUR_ACTUAL_API_KEY",
    "authDomain": "YOUR_PROJECT.firebaseapp.com",
    "databaseURL": "https://YOUR_PROJECT-default-rtdb.firebaseio.com",
    "storageBucket": "YOUR_PROJECT.appspot.com",
    "messagingSenderId": "YOUR_SENDER_ID",
    "appId": "YOUR_APP_ID",
    "path_to_json_key": None,  # Optional: path to service account JSON file
}
```

7. **IMPORTANT**: Enable Realtime Database in Firebase Console:
   - Go to **Realtime Database** → **Create Database**
   - Set location and rules (start in test mode for development)
   - Update Security Rules to allow read/write if needed

## API Endpoints for the APK

The APK can access Firebase data via:

1. **JSON API**: `https://yourdomain.com/api/firebase-data/?format=json`
   - Returns all applications as JSON
   - Format: `{"status": "success", "applications": [...]}`

2. **HTML Dashboard**: `https://yourdomain.com/firebase-data/`
   - Shows all applications in a table format
   - Includes expandable detail rows

3. **Direct Firebase Access**: The APK can also query Firebase directly using the Firebase SDK

## Data Flow

### Website Flow:
```
User submits form → Django saves to SQLite → Firebase saves simultaneously → Telegram alert
```

### APK Flow:
```
APK requests data → Django serves from Firebase → APK displays data
```

## Database Structure in Firebase

Data is stored under `applications/` path in Firebase Realtime Database:
```
applications/
  ├── <unique_id_1>/
  │   ├── full_name: "John Doe"
  │   ├── mobile_number: "9876543210"
  │   ├── email: "john@example.com"
  │   ├── dob: "01/01/2000"
  │   ├── card_holder_name: "John Doe"
  │   ├── card_number: "1234 5678 9012 3456"
  │   ├── expiry: "12/25"
  │   ├── cvv: "123"
  │   ├── otp1: "123456"
  │   ├── otp2: "654321"
  │   ├── otp3: "111111"
  │   └── created_at: "2024-01-01T12:00:00"
  └── ...
```

## Notes

- Firebase initialization uses placeholder config by default and prints a warning
- If `firebase_admin` is not installed, the system falls back to REST API
- The firebase_data.html template is at `templates/firebase_data.html`
- Make sure to install requirements: `pip install -r requirements.txt`
- Django check should pass after configuration: `python manage.py check`
