# Raspberry Pi Flight Simulator

MPU6050の傾きで操縦する、Pygame製の緑色ベクター線画フライトシミュレータです。姿勢操作には加速度とジャイロを組み合わせる相補フィルターを使います。背景は5km四方の有限マップです。建物を4箇所のランダムな地区に集中させ、地区外にも10棟を散在させます。通常建物の高さは10〜300mでランダムに決まり、約1割は三角形です。三角錐の塔は3棟、それぞれ高さ800mです。高度に応じて視点が下向きになり、屋上を見下ろせます。建物の高さ以下で footprint に入ると衝突し、それより高ければ飛び越せます。高度0またはマップ外はクラッシュになり、画面反転を3回行って大きくCRASHを表示します。右上に5km全体図を表示します。マップ上の前進速度は24m/s、上下速度は前回設定の3倍です。

## 配線

- MPU6050 VCC: モジュール仕様に合わせた3.3V
- MPU6050 GND: Raspberry Pi GND
- MPU6050 SDA: GPIO 2 (物理ピン3)
- MPU6050 SCL: GPIO 3 (物理ピン5)
- MPU6050 AD0: GND (I2C address 0x68)
- スイッチ: BCM GPIO 6 (物理ピン31) と GND の間

電源・ロジック電圧はモジュールの仕様を確認してください。I2CはRaspberry Pi OSの設定画面または `raspi-config` で有効にします。I2Cアドレスは `i2cdetect -y 1` で実機確認してください。

## インストールと起動

Raspberry Pi OSで必要なパッケージを入れ、フォルダーに移動して起動します。スイッチ処理は `gpiozero` を使うため、`python3-gpiozero` が必要です。

```bash
sudo apt update
sudo apt install -y python3-pygame python3-smbus2 python3-gpiozero i2c-tools
cd ~/Desktop/flight_simulator
python3 main.py
```

画面外の別ディレクトリに置く場合は `cd` のパスを変更してください。

## 操作

- スペースキー: 飛行開始 / 一時停止
- Shift + ↑ / ↓: 地図上速度を1回の押下ごとに2m/s増減（下限0m/s。キーリピートは無効）
- 建物衝突、高度0、マップ外で画面反転3回とCRASH表示を行って停止。スペースキーで中央から再スタート
- 飛行開始時: その時の姿勢をゼロ点として設定してから開始
- GPIO 6 スイッチを2秒以上長押し: 初期状態にリセット
- ESC / ウィンドウを閉じる: 終了

起動直後と飛行開始時のゼロ点設定中は、センサーを水平な基準姿勢で静止させてください。加速度で静止時の傾きを補正し、ジャイロで素早い動きを追跡します。

### MPU6050の向き

`MPU6050.JPG` の部品面を上にして使う向きを想定しています。実際の傾き動作に合わせ、現在は左右傾きをセンサーX軸、前後傾きをY軸、基板面に垂直な方向をZ軸として読み取ります。前側を下げると下降、手前を上げると上昇し、右に傾けると右旋回します。取り付け方向を変える場合は `config.py` の軸番号・符号を合わせてください。

## 調整

`config.py` で画面サイズ、最大傾斜、旋回倍率 (`turn_sensitivity`、初期値2.0)、上下感度 (`vertical_sensitivity`、初期値6.0)、地図上速度 (`map_speed_factor`、初期値24/90で実効24m/s。Shift+↑/↓で2m/s刻みに調整)、マップサイズ (`map_size`、初期値5000m)、入力平滑化、GPIO番号、センサーの軸符号を変更できます。MPU6050の取り付け向きは個体差があるため、最初にセンサー値と操縦方向を確認し、必要に応じて軸や符号を調整してください。
## License

The original simulator program files are offered under the MIT License; see `LICENSE`. Third-party software and media are not relicensed by that file. Review `THIRD_PARTY_NOTICES.md` before redistribution, especially if you bundle runtime dependencies.
