"""Simple arcade flight dynamics driven by pilot tilt."""
from dataclasses import dataclass
import math

@dataclass
class FlightState:
    altitude: float
    speed: float
    heading: float = 0.0
    bank: float = 0.0
    pitch: float = 0.0
    running: bool = False
    distance: float = 0.0
    crashed: bool = False
    map_x: float = 0.0
    map_z: float = 0.0
    map_edge: bool = False
    crash_reason: str = ''

class FlightModel:
    def __init__(self, config):
        self.config = config
        self.reset()

    def reset(self):
        center = self.config.map_size * 0.5
        self.state = FlightState(self.config.initial_altitude, self.config.initial_speed,
                                 map_x=center, map_z=center)

    def adjust_map_speed(self, delta):
        """Adjust displayed map speed by delta m/s, never below zero."""
        factor = self.config.map_speed_factor
        if factor <= 0.0 or self.state.crashed:
            return
        current_map_speed = self.state.speed * factor
        new_map_speed = max(0.0, current_map_speed + delta)
        self.state.speed = new_map_speed / factor

    def update(self, roll_input, pitch_input, dt):
        s, c = self.state, self.config
        dt = min(max(dt, 0.0), 0.1)
        if not s.running:
            return s
        roll_input = max(-1.0, min(1.0, roll_input))
        pitch_input = max(-1.0, min(1.0, pitch_input))
        target_bank = roll_input * c.max_bank
        target_pitch = pitch_input * c.max_pitch
        blend = min(1.0, dt * 4.0)
        s.bank += (target_bank - s.bank) * blend
        s.pitch += (target_pitch - s.pitch) * blend
        turn_rate = (math.degrees(9.81 * math.tan(math.radians(s.bank)) / s.speed)
                     if s.speed > 0.0 else 0.0)
        s.heading = (s.heading + turn_rate * c.turn_sensitivity * dt) % 360.0
        # Pitch controls climb/descent; sensitivity is doubled from the initial value.
        vertical_speed = (s.speed * math.sin(math.radians(s.pitch)) * 0.35
                          * c.vertical_sensitivity)
        next_altitude = s.altitude + vertical_speed * dt
        if next_altitude <= 0.0:
            s.altitude = 0.0
            s.running = False
            s.crashed = True
            s.crash_reason = 'ALTITUDE ZERO'
            return s
        s.altitude = min(c.max_altitude, next_altitude)
        heading = math.radians(s.heading)
        map_speed = s.speed * c.map_speed_factor
        next_x = s.map_x + map_speed * math.sin(heading) * dt
        next_z = s.map_z + map_speed * math.cos(heading) * dt
        if not (0.0 <= next_x <= c.map_size and 0.0 <= next_z <= c.map_size):
            s.map_x = min(c.map_size, max(0.0, next_x))
            s.map_z = min(c.map_size, max(0.0, next_z))
            s.running = False
            s.map_edge = True
            s.crashed = True
            s.crash_reason = 'OUTSIDE MAP'
            return s
        s.map_x, s.map_z = next_x, next_z
        s.distance += map_speed * dt
        return s
