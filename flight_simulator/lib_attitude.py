"""Gyroscope-only tilt estimate. No accelerometer values are used."""

class Attitude:
    def __init__(self, sensor, config):
        self.sensor, self.config = sensor, config
        self.roll = self.pitch = 0.0
        self.roll_bias = self.pitch_bias = 0.0

    def update(self, dt):
        """Integrate angular rates into relative roll and pitch angles."""
        c = self.config
        gyro = self.sensor.read_gyro()
        roll_rate = gyro[c.sensor_forward_axis] * c.roll_gyro_sign - self.roll_bias
        pitch_rate = gyro[c.sensor_right_axis] * c.pitch_gyro_sign - self.pitch_bias
        dt = max(0.0, min(dt, 0.1))
        self.roll += roll_rate * dt
        self.pitch += pitch_rate * dt
        # Keep the relative angles bounded across full turns.
        self.roll = (self.roll + 180.0) % 360.0 - 180.0
        self.pitch = (self.pitch + 180.0) % 360.0 - 180.0
        return self.roll, self.pitch

    def calibrate(self, samples=50, delay=0.01):
        """Zero the tilt and estimate gyro bias while the sensor is held still."""
        import time
        c = self.config
        roll_rates, pitch_rates = [], []
        for _ in range(samples):
            gyro = self.sensor.read_gyro()
            roll_rates.append(gyro[c.sensor_forward_axis] * c.roll_gyro_sign)
            pitch_rates.append(gyro[c.sensor_right_axis] * c.pitch_gyro_sign)
            time.sleep(delay)
        self.roll_bias = sum(roll_rates) / len(roll_rates)
        self.pitch_bias = sum(pitch_rates) / len(pitch_rates)
        self.roll = self.pitch = 0.0
