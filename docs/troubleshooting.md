---
layout: page
title: Troubleshooting
permalink: /troubleshooting/
---

## Read the service logs

Run these commands on the Raspberry Pi. `controller.service` runs the measurement jobs and `app.service` serves the local interface.

```bash
systemctl status controller.service app.service --no-pager
sudo journalctl -u controller.service -u app.service -n 100 --no-pager
```

To watch the controller while reproducing a measurement problem, run `sudo journalctl -u controller.service -f`. Record the task, device name, channel, and timestamp when sharing a log excerpt. Remove credentials from excerpts before sharing.

## The local interface is unavailable

- Confirm the Pi's network address and that the browser can reach port `5000` or the address configured by your lab.
- Check `app.service` for errors about its Python environment, working directory, or configuration file. Use the credentials provisioned for that device if the browser asks for a login.
- If the page loads but the clock is frozen or displays zeros, check `controller.service`. The web app gets the clock and countdowns from the controller over a local socket. [Web app and socket implementation](https://github.com/Mi-Hy/mfc-monitor-isolated/blob/main/controller/lib/socket_helper.py)

## No recent data in Grafana

1. Check the dashboard's time range, time zone, and device or channel labels. Compare its clock with the controller's UTC clock.
2. Take [one measurement]({{ '/user-guide/' | relative_url }}#take-one-measurement), then look for a fresh point in InfluxDB using the measurement names in the [Grafana guide]({{ '/grafana/' | relative_url }}#read-the-data).
3. If it is missing from InfluxDB, check the controller log for script failures or InfluxDB write errors. Confirm the server URL, organization, bucket, write token, and network access from the Pi.
4. If the point is present in InfluxDB, check the Grafana data source, query filters, and time range. [Grafana InfluxDB troubleshooting](https://grafana.com/docs/grafana/latest/datasources/influxdb/troubleshooting/)

## A reading is zero or unexpected

- **One cell reads zero.** Confirm the cell-to-channel mapping and inspect the controller log for an I2C error on that channel. The cell measurement script substitutes zero voltage and current when a sensor cannot be read. [Cell measurement code](https://github.com/Mi-Hy/mfc-monitor-isolated/blob/main/controller/cell_measurements.py)
- **Voltage looks plausible but current is off.** Check the configured sensor type, the shunt fitted on the board, and the units used in Grafana. The controller assumes a 0.1 Ω shunt and writes current in milliamps. [Cell measurement code](https://github.com/Mi-Hy/mfc-monitor-isolated/blob/main/controller/cell_measurements.py)
- **Tank readings fall to zero together.** Check the sensor connection and controller log for a failed water-quality poll. If temperature is affected, look for a DS18B20 `28-` device under `/sys/bus/w1/devices/`. [System polling code](https://github.com/Mi-Hy/mfc-monitor-isolated/blob/main/controller/system.py) · [Temperature reader](https://github.com/Mi-Hy/mfc-monitor-isolated/blob/main/controller/lib/ds18b20.py)

## A task stays queued or a setpoint appears unchanged

- Check whether another measurement or calibration is active. The controller coordinates access to the shared hardware. If the task stays queued after other work finishes, check the logs for script errors.
- For a setpoint change, confirm that you clicked **Save constant voltage settings** after editing the value or toggling the load. Check the controller log for per-channel DAC errors and confirm the result with a fresh cell measurement. [Controller logic](https://github.com/Mi-Hy/mfc-monitor-isolated/blob/main/controller/controller.py) · [Load implementation](https://github.com/Mi-Hy/mfc-monitor-isolated/blob/main/controller/lib/cv_load.py)
