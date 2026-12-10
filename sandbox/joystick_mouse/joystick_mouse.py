from machine import Pin, ADC
from time import sleep, sleep_ms
import usb.device
from usb.device.mouse import MouseInterface
# import usb_device_mouse
# To use:
# 1. set use_usb to True
# 2. save as main.py
# 3. disconnect and reconnect the pico

DEADZONE = 0.12     # fraction of full stick travel that is ignored, 0..1
SPEED = 10          # pixels per update at full deflection

class Axis:
    """One joystick axis: measures its own center, applies a dead zone and
    a squared response curve, and carries fractions of a pixel forward so
    slow movement still works."""

    def __init__(self, adc, invert=False):
        self._adc = adc
        self._sign = -1 if invert else 1
        self._center = 32768
        self._remainder = 0.0

    def calibrate(self, samples=50):
        """Measure the resting position. Call with the stick untouched."""
        total = 0
        for _ in range(samples):
            total += self._adc.read_u16()
            sleep_ms(2)
        self._center = total // samples

    def _normalize(self, raw):
        """Raw reading -> -1.0..1.0, using the measured center."""
        if raw >= self._center:
            v = (raw - self._center) / (65535 - self._center)
        else:
            v = (raw - self._center) / self._center
        return max(-1.0, min(1.0, v))

    def step(self):
        """Whole pixels to move this update."""
        v = self._normalize(self._adc.read_u16())
        mag = abs(v)

        if mag < DEADZONE:
            self._remainder = 0.0                   # no creeping at rest
            return 0

        mag = (mag - DEADZONE) / (1 - DEADZONE)     # eases in from 0
        mag = mag * mag                             # squared curve
        direction = 1 if v > 0 else -1
        self._remainder += self._sign * direction * SPEED * mag

        whole = int(self._remainder)                # truncates toward zero
        self._remainder -= whole                    # keep the fraction
        return whole


class Button:
    """A pull-up button that remembers its previous state.

    Call poll() once per loop, then read:
      down          True while the button is held
      just_pressed  True for one poll, at the moment it goes down
      just_released True for one poll, at the moment it comes up
    """

    def __init__(self, pin_number):
        self._pin = Pin(pin_number, Pin.IN, Pin.PULL_DOWN)

        self._was_down = False
        self.down = False
        self.just_pressed = False
        self.just_released = False

    def poll(self):
        now = self._pin.value() == 1 # pull-down: pressed = high
        self.just_pressed = now and not self._was_down
        self.just_released = self._was_down and not now
        self.down = now
        self._was_down = now


class JoystickMouse:
    def __init__(self,
                 x_pin=28,
                 y_pin=27,
                 left_pin=0,
                 right_pin=1,
                 double_pin=2,
                 use_usb=False):
        self._x = Axis(ADC(x_pin))
        self._y = Axis(ADC(y_pin), invert=False)    # True if up/down is backwards
        self._left   = Button(left_pin)
        self._right  = Button(right_pin)
        self._double = Button(double_pin)

        sleep_ms(500)                               # let the stick settle
        self._x.calibrate()                         # keep hands off the stick
        self._y.calibrate()

        self._m = None
        if use_usb:
            self._m = MouseInterface()
            usb.device.get().init(self._m, builtin_driver=True)

    def read(self):
        return self._x.step(), self._y.step()

    # --- mouse actions -------------------------------------------------

    def left_click(self, hold_ms=30):
        """One full click: down, wait, up."""
        self._m.click_left(True)
        sleep_ms(hold_ms)
        self._m.click_left(False)

    def double_click(self, gap_ms=60):
        """Two full clicks with a short gap between them."""
        self.left_click()
        sleep_ms(gap_ms)
        self.left_click()

    # --- main loop -----------------------------------------------------

    def update(self):
        dx, dy = self.read()
        self._left.poll()
        self._right.poll()
        self._double.poll()

        if self._m is None:                         # debug mode: just print
            print(f'{dx:4} {dy:4}  '
                  f'click={int(self._left.down)} '
                  f'right={int(self._right.down)} '
                  f'double={int(self._double.down)}')
            return

        if dx or dy:
            self._m.move_by(dx, dy)

        # Left click follows the switch: a tap is a click, holding drags.
        if self._left.just_pressed:
            self._m.click_left(True)
        elif self._left.just_released:
            self._m.click_left(False)

        # Right click follows the switch the same way.
        if self._right.just_pressed:
            self._m.click_right(True)
        elif self._right.just_released:
            self._m.click_right(False)

        # Double click fires once per press.
        if self._double.just_pressed:
            self.double_click()

    def start(self):
        while True:
            self.update()
            sleep(0.05)


if __name__ == "__main__":
    #mouse = JoystickMouse(use_usb=True)         # change to True when tuned
    mouse = JoystickMouse(use_usb=True) 
    mouse.start()
