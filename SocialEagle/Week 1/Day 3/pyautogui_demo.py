import pyautogui
import time
import pyscreeze
from datetime import datetime
pyautogui.FAILSAFE = True  # Enable the fail-safe feature
pyautogui.PAUSE = 0.5  # Set a pause of 0.5 seconds between each PyAutoGUI call

print("Step 1: Open the browser and navigate to weather.com")
time.sleep(2)

pyautogui.hotkey('command', 'space', interval=0.5)  # Open Spotlight search (macOS)
time.sleep(1)
pyautogui.write('Safari', interval=0.15)  # Type 'Safari' to search for the Safari browser
time.sleep(1)
pyautogui.press('enter')  # Press Enter to open Safari
time.sleep(3)  # Wait for Safari to open

#open new tab
pyautogui.hotkey('command', 't', interval=0.5)  # Open a new tab in Safari  

pyautogui.write('https://weather.com', interval=0.15)  # Type the URL for weather.com
pyautogui.press('enter')  # Press Enter to navigate to the website



