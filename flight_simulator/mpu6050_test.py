#!/usr/bin/env python3
"""Preflight test using the same MPU6050 driver as the flight simulator."""

import time

from lib_MPU6050 import MPU6050


def main() -> int:
    try:
        sensor = MPU6050(bus_number=1, address=0x68)
    except (OSError, RuntimeError) as exc:
        print(f"MPU6050を初期化できません: {exc}")
        print("I2C有効化、/dev/i2c-1の権限、配線、I2Cアドレス0x68を確認してください。")
        return 1

    try:
        try:
            identity = sensor.bus.read_byte_data(sensor.address, 0x75)
            print(f"I2C応答あり: address=0x{sensor.address:02X}, WHO_AM_I=0x{identity:02X}")
        except OSError as exc:
            print(f"WHO_AM_I確認を省略します ({exc})")

        print("=== MPU6050 preflight test ===")
        print("フライトシミュレータと同じ lib_MPU6050.MPU6050.read() で計測します。")
        print("センサーを静止させた状態から始めてください。Ctrl+Cで終了します。")

        while True:
            accel, gyro = sensor.read()
            print(
                f"A[g]=[{accel[0]:7.3f}, {accel[1]:7.3f}, {accel[2]:7.3f}]  "
                f"G[deg/s]=[{gyro[0]:8.2f}, {gyro[1]:8.2f}, {gyro[2]:8.2f}]"
            )
            time.sleep(0.1)
    except KeyboardInterrupt:
        print("\nテストを終了しました。")
        return 0
    except OSError as exc:
        print(f"I2C読み取りエラー: {exc}")
        print("MPU6050またはI2C接続を確認してください。")
        return 1
    finally:
        sensor.close()


if __name__ == "__main__":
    raise SystemExit(main())
