#
# PlantWaterer
#
from moisture_sensor import MoistureSensor
from time import sleep

class PlantWaterer:
    def __init__(self,
                 moisture_sensor,
                 check_interval = 5,
                 water_plant_func = None
                 ):
        self._moisture_sensor = moisture_sensor
        self._check_interval = check_interval
        self._water_plant_func = water_plant_func
    
    def start(self):
        while True:
            needs_water = self._moisture_sensor.needs_water()
            self._moisture_sensor.display_state()
            if needs_water:
                print('Needs water')
                self.water_plant()
            else:
                print('Does not need water')
            sleep(self._check_interval)
    
    def water_plant(self):
        if self._water_plant_func is not None:
            self._water_plant_func()
            return
        
        print('--- Watering plant')
        
        
        
if __name__ == '__main__':
    sensor = MoistureSensor(
        oled_sda_pin = 0,
        oled_scl_pin = 1,
        check_interval = 0.5,
        led_pin = 6,
        buzzer_pin = 22)
    waterer = PlantWaterer(moisture_sensor = sensor)
    waterer.start()
