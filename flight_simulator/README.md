# Raspberry Pi Flight Simulator

現行仕様書: [Version 1.9](raspberry_pi_flight_simulator_specification_v1.9.pdf)

MPU6050の傾きで操縦する、Pygame製の緑色ベクター線画フライトシミュレータです。姿勢操作にはジャイロの角速度だけを使い、加速度センサー値は使用しません。背景は5km四方の有限マップです。建物を4箇所のランダムな地区に集中させ、地区外にも10棟を散在させます。通常建物の高さは10〜300mでランダムに決まり、高さ80m以下の建物は30%を三角錐、それより高い通常建物は約10%を三角錐にします。三角錐の塔は3棟、それぞれ高さ800mです。高度に応じて視点が下向きになり、屋上を見下ろせます。建物の高さ以下で footprint に入ると衝突し、それより高ければ飛び越せます。高度0またはマップ外はクラッシュになり、画面反転を3回行って大きくCRASHを表示します。右上に5km全体図を表示します。GPIO 6スイッチを押すと機首方向へミサイルを発射し、画面表示上の自機速度の5倍で最大600m先まで進み、最初に当たった建物を破壊します。標準24m/sではミサイル速度は約120m/sです。ミサイルは射程内で地上へ向けて降下します。マップ上の前進速度は24m/s、上下速度は前回設定の3倍です。

## 配線

- MPU6050 VCC: モジュール仕様に合わせた3.3V
- MPU6050 GND: Raspberry Pi GND
- MPU6050 SDA: GPIO 2 (物理ピン3)
- MPU6050 SCL: GPIO 3 (物理ピン5)
- MPU6050 AD0: GND (I2C address 0x68)
- スイッチ: BCM GPIO 6 (物理ピン31) と 3.3V の間（押下でHIGH。gpiozero Buttonのpull_up=False）

電源・ロジック電圧はモジュールの仕様を確認してください。I2CはRaspberry Pi OSの設定画面または `raspi-config` で有効にします。I2Cアドレスは `i2cdetect -y 1` で実機確認してください。

## インストールと起動

Raspberry Pi OSで必要なパッケージを入れ、フォルダーに移動して起動します。

```bash
sudo apt update
sudo apt install -y python3-pygame python3-smbus2 python3-gpiozero i2c-tools
cd ~/Desktop/flight_simulator
python3 main.py
```

画面外の別ディレクトリに置く場合は `cd` のパスを変更してください。

### スイッチ単体の動作確認

飛行シミュレータを起動せずにGPIO 6スイッチを確認する場合は、同じフォルダーで次を実行します。

```bash
python3 switch_test.py
```

押している間は `sw_on`、離すと `sw_off` が表示されます。短押しで `SHORT_PRESS`、2秒以上押し続けると `LONG_PRESS` も表示されます。終了はCtrl+Cです。確認後はGPIOが解放されます。

## 操作

- スペースキー: 飛行開始 / 一時停止
- ↑ / ↓: 地図上速度を1回の押下ごとに2m/s増減（下限0m/s。キーリピートは無効）
- 建物衝突、高度0、マップ外で画面反転3回とCRASH表示を行って停止。スペースキーで中央から再スタート
- 飛行開始時: その時の姿勢をゼロ点として設定してから開始
- GPIO 6 スイッチ（押下でHIGH）: 飛行中に機首方向へミサイルを発射。自機速度の5倍で最大600m飛び、最初に当たった建物を破壊
- ESC / ウィンドウを閉じる: 終了

起動直後と飛行開始時のゼロ点設定中は、センサーを水平な基準姿勢で静止させてください。ジャイロ角速度を積分して傾きを求めるため、長時間飛行すると角度が少しずつずれることがあります。ずれた場合は一時停止して機体を基準姿勢に戻し、スペースキーで再開してゼロ点を取り直してください。

### MPU6050の向き

`MPU6050.JPG` の部品面を上にして使う向きを想定しています。実際の傾き動作に合わせ、現在は左右傾きをセンサーX軸、前後傾きをY軸、基板面に垂直な方向をZ軸として読み取ります。前側を下げると下降、手前を上げると上昇し、右に傾けると右旋回します。取り付け方向を変える場合は `config.py` の軸番号・符号を合わせてください。

## 調整

`config.py` で画面サイズ、最大傾斜、旋回倍率 (`turn_sensitivity`、初期値2.0)、上下感度 (`vertical_sensitivity`、初期値6.0)、地図上速度 (`map_speed_factor`、初期値24/90で実効24m/s。↑/↓キーのみで2m/s刻みに調整)、マップサイズ (`map_size`、初期値5000m)、入力平滑化、GPIO番号、センサーの軸符号を変更できます。MPU6050の取り付け向きは個体差があるため、最初にセンサー値と操縦方向を確認し、必要に応じて軸や符号を調整してください。
## License

The project-authored Python source files are offered under the MIT License; see `LICENSE`. The current direct dependencies are Pygame, smbus2, and GPIO Zero; setup also uses i2c-tools for diagnostics. Their licenses and the scope of the MIT license are listed in `THIRD_PARTY_NOTICES.md`. Photos, screenshots, recordings, and specification PDFs are not covered by the project MIT license.
