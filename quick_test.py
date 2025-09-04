#!/usr/bin/env python3
import os
from dotenv import load_dotenv

print("Current working directory:", os.getcwd())
print("Files in current directory:", os.listdir('.'))

# Try to load config.env
config_path = os.path.join(os.getcwd(), 'config.env')
print("Config path:", config_path)
print("Config file exists:", os.path.exists(config_path))

if os.path.exists(config_path):
    load_dotenv(config_path)
    api_key = os.getenv("YELP_API_KEY")
    print("YELP_API_KEY loaded:", "YES" if api_key else "NO")
    if api_key:
        print("First 20 chars:", api_key[:20])
else:
    print("Config file not found!")
