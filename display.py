"""Display module for the fermentation chamber project."""

from machine import Pin, I2C
import ssd1306

from state import State
from menu import Menu

class Display:
    """Class to manage the OLED display."""

    def __init__(self, config: dict):
        """Initialize the display with the given configuration."""
        self._width = config.get("width", 128)
        self._height = config.get("height", 64)
        self._sda_pin = config.get("sda", 0)
        self._scl_pin = config.get("scl", 1)
        self._frequency = config.get("frequency", 400000)

        # Initialize I2C and OLED display
        self.i2c = I2C(0, sda=Pin(self._sda_pin), scl=Pin(self._scl_pin), freq=self._frequency)
        self.oled = ssd1306.SSD1306_I2C(self._width, self._height, self.i2c)
        
        self.oled.fill(0)
        self.view = "State"  # Will be set later

    def clear(self):
        """Clear the display."""
        self.oled.fill(0)
        self.oled.show()

    def display_state(self, state: State):
        """Display the current state on the OLED."""
        self.clear()
        y = 0
        self.oled.text(f"T_in: {state.get('T_in'): .0f} / {state.get('T_set'): .0f}C", 0, y)
        y += 10
        self.oled.text(f"T_out: {state.get('T_out'): .0f}C", 0, y)
        y += 10
        self.oled.text(f"H: {state.get('Humidity'): .0f} / {state.get('Humidity_set'): .0f}%", 0, y)
        y += 10
        self.oled.text(f"Fan: {state.get('Fan'): .0f}", 0, y)
        y += 10
        self.oled.text(f"Heater: {state.get('Heater'): .0f}", 0, y)
        y += 10
        self.oled.text("Menu: Confirm", 0, y)
        self.oled.show()
        self.view = "State"  # Store the state for later use

    def display_menu_choose_setting(self, menu: Menu):
        self.clear()
        y = 0
        self.oled.text("Choose setting:", 0, y)
        y += 10
        for index, item in enumerate(menu.items):
            prefix = "-> " if index == menu.selected else "   "
            self.oled.text(f"{prefix}{item}", 0, y)
            y += 10
        self.oled.show()
        self.view = "Menu"  # Store the state for later use

    def set_temperature_display(self, temperature: float):
        self.clear()
        self.oled.text("Set Temperature:", 0, 0)
        self.oled.text(f"{temperature: .0f}C", 0, 10)
        self.oled.show()
        self.view = "Set_Temperature"  # Store the state for later use

    def set_humidity_display(self, humidity: float):
        self.clear()
        self.oled.text("Set Humidity:", 0, 0)
        self.oled.text(f"{humidity: .0f}%", 0, 10)
        self.oled.show()
        self.view = "Set_Humidity"  # Store the state for later use
