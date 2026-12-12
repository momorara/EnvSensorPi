"""GPIO Zero switch with debounced press, short-press, and long-press events."""
import time

PRESSED = "pressed"
SHORT_PRESS = "short"
LONG_PRESS = "long"


class GPIOSwitch:
    def __init__(self, pin, debounce=0.035, long_press=2.0, pull_up=False):
        try:
            from gpiozero import Button
        except ImportError as exc:
            raise RuntimeError("Install python3-gpiozero to use the physical switch") from exc

        self.pin = pin
        self.long_press = long_press
        try:
            self.button = Button(pin, pull_up=pull_up, bounce_time=debounce)
        except Exception as exc:
            raise RuntimeError(f"Could not initialize gpiozero on BCM GPIO {pin}: {exc}") from exc
        self._stable_pressed = self.button.is_pressed
        self._pressed_at = time.monotonic() if self._stable_pressed else None
        self._long_sent = False

    @property
    def is_pressed(self):
        """Return True while the switch is pressed (GPIO HIGH by default)."""
        return self.button.is_pressed

    def poll(self, now=None):
        now = time.monotonic() if now is None else now
        pressed = self.button.is_pressed

        if pressed != self._stable_pressed:
            self._stable_pressed = pressed
            if pressed:
                self._pressed_at = now
                self._long_sent = False
                return PRESSED
            elif self._pressed_at is not None:
                was_long = self._long_sent
                self._pressed_at = None
                self._long_sent = False
                if not was_long:
                    return SHORT_PRESS

        if (self._stable_pressed and self._pressed_at is not None
                and not self._long_sent
                and now - self._pressed_at >= self.long_press):
            self._long_sent = True
            return LONG_PRESS

        return None

    def close(self):
        self.button.close()
