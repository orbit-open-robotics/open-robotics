#
#
from orbit.rotary_encoder import RotaryEncoder
from machine import Pin, I2C
from ssd1306 import SSD1306_I2C
from servo import Servo

class ServoTester:
    def __init__(self, sw = 18, dt = 17, clk = 16, scl = 9, sda = 8, servo_pin = 15):
        self.servo = Servo(pin_id = servo_pin)
        self.angle = 90
        self.servo.write(self.angle)
        
        # Rotary encoder
        self.encoder = RotaryEncoder(
            sw=sw,
            dt=dt,
            clk=clk,
            on_left_func = self.decrease_angle,
            on_right_func = self.increase_angle,
            on_button_down_func = self.home
            )
        
        # Set up OLED
        width = 128
        height = 64

        i2c = I2C(0, scl=Pin(scl), sda=Pin(sda), freq=200000)
        print('I2C Address      : ' + hex(i2c.scan()[0]).upper())
        print('I2C Configuration: ' + str(i2c))

        self.oled = SSD1306_I2C(width, height, i2c)
        self.display_angle()
        
    def start(self):
        self.encoder.start()
        
    def increase_angle(self):
        self.angle = min(180, self.angle + 5)
        self.servo.write(self.angle)
        self.display_angle()
        
    def decrease_angle(self):
        self.angle = max(0, self.angle - 5)
        self.servo.write(self.angle)
        self.display_angle()
        
    def home(self):
        self.angle = 90
        self.servo.write(self.angle)
        self.display_angle()
        
    def display_angle(self):
        self.oled.fill(0)
        self.oled.text(f'Angle: {self.angle}', 30, 20)
        self.oled.show()
        
if __name__ == '__main__':
    servoTester = ServoTester()
    servoTester.start()
    
    