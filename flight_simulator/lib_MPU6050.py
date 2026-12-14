"""Minimal MPU6050 driver using the MIT-licensed smbus2 package."""

class MPU6050:
    PWR_MGMT_1 = 0x6B
    ACCEL_XOUT_H = 0x3B
    GYRO_XOUT_H = 0x43
    ACCEL_SCALE = 16384.0  # +/- 2 g
    GYRO_SCALE = 131.0     # +/- 250 degrees/second

    def __init__(self, bus_number=1, address=0x68, bus=None):
        self.address = address
        self._owns_bus = bus is None
        if bus is None:
            try:
                from smbus2 import SMBus
            except ImportError as exc:
                raise RuntimeError("Install python3-smbus2 to use the MPU6050") from exc
            bus = SMBus(bus_number)
        self.bus = bus
        # Wake the sensor; select the internal clock and +/-2g / +/-250 dps ranges.
        self.bus.write_byte_data(self.address, self.PWR_MGMT_1, 0x01)
        self.bus.write_byte_data(self.address, 0x1C, 0x00)
        self.bus.write_byte_data(self.address, 0x1B, 0x00)

    @staticmethod
    def _signed(high, low):
        value = (high << 8) | low
        return value - 65536 if value & 0x8000 else value

    def read_gyro(self):
        """Return X/Y/Z angular rate in degrees per second (gyro only)."""
        raw = self.bus.read_i2c_block_data(self.address, self.GYRO_XOUT_H, 6)
        return tuple(self._signed(raw[i], raw[i + 1]) / self.GYRO_SCALE
                     for i in (0, 2, 4))

    def read(self):
        """Return acceleration in g and angular velocity in degrees/second."""
        # Read each sensor block separately. This also matches the access pattern
        # used by the known-working Raspberry Pi demo on this breakout.
        accel_raw = self.bus.read_i2c_block_data(self.address, self.ACCEL_XOUT_H, 6)
        gyro_raw = self.bus.read_i2c_block_data(self.address, self.GYRO_XOUT_H, 6)
        accel = tuple(self._signed(accel_raw[i], accel_raw[i + 1]) / self.ACCEL_SCALE
                      for i in (0, 2, 4))
        gyro = tuple(self._signed(gyro_raw[i], gyro_raw[i + 1]) / self.GYRO_SCALE
                     for i in (0, 2, 4))
        return accel, gyro

    def close(self):
        if self._owns_bus and hasattr(self.bus, "close"):
            self.bus.close()
