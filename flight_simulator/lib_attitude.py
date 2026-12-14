"""Complementary-filter attitude estimate using the MPU6050 accelerometer and gyro."""
import math
import time


class Attitude:
    def __init__(self, sensor, config):
        self.sensor, self.config = sensor, config
        self.roll = self.pitch = 0.0
        self.roll_bias = self.pitch_bias = 0.0
        self.neutral_roll = self.neutral_pitch = 0.0

    @staticmethod
    def _wrap_degrees(angle):
        return (angle + 180.0) % 360.0 - 180.0

    def _accel_angles(self, accel):
        """Angles for the configured board axes (X right, Y forward, Z up)."""
        c = self.config
        ax = accel[c.sensor_right_axis] * c.sensor_right_sign
        ay = accel[c.sensor_forward_axis] * c.sensor_forward_sign
        az = accel[c.sensor_up_axis] * c.sensor_up_sign
        roll = -math.degrees(math.atan2(ax, math.hypot(ay, az)))
        pitch = math.degrees(math.atan2(ay, math.hypot(ax, az)))
        return roll * c.roll_gyro_sign, pitch * c.pitch_gyro_sign

    def update(self, dt):
        """Fuse gyro rate (short-term motion) with accelerometer tilt (long-term reference)."""
        c = self.config
        accel, gyro = self.sensor.read()
        dt = max(0.0, min(dt, 0.1))

        roll_rate = gyro[c.sensor_forward_axis] * c.roll_gyro_sign - self.roll_bias
        pitch_rate = gyro[c.sensor_right_axis] * c.pitch_gyro_sign - self.pitch_bias
        accel_roll, accel_pitch = self._accel_angles(accel)
        accel_roll = self._wrap_degrees(accel_roll - self.neutral_roll)
        accel_pitch = self._wrap_degrees(accel_pitch - self.neutral_pitch)

        alpha = min(1.0, max(0.0, c.complementary_alpha))
        self.roll = alpha * (self.roll + roll_rate * dt) + (1.0 - alpha) * accel_roll
        self.pitch = alpha * (self.pitch + pitch_rate * dt) + (1.0 - alpha) * accel_pitch
        self.roll = self._wrap_degrees(self.roll)
        self.pitch = self._wrap_degrees(self.pitch)
        return self.roll, self.pitch

    def calibrate(self, samples=50, delay=0.01):
        """Record the neutral board tilt and average gyro bias while held still."""
        c = self.config
        roll_rates, pitch_rates = [], []
        roll_angles, pitch_angles = [], []
        for _ in range(samples):
            accel, gyro = self.sensor.read()
            roll_rates.append(gyro[c.sensor_forward_axis] * c.roll_gyro_sign)
            pitch_rates.append(gyro[c.sensor_right_axis] * c.pitch_gyro_sign)
            roll, pitch = self._accel_angles(accel)
            roll_angles.append(roll)
            pitch_angles.append(pitch)
            time.sleep(delay)

        self.roll_bias = sum(roll_rates) / len(roll_rates)
        self.pitch_bias = sum(pitch_rates) / len(pitch_rates)
        self.neutral_roll = sum(roll_angles) / len(roll_angles)
        self.neutral_pitch = sum(pitch_angles) / len(pitch_angles)
        self.roll = self.pitch = 0.0
