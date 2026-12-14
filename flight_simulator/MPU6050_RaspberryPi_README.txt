MPU6050 Raspberry Pi テスト
============================

このテストは同じフォルダにある lib_MPU6050.py を読み込み、フライトシミュレータと同じドライバ経由で加速度とジャイロを表示します。

配線（BCM番号）
- MPU6050 VCC -> Raspberry Pi 3.3V（物理ピン1）
- MPU6050 GND -> GND（物理ピン6）
- MPU6050 SDA -> GPIO 2 / SDA1（物理ピン3）
- MPU6050 SCL -> GPIO 3 / SCL1（物理ピン5）
- AD0をLOWに接続（I2Cアドレス0x68）

注意: Raspberry PiのGPIOは3.3Vです。SDA/SCLに5Vがかからないようにしてください。

準備
1. `sudo raspi-config` の Interface Options > I2C でI2Cを有効にし、必要なら再起動します。
2. ライブラリが必要とする smbus2 をインストールします。
   sudo apt update
   sudo apt install python3-smbus2 i2c-tools
3. I2C応答を確認（任意）:
   sudo i2cdetect -y 1
   0x68の位置に `68` が見えることを確認します。
4. lib_MPU6050.py と mpu6050_test.py があるフォルダで実行:
   python3 mpu6050_test.py

Permission denied が出る場合は、ユーザーをi2cグループに追加し、再ログインします。
   sudo usermod -aG i2c $USER

加速度（g）と角速度（deg/s）が約10回/秒で表示されます。静止・水平時は加速度の大きさがおよそ1g、角速度は各軸およそ0 deg/sになります。Ctrl+Cで終了します。
