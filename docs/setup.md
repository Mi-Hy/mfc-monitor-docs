---
layout: page
title: Setup
permalink: /setup/
---

These steps are for a Raspberry Pi 5 running Raspberry Pi OS with an assembled monitor. Use the schematic for your board revision and record which cell is connected to each channel. You also need an InfluxDB bucket with a write token for the controller. [Hardware repository](https://github.com/Mi-Hy/mfc-monitor-hardware) · [Controller setup notes](https://github.com/Mi-Hy/mfc-monitor-isolated/blob/main/README.md)

Use [MFC01, the reference setup]({{ '/wiring/' | relative_url }}), to check the IV and CV board connections, the ENV-SDS sensor branch, and the optional stack patch boards.

## Prepare the Raspberry Pi

1. Run `sudo timedatectl set-timezone Etc/UTC` and use `timedatectl status` to check that the clock is synchronized.
2. Run `sudo raspi-config`. Under **Interface Options**, enable **I2C**. If you have the DS18B20 temperature probe, enable **1-Wire** and check its data connection to GPIO4 against the board documentation.
3. Reboot after changing the hardware interfaces. If a probe is installed, check `ls /sys/bus/w1/devices/` for a directory beginning with `28-`.

[Raspberry Pi interface configuration](https://www.raspberrypi.com/documentation/computers/configuration.html#enable-or-disable-i2c)

## Install the controller

Run these commands as the account that will run both services. The repository's service files assume the `pi` account and a checkout in `/home/pi/mfc-monitor-isolated`.

```bash
sudo apt update
sudo apt install git python3-venv python3-opencv
cd "$HOME"
git clone https://github.com/Mi-Hy/mfc-monitor-isolated.git
cd mfc-monitor-isolated
python3 -m venv --system-site-packages .venv
.venv/bin/python -m pip install PyYAML filelock influxdb-client Flask psutil smbus2 Adafruit-Blinka adafruit-circuitpython-ina219
```

The virtual environment provides the controller's Python libraries and can import the Raspberry Pi OS OpenCV package used by the web app. Follow the platform steps in the Blinka guide if your Pi needs additional GPIO support. [Adafruit Blinka installation guide](https://learn.adafruit.com/circuitpython-on-raspberrypi-linux/installing-circuitpython-on-raspberry-pi)

## Configure the device and InfluxDB

1. For a new installation, copy `controller/config.yaml` to `~/config.yaml`. For an existing installation, keep its device configuration and check it against the repository template.
2. In `~/config.yaml`, set `fixed_configurations.device_name` to the unit’s name. Use `MFC01` for the reference unit and a unique name for each other unit. Set `fixed_configurations.sensor_type` to match the fitted sensor (`INA226` or `INA219`). The software assumes a **0.1 Ω** shunt for both sensor types. Confirm the fitted shunt before relying on the current readings. [Configuration template](https://github.com/Mi-Hy/mfc-monitor-isolated/blob/main/controller/config.yaml) · [Cell measurement code](https://github.com/Mi-Hy/mfc-monitor-isolated/blob/main/controller/cell_measurements.py)
3. In `controller/webserver/app.py`, set `PC_DEBUG = False` to have the web app use the service account's `~/config.yaml`. With the checkout directly under that account's home directory, the controller also resolves this file. Keep the web app on a trusted local network and have the device administrator set the login credentials for the installation. [Web app configuration](https://github.com/Mi-Hy/mfc-monitor-isolated/blob/main/controller/webserver/app.py) · [Controller configuration loading](https://github.com/Mi-Hy/mfc-monitor-isolated/blob/main/controller/lib/configuration.py)
4. Create `controller/influxdb.yaml` on the Pi using the following structure. Replace the example values with your InfluxDB connection details. Keep the file private and writable by the service account, which also creates a lock file beside it. [InfluxDB writer](https://github.com/Mi-Hy/mfc-monitor-isolated/blob/main/controller/lib/influxdb.py)

```yaml
influxdb:
  url: "https://influxdb.example.org"
  org: "your-organization"
  bucket: "your-bucket"
  write-token: "your-bucket-write-token"
```

## Start the services

From the checkout, copy the units to the local systemd directory.

```bash
sudo install -m 0644 controller.service app.service /etc/systemd/system/
```

Edit the two installed unit files. Under `[Service]`, point each `ExecStart` at the virtual environment and add `Environment="PATH=/home/pi/mfc-monitor-isolated/.venv/bin:/usr/local/bin:/usr/bin:/bin"`. The `PATH` entry lets the controller's scheduled jobs find the same Python environment.

| Unit | `ExecStart` value for the default `pi` account |
| --- | --- |
| `controller.service` | `/home/pi/mfc-monitor-isolated/.venv/bin/python -u /home/pi/mfc-monitor-isolated/controller/controller.py` |
| `app.service` | `/home/pi/mfc-monitor-isolated/.venv/bin/python /home/pi/mfc-monitor-isolated/controller/webserver/app.py` |

For a different account, adjust `User`, `WorkingDirectory`, `ExecStart`, and `PATH` to match your checkout. The service account needs access to `/dev/i2c-1` and to the camera device if installed. [Controller unit](https://github.com/Mi-Hy/mfc-monitor-isolated/blob/main/controller.service) · [Web app unit](https://github.com/Mi-Hy/mfc-monitor-isolated/blob/main/app.service) · [Scheduler code](https://github.com/Mi-Hy/mfc-monitor-isolated/blob/main/controller/lib/scheduler.py)

```bash
sudo systemctl daemon-reload
sudo systemctl enable --now controller.service app.service
systemctl status controller.service app.service --no-pager
```

## Verify the first readings

1. Confirm that both services are active and that the clock in **General configuration** advances.
2. In **One measurement**, select **Measure voltage and current now**. Check **InfluxDB** for a fresh `cell_measurements` point tagged with your device name and the expected cell label. Repeat with **Poll sensors now** and look for `system_data`.
3. Open your [Grafana dashboard]({{ '/grafana/' | relative_url }}) and confirm that it displays the same device and time window. Once you have verified the data path, use the [user guide]({{ '/user-guide/' | relative_url }}#schedule-measurements) to set up recurring measurements.
