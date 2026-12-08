from machine import Pin, ADC

SIGNAL_MIN = 0
SIGNAL_MAX = 65_535
JOYSTICK_MIN = -10
JOYSTICK_MAX = 10
THRESHOLD = 2

class JoystickMouse:
    def __init__(self, x_pin = 28, y_pin = 27, button_pin = 26):
        self._x = ADC(x_pin)
        self._y = ADC(y_pin)
        self._button = Pin(button_pin, Pin.IN, Pin.PULL_UP)
        self._slope = (JOYSTICK_MAX - JOYSTICK_MIN)/(SIGNAL_MAX - SIGNAL_MIN)
        
    def _signal_to_value(self, signal: int) -> int:
        """Convert a signal [0-65,535] to the value to be transmitted"""
        value = JOYSTICK_MIN + self._slope * (signal - SIGNAL_MIN)
        value = 0 if abs(value) < THRESHOLD else value
        return int(value)
        
    def read(self):
        print(f'{self._x.read_u16()} {self._y.read_u16()} {self._button.value()}')
        #return self._signal_to_value(self._x.read_u16()), self._signal_to_value(self._y.read_u16()), self._button.value()
               
               
if __name__ =="__main__":
    from time import sleep
    mouse = JoystickMouse()
    while True:
        mouse.read()
        #print(f'{x} {y} {b}')
        sleep(0.1)