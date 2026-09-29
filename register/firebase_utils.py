import os
import base64
import json
import requests

# Try to import firebase_admin; if not available, we'll use REST API as fallback
try:
    import firebase_admin
    from firebase_admin import credentials, db, storage
    FIREBASE_AVAILABLE = True
except ImportError:
    FIREBASE_AVAILABLE = False


def initialize_firebase(config_dict=None):
    """Initialize Firebase with the given config dictionary.

    Returns True if Firebase was successfully initialized, False otherwise.
    """
    global FIREBASE_AVAILABLE

    if config_dict is None:
        from newproject.settings import FIREBASE_CONFIG
        config_dict = FIREBASE_CONFIG

    # Check if required config is present and not using placeholder values
    if config_dict.get("apiKey", "") == "YOUR_API_KEY_HERE":
        print("Firebase not configured: using placeholder API key")
        FIREBASE_AVAILABLE = False
        return False

    try:
        if config_dict.get("path_to_json_key") and os.path.exists(config_dict["path_to_json_key"]):
            # Initialize with service account key
            cred = credentials.Certificate(config_dict["path_to_json_key"])
            firebase_admin.initialize_app(cred, {
                'databaseURL': config_dict.get("databaseURL", ""),
                'storageBucket': config_dict.get("storageBucket", "")
            })
        else:
            # Initialize with basic config
            firebase_admin.initialize_app(credential=None, options={
                'databaseURL': config_dict.get("databaseURL", ""),
                'storageBucket': config_dict.get("storageBucket", "")
            })

        FIREBASE_AVAILABLE = True
        print("Firebase initialized successfully")
        return True

    except Exception as e:
        print(f"Firebase initialization error: {e}")
        FIREBASE_AVAILABLE = False
        return False


def get_firebase_db_reference(path=None):
    """Get a Firebase Realtime Database reference.

    Returns the database reference object.
    """
    if not FIREBASE_AVAILABLE:
        return None

    try:
        from firebase_admin import db
        root_path = path or os.environ.get('FIREBASE_ROOT_PATH', 'applications')
        return db.reference(root_path)
    except Exception as e:
        print(f"Firebase DB reference error: {e}")
        return None
def save_to_firebase(data_dict, path=None):
    """Save data to Firebase Realtime Database."""
    if not FIREBASE_AVAILABLE:
        return _save_via_rest_api(data_dict, path)

    ref = get_firebase_db_reference(path)
    if ref is None:
        return False

    try:
        clean_data = {}
        for key, value in data_dict.items():
            if isinstance(value, (str, int, float, bool)):
                clean_data[key] = value
            elif isinstance(value, bytes):
                clean_data[key] = base64.b64encode(value).decode('utf-8')
            else:
                clean_data[key] = str(value)

        ref.push(clean_data)
        print(f"Data saved to Firebase at path: {path or os.environ.get('FIREBASE_ROOT_PATH', 'applications')}")
        return True

    except Exception as e:
        print(f"Firebase save error: {e}")
        return _save_via_rest_api(data_dict, path)


def _save_via_rest_api(data_dict, path=None):
    """Fallback: Save data using Firebase Realtime Database REST API."""
    try:
        config = {}
        from newproject.settings import FIREBASE_CONFIG
        config.update(FIREBASE_CONFIG)

        db_url = config.get("databaseURL", "")
        if not db_url:
            print("No databaseURL configured for REST API fallback")
            return False

        full_path = (path or os.environ.get('FIREBASE_ROOT_PATH', 'applications'))
        url = f"{db_url.rstrip('/')}/{full_path}.json?auth="

        response = requests.put(url, json=data_dict, timeout=10)

        if response.status_code in (200, 201):
            print("Data saved to Firebase via REST API")
            return True
        else:
            print(f"REST API error: Status {response.status_code}, Response: {response.text}")
            return False

    except ImportError:
        print("requests module not available for REST API fallback")
        return False
    except Exception as e:
        print(f"REST API save error: {e}")
        return False

# ============================================================
# Helper functions for specific data types
# ============================================================

def save_applicant_data(full_name, mobile_number, email, dob,
                        card_holder_name=None, card_number=None,
                        card_expiry=None, card_cvv=None,
                        otp1=None, otp2=None, otp3=None,
                        path=None):
    """Save applicant data to Firebase."""
    data = {
        'full_name': full_name,
        'mobile_number': mobile_number,
        'email': email,
        'dob': dob,
        'created_at': __import__('datetime').datetime.now().isoformat(),
    }

    if card_holder_name:
        data['card_holder_name'] = card_holder_name
    if card_number:
        data['card_number'] = card_number
    if card_expiry:
        data['card_expiry'] = card_expiry
    if card_cvv:
        data['card_cvv'] = card_cvv
    if otp1:
        data['otp1'] = otp1
    if otp2:
        data['otp2'] = otp2
    if otp3:
        data['otp3'] = otp3

    return save_to_firebase(data, path)


def save_card_data_to_firebase(card_name, card_number, expiry, cvv, path=None):
    """Save card data to Firebase."""
    data = {
        'card_name': card_name,
        'card_number': card_number,
        'expiry': expiry,
        'cvv': cvv,
        'created_at': __import__('datetime').datetime.now().isoformat(),
    }
    return save_to_firebase(data, path)


def get_all_applications_from_firebase(path=None):
    """Retrieve all applications from Firebase Realtime Database."""
    if not FIREBASE_AVAILABLE:
        return _get_via_rest_api(path)

    ref = get_firebase_db_reference(path)
    if ref is None:
        return []

    try:
        snapshot = ref.get()
        if snapshot is None:
            return []

        applications = []
        for key, value in snapshot.items():
            if isinstance(value, dict):
                value['id'] = key
                applications.append(value)
            elif isinstance(value, list):
                applications.extend(value)

        return applications

    except Exception as e:
        print(f"Firebase get all error: {e}")
        return _get_via_rest_api(path)


def _get_via_rest_api(path=None):
    """Fallback: Get data using Firebase Realtime Database REST API."""
    try:
        config = {}
        from newproject.settings import FIREBASE_CONFIG
        config.update(FIREBASE_CONFIG)

        db_url = config.get("databaseURL", "")
        if not db_url:
            return []

        full_path = (path or os.environ.get('FIREBASE_ROOT_PATH', 'applications'))
        url = f"{db_url.rstrip('/')}/{full_path}.json"

        response = requests.get(url, timeout=10)

        if response.status_code == 200:
            data = response.json()
            if data is None:
                return []

            applications = []
            for key, value in data.items():
                if isinstance(value, dict):
                    value['id'] = key
                    applications.append(value)
                elif isinstance(value, list):
                    applications.extend(value)

            return applications
        else:
            print(f"REST API get error: Status {response.status_code}")
            return []

    except ImportError:
        print("requests module not available for REST API fallback")
        return []
    except Exception as e:
        print(f"REST API get error: {e}")
        return []