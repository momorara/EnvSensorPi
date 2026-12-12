"""Hardware, controls, and display settings for the flight simulator."""
from dataclasses import dataclass

@dataclass(frozen=True)
class Config:
    # BCM GPIO numbering. With pull_up=False, the switch connects GPIO 6 to 3.3V when pressed.
    switch_gpio: int = 6
    i2c_bus: int = 1
    mpu6050_address: int = 0x68
    sample_period: float = 0.020
    complementary_alpha: float = 0.98
    screen_width: int = 1024
    screen_height: int = 768
    fps: int = 50
    max_input_tilt: float = 30.0
    max_bank: float = 45.0
    turn_sensitivity: float = 2.0
    max_pitch: float = 25.0
    vertical_sensitivity: float = 6.0
    dead_zone: float = 1.5
    input_smoothing: float = 0.18
    initial_altitude: float = 500.0
    initial_speed: float = 90.0
    map_speed_factor: float = 24.0 / 90.0
    map_speed_step: float = 2.0
    missile_range: float = 600.0
    missile_speed_multiplier: float = 5.0
    map_size: float = 5000.0
    max_altitude: float = 9999.0

    # Calibrated to the observed handheld orientation: X = left/right,
    # Y = forward/back, and Z = out of the board (up when level).
    sensor_forward_axis: int = 1  # Y
    sensor_right_axis: int = 0    # X
    sensor_up_axis: int = 2       # Z
    sensor_forward_sign: float = 1.0
    sensor_right_sign: float = 1.0
    sensor_up_sign: float = 1.0
    roll_gyro_sign: float = 1.0
    pitch_gyro_sign: float = 1.0

CONFIG = Config()
