"""Raspberry Pi vector flight simulator. Run with: python3 main.py"""
import math
import sys
import time
import pygame
from config import CONFIG
from lib_MPU6050 import MPU6050
from lib_attitude import Attitude
from lib_flight import FlightModel
from lib_display import Display
from lib_switch import GPIOSwitch, PRESSED


def _deadzone(value, threshold):
    if abs(value) <= threshold:
        return 0.0
    return math.copysign((abs(value) - threshold) / (30.0 - threshold), value)


def main():
    sensor = switch = display = None
    try:
        print("Connecting to MPU6050...")
        sensor = MPU6050(CONFIG.i2c_bus, CONFIG.mpu6050_address)
        # Verify the gyro I2C path; Attitude uses accel + gyro for control.
        sensor.read_gyro()
        switch = GPIOSwitch(CONFIG.switch_gpio)
        attitude = Attitude(sensor, CONFIG)
        print("Keep the sensor still: calibrating gyro zero and neutral tilt...")
        attitude.calibrate()
        flight = FlightModel(CONFIG)
        display = Display(CONFIG)
        last_sample = time.monotonic()
        next_sample = last_sample
        filtered_roll = filtered_pitch = 0.0
        missiles = []
        impact_effects = []
        last_projectile_update = last_sample
        display_message = None
        display_message_until = 0.0
        print("Ready. Press SPACE to start; GPIO 6 fires; ESC exits.")

        while True:
            now = time.monotonic()
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    return
                if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                    return
                if (event.type == pygame.KEYDOWN
                        and not getattr(event, "repeat", False)
                        and not flight.state.crashed):
                    if event.key == pygame.K_UP:
                        flight.adjust_map_speed(CONFIG.map_speed_step)
                    elif event.key == pygame.K_DOWN:
                        flight.adjust_map_speed(-CONFIG.map_speed_step)
                if (event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE
                        and not getattr(event, "repeat", False)):
                    if flight.state.crashed or flight.state.map_edge:
                        attitude.calibrate()
                        flight.reset()
                        filtered_roll = filtered_pitch = 0.0
                        flight.state.running = True
                    elif not flight.state.running:
                        # Recalibrate gyro bias and neutral accelerometer tilt before each flight.
                        attitude.calibrate()
                        filtered_roll = filtered_pitch = 0.0
                        flight.state.running = True
                    else:
                        flight.state.running = False
            button_event = switch.poll(now)
            if button_event == PRESSED:
                if flight.state.running and not flight.state.crashed:
                    aircraft_speed = flight.state.speed * CONFIG.map_speed_factor
                    missile_speed = aircraft_speed * CONFIG.missile_speed_multiplier
                    if missile_speed > 0.0:
                        missiles.append(display.scene.create_missile(
                            flight.state.map_x, flight.state.map_z,
                            flight.state.heading, flight.state.altitude, missile_speed))
                        display_message = f"MISSILE {missile_speed:.0f} m/s"
                    else:
                        display_message = "SPEED REQUIRED TO FIRE"
                    display_message_until = now + 0.6
                elif not flight.state.crashed:
                    display_message = "START FLIGHT TO FIRE"
                    display_message_until = now + 0.9

            projectile_dt = min(max(now - last_projectile_update, 0.0), 0.1)
            last_projectile_update = now
            active_missiles = []
            shot_segments = []
            for missile in missiles:
                missile["previous_endpoint"] = missile["endpoint"]
                done, hit = display.scene.advance_missile(
                    missile, missile["speed"] * projectile_dt, CONFIG.missile_range)
                if hit:
                    display_message = "BUILDING DESTROYED"
                    display_message_until = now + 0.9
                    impact_effects.append((missile["previous_endpoint"], missile["endpoint"],
                                           missile["heading"], now + 0.18))
                elif done and missile["distance"] >= CONFIG.missile_range:
                    display_message = f"NO HIT - {CONFIG.missile_range:.0f}m RANGE"
                    display_message_until = now + 0.9
                if not done:
                    active_missiles.append(missile)
                    shot_segments.append((missile["previous_endpoint"], missile["endpoint"],
                                          False, missile["heading"]))
            missiles = active_missiles
            impact_effects = [effect for effect in impact_effects if effect[3] > now]
            shot_segments.extend((start, end, True, missile_heading)
                                 for start, end, missile_heading, _expires in impact_effects)

            if now >= next_sample:
                dt = now - last_sample
                last_sample = now
                next_sample = now + CONFIG.sample_period
                roll_deg, pitch_deg = attitude.update(dt)
                roll_deg = max(-CONFIG.max_input_tilt, min(CONFIG.max_input_tilt, roll_deg))
                pitch_deg = max(-CONFIG.max_input_tilt, min(CONFIG.max_input_tilt, pitch_deg))
                roll_target = _deadzone(roll_deg, CONFIG.dead_zone)
                pitch_target = _deadzone(pitch_deg, CONFIG.dead_zone)
                k = CONFIG.input_smoothing
                filtered_roll += k * (roll_target - filtered_roll)
                filtered_pitch += k * (pitch_target - filtered_pitch)
                flight.update(filtered_roll, filtered_pitch, dt)
                if flight.state.running:
                    impact = display.scene.check_collision(
                        flight.state.map_x, flight.state.map_z, flight.state.altitude)
                    if impact:
                        flight.state.running = False
                        flight.state.crashed = True
                        flight.state.crash_reason = 'BUILDING COLLISION'

            message = display_message if now < display_message_until else None
            display.draw(flight.state, filtered_roll, filtered_pitch,
                         message=message, shots=shot_segments)
            display.clock.tick(CONFIG.fps)

    except (OSError, RuntimeError) as exc:
        print(f"Startup/runtime error: {exc}", file=sys.stderr)
        print("Check I2C is enabled, MPU6050 wiring/address, and GPIO switch wiring.", file=sys.stderr)
        return 1
    finally:
        if display is not None:
            display.close()
        if switch is not None:
            switch.close()
        if sensor is not None:
            sensor.close()
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
