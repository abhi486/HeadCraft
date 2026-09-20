import time
from pynput.keyboard import Controller

keyboard = Controller()

print("Minecraft should be running with a world loaded.")
input("Press ENTER, then click Minecraft...")
print("Click Minecraft now.")

for i in range(3, 0, -1):
    print(i)
    time.sleep(1)

print(">>> PRESSING W <<<")
keyboard.press('w')

time.sleep(5)

print(">>> RELEASING W <<<")
keyboard.release('w')

print("Done.")