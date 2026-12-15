---
layout: page
title: User guide
permalink: /user-guide/
---

Use the Raspberry Pi web interface to run the monitor. For a first visit, open **General configuration**, take one voltage and current measurement, then look for the new sample in Grafana.

## Connect to the monitor

1. On the controller's local network, open the address supplied by your lab. The default Flask port is `5000`, for example `http://mfc<setrup-number>.local:5000/` if your Pi uses that hostname.
2. Sign in with the credentials supplied by the device administrator.
3. In **General configuration**, confirm that the displayed date and UTC time are current and that the clock advances. You can also open **Related tools** for links to InfluxDB and Grafana. If those links use a different installation, use the URLs provided by your lab.

[Local web interface](https://github.com/Mi-Hy/mfc-monitor-isolated/blob/main/controller/webserver/templates/index7.html)

## Take one measurement

1. Open **One measurement**.
2. Select **Measure voltage and current now** for the connected cells, or **Poll sensors now** for Raspberry Pi health and the installed feed-tank sensors.
3. Wait for the task to finish. In Grafana, select a time range that includes the measurement and check the newest sample for your device. If a button returns to **Ready** without a new sample, check the [controller logs]({{ '/troubleshooting/' | relative_url }}#read-the-service-logs).

The **Start sweep now** button may still appear in the interface. The resistive sweep is retired. To characterize a cell, [step through voltage setpoints on the constant-voltage board](#characterize-a-cell-with-the-constant-voltage-board).

## Schedule measurements

1. Open **Automated measurements**.
2. Enter each interval in hours, minutes, and seconds. The form requires a positive interval in every displayed row, including disabled ones. For example, enter `0` hours, `5` minutes, and `0` seconds for a five-minute interval. Leave the **Resistive sweep** automation disabled if that row appears.
3. Select **Save timer settings**, then **Enable automation** for **System sensors** or **Voltage and current measurement** as needed.
4. Check that the countdown advances and that multiple fresh samples appear in Grafana. To stop future runs for a task, select **Disable automation** on its card.

[Timer and automation controls](https://github.com/Mi-Hy/mfc-monitor-isolated/blob/main/controller/webserver/templates/index7.html)

## Set a constant-voltage load

1. Match the physical cells to channels **C1–C8** using your lab's wiring record.
2. Open **Constant voltage load**. Select the intended operating state and enter the target voltages in **volts**. Enter `0.30` for a 300 mV target if that is the value specified by your experiment.
3. Select **Save constant voltage settings** to send both the operating state and setpoints to the controller. The controller waits for other tasks to finish before applying them.
4. Take a voltage and current measurement and confirm how the cell responded. The saved target is a setpoint. Use the measured voltage to check the actual operating point.

To disable the load from the interface, select **Disable constant voltage load** and save again. [Load control code](https://github.com/Mi-Hy/mfc-monitor-isolated/blob/main/controller/lib/cv_load.py)

## Characterize a cell with the constant-voltage board

1. Choose the channel and voltage setpoints specified by your experiment. Record the current load state and setpoints so you can restore them afterward.
2. Enable the load, enter the first setpoint for that channel, and select **Save constant voltage settings**.
3. Give the cell time to settle, then select **One measurement → Measure voltage and current now**. Record the setpoint, timestamp, measured voltage, and measured current for that channel. Repeat for each setpoint using the same settling criterion.
4. Plot measured voltage against measured current to obtain the polarization curve. Multiply measured voltage in mV by measured current in mA to obtain power in µW at each operating point.
5. Restore the original load state and setpoints, then save them.

## Calibrate feed-tank sensors

On MFC01, the feed-tank probes connect to the [Atlas Scientific ENV-SDS carrier boards]({{ '/wiring/' | relative_url }}#identify-the-pink-ezo-sensor-boards). Open **Sensor calibration** and select **Check status** for the probe you are working on. Use the calibration procedure and standards specified for that probe. Submit one action at a time and check **Latest response** before proceeding.

| Sensor | Controls in the interface |
| --- | --- |
| pH | Calibration points at pH 4.00, 7.00, and 10.00 |
| Dissolved oxygen (DO) | Air and zero-oxygen calibration |
| Electrical conductivity (EC) | Dry, one-point, and low/high calibration. Enter the standard value before submitting a numerical point. |

**Clear calibration** erases the stored points for the selected sensor. Use it when you intend to recalibrate that probe. [Calibration controls](https://github.com/Mi-Hy/mfc-monitor-isolated/blob/main/controller/webserver/templates/index7.html)

## View the local camera

If the monitor has a configured USB camera, open **Camera stream** in the local web interface. [Camera configuration](https://github.com/Mi-Hy/mfc-monitor-isolated/blob/main/controller/webserver/app.py)
