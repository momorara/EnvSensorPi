"""Monitor BCM GPIO 6 and report switch state and press events."""
import sys
import time

from config import CONFIG
from lib_switch import GPIOSwitch, LONG_PRESS, SHORT_PRESS


def main():
    switch = None
    try:
        switch = GPIOSwitch(CONFIG.switch_gpio, pull_up=False)
        print("|********************************|")
        print("|   GPIO switch monitor          |")
        print("|********************************|")
        print(f"Monitoring BCM GPIO {CONFIG.switch_gpio} (physical pin 31).")
        print("Connect the switch between GPIO 6 and 3.3V.")
        print("Press briefly for SHORT_PRESS; hold for 2 seconds for LONG_PRESS.")
        print("Press Ctrl+C to exit.\n")

        previous_state = switch.is_pressed
        print("sw_on" if previous_state else "sw_off")
        while True:
            event = switch.poll()
            current_state = switch.is_pressed
            if current_state != previous_state:
                print("sw_on" if current_state else "sw_off")
                previous_state = current_state
            if event == SHORT_PRESS:
                print("SHORT_PRESS")
            elif event == LONG_PRESS:
                print("LONG_PRESS")
            time.sleep(0.01)
    except (RuntimeError, OSError) as exc:
        print(f"Unable to start switch monitor: {exc}", file=sys.stderr)
        return 1
    except KeyboardInterrupt:
        print("\nProgram stopped.")
    finally:
        if switch is not None:
            switch.close()
            print("GPIO resource released.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
