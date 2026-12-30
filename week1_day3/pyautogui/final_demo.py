import os
import re
import subprocess
import time
from datetime import datetime

import pyautogui
import pyperclip
import Quartz
from openpyxl import Workbook, load_workbook
from openpyxl.styles import Alignment, Font

pyautogui.FAILSAFE = True
pyautogui.PAUSE = 0.5

KEY_COMMAND = 0x37
KEY_SPACE = 0x31


def _post_key(keycode, is_down, flags):
    event = Quartz.CGEventCreateKeyboardEvent(None, keycode, is_down)
    Quartz.CGEventSetFlags(event, flags)
    Quartz.CGEventPost(Quartz.kCGHIDEventTap, event)
    time.sleep(0.05)


def open_spotlight():
    """Send Cmd+Space with the Command flag set on the Space event.

    pyautogui.hotkey() presses Command and Space as separate events, and the
    Space event doesn't carry the Command flag, so macOS often doesn't treat
    it as the Spotlight shortcut.
    """
    cmd = Quartz.kCGEventFlagMaskCommand
    _post_key(KEY_COMMAND, True, cmd)
    _post_key(KEY_SPACE, True, cmd)
    _post_key(KEY_SPACE, False, cmd)
    _post_key(KEY_COMMAND, False, 0)
    time.sleep(1.5)  # give Spotlight time to appear


# Step 1: Open Spotlight and launch Chrome
open_spotlight()
pyautogui.write("chrome", interval=0.15)
time.sleep(1)
pyautogui.press("enter")
time.sleep(3)  # Wait for Chrome to open

# Step 2: Open a new tab and navigate to AccuWeather
pyautogui.hotkey('command', 't', interval=0.5)  # Open a new tab
time.sleep(1)
pyautogui.write("https://www.accuweather.com/en/in/chennai/206671/weather-forecast/206671?type=locality&city=chennai", interval=0.5)
pyautogui.press("enter")
time.sleep(3)  # Wait for the page to load

# Step 3: Select all the weather data on the AccuWeather page
pyautogui.hotkey('command', 'a', interval=0.5)  # Select all content
time.sleep(1)
pyautogui.hotkey('command', 'c', interval=0.5)  # Copy the selected content
time.sleep(1)  # Give some time for the copy action to complete
pyautogui.hotkey('command', 'w', interval=0.5)  # Close the AccuWeather tab
time.sleep(1)

# # Step 4: Open TextEdit and paste the copied weather data
# open_spotlight()
# pyautogui.write('textedit', interval=0.15)
# time.sleep(1)
# pyautogui.press("enter")  # Launch TextEdit
# time.sleep(3)  # Wait for TextEdit to open
# # pyautogui.hotkey('command', 'n', interval=0.5)  # New document (skips the file picker)
# # time.sleep(1)
# pyautogui.hotkey('command', 'v', interval=0.5)  # Paste the weather data
# time.sleep(1)

# Switch back to VS Code. Use the full app name: Spotlight's top result for
# "vs code" isn't always VS Code.
open_spotlight()
pyautogui.write('visual studio code', interval=0.1)
time.sleep(1.5)  # let Spotlight finish searching before pressing Enter
pyautogui.press("enter")
time.sleep(2)  # Wait for VS Code to come to the front



# Step 4: Read the copied page text from the clipboard
def extract_weather(page_text):
    """Return a short summary of the current weather from the copied page.

    Looks for the "Current Weather" block on AccuWeather and keeps the first
    few lines after it (time, temperature, RealFeel, condition). Falls back to
    the start of the page if that heading isn't found.
    """
    lines = [line.strip() for line in page_text.splitlines() if line.strip()]
    for i, line in enumerate(lines):
        if line.lower().startswith("current weather"):
            block = []
            for item in lines[i + 1:i + 6]:
                if item.lower() == "more details":
                    break
                block.append(item)
            return " | ".join(block)
    return " | ".join(lines[:10])


def make_comment(weather):
    """Write a short comment based on the temperature and conditions."""
    text = weather.lower()
    match = re.search(r"(-?\d+)\s*°", weather)
    temp = int(match.group(1)) if match else None

    if any(word in text for word in ("thunder", "storm")):
        return "Thunderstorms expected - stay indoors"
    if any(word in text for word in ("rain", "shower", "drizzle")):
        return "Rainy - carry an umbrella"
    if temp is not None and temp >= 35:
        return "Very hot - avoid outdoor activities at midday"
    if temp is not None and temp <= 15:
        return "Cool weather - carry a jacket"
    if temp is not None:
        return "Good for outdoor activities"
    return "Could not read the temperature - check the data"


page_text = pyperclip.paste()
weather_data = extract_weather(page_text) if page_text.strip() else "No data copied"
comment = make_comment(weather_data)
print("Fetched data:", weather_data)
print("Comment:", comment)

# Step 5: Add a row to today's Excel report (created if it doesn't exist yet)
now = datetime.now()
report_dir = os.path.dirname(os.path.abspath(__file__))
report_path = os.path.join(report_dir, f"daily_report_{now:%Y-%m-%d}.xlsx")


def close_in_excel(file_name):
    """Close the workbook in Excel if it's open, without saving.

    Excel keeps its own copy of an open file. If the report is still open from
    an earlier run, opening it again only brings that old window forward, so
    Excel wouldn't show the row added now.
    """
    script = f'''
    if application "Microsoft Excel" is running then
        tell application "Microsoft Excel"
            if exists workbook "{file_name}" then close workbook "{file_name}" saving no
        end tell
    end if
    '''
    result = subprocess.run(["osascript", "-e", script], capture_output=True, text=True)
    if result.returncode != 0:
        print("Could not close the report in Excel:", result.stderr.strip())


close_in_excel(os.path.basename(report_path))

if os.path.exists(report_path):
    wb = load_workbook(report_path)
    ws = wb.active
else:
    wb = Workbook()
    ws = wb.active
    ws.title = "Weather"
    ws.append(["Date & Time", "Fetched Data", "Comment"])
    for cell in ws[1]:
        cell.font = Font(bold=True)
    ws.column_dimensions["A"].width = 20
    ws.column_dimensions["B"].width = 80
    ws.column_dimensions["C"].width = 40

# Store the date as text so every viewer shows it the same way. A real Excel
# date is a serial number (e.g. 46381.70), and some viewers, such as VS Code's
# preview, show that number and ignore the cell's date format.
ws.append([now.strftime("%Y-%m-%d %H:%M:%S"), weather_data, comment])
row = ws.max_row
ws.cell(row=row, column=2).alignment = Alignment(wrap_text=True, vertical="top")

wb.save(report_path)
print("Saved report:", report_path)


# Step 6: Open the report in Excel and take a screenshot
subprocess.run(["open", "-a", "Microsoft Excel", report_path], check=True)
time.sleep(8)  # Excel is slow to start; increase this if the screenshot is too early

screenshot_path = os.path.join(report_dir, f"daily_report_{now:%Y-%m-%d}.png")
pyautogui.screenshot().save(screenshot_path)
print("Saved screenshot:", screenshot_path)
    