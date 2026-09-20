import time
from pynput.mouse import Controller

mouse = Controller()

print("Move your mouse over another application in 5 seconds...")
time.sleep(5)

mouse.move(300, 0)

print("Done.")