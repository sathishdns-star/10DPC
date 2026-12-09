import pyautogui
import time
import pyscreeze

'''
pyautogui.typewrite("Hello, World!", interval=0.1)  # Type "Hello, World!" with a delay of 0.1 seconds between each character

#hot keys
pyautogui.hotkey('cmd', 'c')  # Press Ctrl+C   
pyautogui.hotkey('cmd', 'v')  # Press Ctrl+V
pyautogui.hotkey('cmd', 'a')  # Press Ctrl+A
pyautogui.hotkey('cmd', 'z')  # Press Ctrl+Z

#single press
pyautogui.press('enter')  # Press the Enter key
pyautogui.press('tab')    # Press the Tab key
pyautogui.press('space')  # Press the Space key
pyautogui.press('backspace')  # Press the Backspace key


#holding down a key
pyautogui.keyDown('shift')  # Hold down the Shift key
pyautogui.typewrite("this is uppercase")   # Hold down the Ctrl key
'''

screenshot = pyautogui.screenshot()  # Take a screenshot of the entire screen
screenshot.save('screenshot.png')  # Save the screenshot as 'screenshot.png'
