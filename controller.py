import json

from machine import Pin
import time
import onewire, ds18x20

from state import State
from display import Display
from menu import Menu


class Controller:
    def __init__(self, config_file: str):
        """Initialize the controller with a configuration file."""
        config = json.load(open(config_file))

        ow = onewire.OneWire(Pin(config["Temp_in"], Pin.IN))
        self._temp_in_sensor = ds18x20.DS18X20(ow)

        self.display = Display(config["display"])

        conf_button_pin = config["buttons"]["con"]
        self._conf_button = Pin(conf_button_pin, Pin.IN, Pin.PULL_UP)
        self._conf_button.irq(trigger=Pin.IRQ_FALLING, handler=self._handle_conf_button)
        
        self._back_button = Pin(config["buttons"]["back"], Pin.IN, Pin.PULL_UP)
        self._back_button.irq(trigger=Pin.IRQ_FALLING, handler=self._handle_back_button)
        
        self._trA = Pin(config["encoder"]["pin_a"], Pin.IN, Pin.PULL_UP)
        self._trA.irq(trigger=Pin.IRQ_RISING, handler=self._handle_encoder)
        self._trB = Pin(config["encoder"]["pin_b"], Pin.IN, Pin.PULL_UP)

        #We make conf button and encoder push the same for now, we can change later if needed
        self._encoder_push = Pin(config["buttons"]["encoder_push"], Pin.IN, Pin.PULL_UP)
        self._encoder_push.irq(trigger=Pin.IRQ_FALLING, handler=self._handle_conf_button) 


        self.menu = Menu()

        self.state = State()
        self.initialize_state(config)

    def initialize_state(self, config: dict) -> None:
        """Initialize the state of the system."""
        self.state.set("T_in", self.read_temp_in())  # Initialize with current temperature
        self.state.set("T_set", config.get("T_set", 20.0))  # Default set temperature
        self.state.set("Humidity_set", config.get("Humidity_set", 60.0))  # Default set humidity
        self.state.set("T_out", 0.0)  # Placeholder for output temperature
        self.state.set("Humidity", 0.0)  # Placeholder for humidity
        self.state.set("Fan", 0)
        self.state.set("Heater", 0)
        
    def _handle_conf_button(self, pin: Pin) -> None:
        """Handle the configuration button press."""

        if self.display.view == "State":
            self.menu.reset()
            self.display.display_menu_choose_setting(self.menu)

        elif self.display.view == "Menu":
            selected_item = self.menu.items[self.menu.selected]
            if selected_item == "Set temperature":
                self.current_set_temperature = self.state.get("T_set")
                self.display.set_temperature_display(self.current_set_temperature)
            elif selected_item == "Set humidity":
                self.current_set_humidity = self.state.get("Humidity_set")
                self.display.set_humidity_display(self.current_set_humidity)
            elif selected_item == "Back":
                self.display.display_state(self.state)

        elif self.display.view == "Set_Temperature" or self.display.view == "Set_Humidity":
            if self.display.view == "Set_Temperature":
                self.state.set("T_set", self.current_set_temperature)  # Save the current set temperature
            else:
                self.state.set("Humidity_set", self.current_set_humidity)  # Save the current set humidity
            self.display.display_state(self.state)
            # with open("config.json", "r+") as f:
                # config: Dict[str, float] = json.load(f)
                # config["T_set"] = self.state.get("T_set")
                # config["Humidity_set"] = self.state.get("Humidity_set")
            #     f.seek(0)
            #     json.dump(config, f)
        time.sleep_ms(10)  # Debounce delay

    def _handle_back_button(self, pin: Pin) -> None:
        """Handle the back button press."""
        if self.display.view == "Menu":
            self.display.display_state(self.state)
            self.menu.reset()  # Reset menu selection when going back to state view
        elif self.display.view == "Set_Temperature" or self.display.view == "Set_Humidity":
            self.display.display_menu_choose_setting(self.menu)
        time.sleep_ms(10)  # Debounce delay

    def _handle_encoder(self, pin: Pin) -> None:
        """Handle the rotary encoder input."""
        if self._trA.value() != self._trB.value():
            sens = 1
        else:
            sens = -1

        time.sleep_ms(10)  # Short delay to allow for signal stabilization

        
        if self.display.view == "Menu":
            if sens == 1:
                self.menu.next()
            else:
                self.menu.previous()
            self.display.display_menu_choose_setting(self.menu)

        elif self.display.view == "Set_Temperature":
            if sens == 1:
                self.current_set_temperature += 1
            else:
                self.current_set_temperature -= 1
            self.display.set_temperature_display(self.current_set_temperature)

        elif self.display.view == "Set_Humidity":
            if sens == 1:
                self.current_set_humidity += 1
            else:
                self.current_set_humidity -= 1
            self.display.set_humidity_display(self.current_set_humidity)

    def read_temp_in(self) -> float:
        """Read the temperature from the input sensor."""
        roms = self._temp_in_sensor.scan()
        if not roms:
            raise RuntimeError("No DS18X20 sensors found")
        
        rom = roms[0]
        self._temp_in_sensor.convert_temp()
        time.sleep_ms(750)  # Wait for conversion
        temp = self._temp_in_sensor.read_temp(rom)
        return temp
    
    def run(self):
        """Main loop to control the system."""
        while True:
            self.state.set("T_in", self.read_temp_in())
            if self.display.view == "State":
                self.display.display_state(self.state)
            time.sleep(10)  # Update every 10 second


if __name__ == "__main__":
    controller = Controller("config.json")
    print(controller.state)

    
