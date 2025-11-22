import requests
import subprocess
import time
import os
from datetime import datetime
from geopy.geocoders import Nominatim
from PIL import Image
from io import BytesIO

BOT_TOKEN = "8447667043:AAHBIuwBjPLptctp5TSe7kQ2C8EcqMIdRak"
CHAT_ID = "8107915095"

def send_message(text):
    requests.get(f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage",
                 params={"chat_id": CHAT_ID, "text": text})

def send_photo(path):
    requests.post(f"https://api.telegram.org/bot{BOT_TOKEN}/sendPhoto",
                  data={"chat_id": CHAT_ID},
                  files={"photo": open(path, "rb")})

def get_battery():
    return subprocess.check_output(["termux-battery-status"]).decode("utf-8")

def get_ip():
    return subprocess.check_output(["curl", "-s", "ifconfig.me"]).decode("utf-8")

def get_location():
    loc = subprocess.check_output(["termux-location"]).decode("utf-8")
    return loc

def convert_coordinates_to_address(lat, lon):
    geolocator = Nominatim(user_agent="monitor-app")
    location = geolocator.reverse(f"{lat}, {lon}")
    return location.address if location else "Unknown Location"

def take_screenshot():
    subprocess.call(["screencap", "/sdcard/screen.png"])
    return "/sdcard/screen.png"

# 🚨 MAIN MONITOR LOOP 🚨
previous_wifi = ""
while True:
    try:
        battery = get_battery()
        ip = get_ip()
        
        # Location convert
        raw_loc = get_location()
        lat = raw_loc.split('"latitude":')[1].split(",")[0]
        lon = raw_loc.split('"longitude":')[1].split(",")[0]
        address = convert_coordinates_to_address(lat, lon)

        # WiFi Check
        wifi = subprocess.check_output(["getprop", "dhcp.wlan0.vendorInfo"], text=True).strip()
        if wifi != previous_wifi:
            send_message(f"📶 WiFi Changed:\nPrevious: {previous_wifi}\nNew: {wifi}")
            previous_wifi = wifi

        # Screenshot
        screenshot = take_screenshot()

        final_message = f"""
📡 Real-Time Monitoring Report
🕒 Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

🔋 Battery Info: {battery}
🌐 IP Address: {ip}
📍 Location: {address}
📶 WiFi: {wifi}

🔒 Status: SELF-MONITORING (Legal & Safe)
"""
        send_message(final_message)
        send_photo(screenshot)

        time.sleep(60)  # প্রতি ১০ মিনিট পর রিপোর্ট পাঠাবে

    except Exception as e:
        send_message(f"⚠ Error: {e}")
        time.sleep(60)
