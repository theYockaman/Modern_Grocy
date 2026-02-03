"""
Configuration file for Modern Grocy
Copy this file to config.py and update with your Grocy instance details
"""

# Grocy API Configuration
GROCY_URL = "http://grocy:80"  # URL of your Grocy instance
GROCY_API_KEY = "your-api-key-here"  # Your Grocy API key

# Flask Configuration
SECRET_KEY = "change-this-to-a-random-secret-key"
DEBUG = False

# Application Settings
DEFAULT_QUANTITY = 1
ENABLE_BARCODE_SCANNER = True
ENABLE_VOICE_COMMANDS = False
OFFLINE_MODE = True

# UI Settings
THEME = "light"  # Options: light, dark
DEFAULT_VIEW = "mobile"  # Options: mobile, tablet, desktop, appliance
