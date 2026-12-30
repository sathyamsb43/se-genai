import pyautogui
import time

pyautogui.FAILSAFE = True
pyautogui.PAUSE = 1.0

pyautogui.moveTo(600, 500, duration=1)
time.sleep(1)
# pyautogui.moveTo(100, 500, duration=1)
# time.sleep(1)
# pyautogui.click(100, 400)
# pyautogui.leftClick(100, 400)
# pyautogui.rightClick(100, 400)
# pyautogui.doubleClick(100, 400)
# pyautogui.position()
# print(pyautogui.position())
# pyautogui.dragTo(200, 200, duration=1, button='left')
pyautogui.scroll(-10)
time.sleep(1)
pyautogui.scroll(10)
time.sleep(1)
