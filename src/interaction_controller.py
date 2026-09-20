from pynput.mouse import Button, Controller


class InteractionController:

    def __init__(self):
        self.mouse = Controller()

    def interact(self):
        """
        Perform the primary game interaction.

        For the current Minecraft demo this is a
        left-click, which breaks the targeted block.
        """
        self.mouse.click(Button.left)
        print("INTERACTION: LEFT CLICK")