import sys
import os

# Add project root to path so all modules can find each other
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))
os.environ.setdefault("OPENWEATHER_API_KEY", "test_key")