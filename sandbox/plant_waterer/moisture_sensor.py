#
# MoistureSensor
# Can be a standalone sensor with alerts, or
# used by a Waterer device
#
from machine import Pin, ADC
from time import sleep, sleep_ms

DRY_RAW = 54_000      # reading in dry air
WET_RAW = 21_000      # reading in water

class MoistureSensor:
    def __init__(self,
                 sensor_pin = 26,
                 check_interval = 5,
                 moist_level = 45,
                 dry_level = 30,
                 display_state_func = None):
        self._sensor = ADC(Pin(sensor_pin))
        self._check_interval = check_interval
        self._moist_level = moist_level
        self._dry_level = dry_level
        self._display_state_func = display_state_func
        
        try:
            self._led = Pin("LED", Pin.OUT)
        except Exception:
            self._led = Pin(25, Pin.OUT)
        
    @property
    def moist_level(self):
        return self._moist_level
    
    @moist_level.setter
    def moist_level(self, value):
        if value < 0 or value > 100:
            raise ValueError("moist_level must be between 0 and 100")
        self._moist_level = value
               
    def get_raw_value(self):
        num_samples = 5
        raw = 0
        for i in range(num_samples):
            raw += self._sensor.read_u16()
            sleep_ms(10)
        return raw // num_samples
    
    def get_moisture(self):
        raw = self.get_raw_value()
        return max(0, min(100, 100 * (DRY_RAW - raw) / (DRY_RAW - WET_RAW)))
    
    def needs_water(self, moisture = None):
        if moisture is None: moisture = self.get_moisture()
        return moisture < self._moist_level
    
    def monitor(self):
        while True:
            raw_value = self.get_raw_value()
            moisture = self.get_moisture()
            needs_water = self.needs_water(moisture)
            self.display_state(needs_water)
            print(f'{raw_value} {moisture} {needs_water}')
            sleep(self._check_interval)
            
    def display_state(self, needs_water = None):
        if needs_water is None:
            needs_water = self.needs_water()
            
        if self._display_state_func is not None:
            self.__display_state_func(needs_water)
            return
        
        if needs_water: self._led.on()
        else: self._led.off()
            

if __name__ == "__main__":
    sensor = MoistureSensor()
    sensor.monitor()

            