---
layout: page
title: Grafana
permalink: /grafana/
---

[Open the public example dashboard, MFC02 Power Monitoring](https://grafana.dramcoserver.be/public-dashboards/04406d26b8bc4e8185402c5f2b8dda37)

The public example shows MFC02 in a read-only view. The [wiring guide]({{ '/wiring/' | relative_url }}) uses MFC01 as its reference build. For your own measurements, open the dashboard for your installation from **General configuration → Related tools → Grafana**, or use the link supplied by your lab. [Grafana documentation on externally shared dashboards](https://grafana.com/docs/grafana/latest/visualizations/dashboards/share-dashboards-panels/shared-dashboards/)

## Explore the public example

- **Latest cell readings** shows the latest values for cells 5–8 and total generated power.
- **Cell performance** shows power history in microwatts (µW), cell voltage in millivolts (mV), and cell current in milliamps (mA), alongside load resistance.
- **Short-term voltage** has separate 24-hour and 7-day panels for comparing voltage trends over those periods.
- **Hydroponics sensors** groups dissolved oxygen, pH, electrical conductivity, and temperature readings.

## Find a measurement

1. Check the dashboard's displayed time range. If the time picker is available, choose a range that covers the experiment or extends back before the measurement you just triggered. Public dashboard owners can fix the time range.
2. Find the panel for the measurement and identify the device and channel in its labels or legend. Look at the unit shown in the panel. Queries can rescale or combine what the controller writes.
3. In a time-series panel, hover over a sample to read the timestamp and value. Compare that timestamp with the controller clock and check the dashboard's displayed time zone. Use a wider window to see older readings or a narrower window to inspect a change.

## Read the data

| InfluxDB measurement | What the controller writes |
| --- | --- |
| `cell_measurements` | Cell voltage in millivolts (mV) and current in milliamps (mA), tagged by device and cell. |
| `system_data` | Feed-tank temperature, Raspberry Pi CPU temperature, CPU load, disk usage, and the water-quality readings returned by the sensor poll. |

The controller stores raw cell labels as `cell_0` through `cell_7`, corresponding in order to **C1** through **C8** in the local interface. Grafana panels may rename the series. [Cell measurement code](https://github.com/Mi-Hy/mfc-monitor-isolated/blob/main/controller/cell_measurements.py) · [InfluxDB writer](https://github.com/Mi-Hy/mfc-monitor-isolated/blob/main/controller/lib/influxdb.py)

When [characterizing a cell with the constant-voltage board]({{ '/user-guide/' | relative_url }}#characterize-a-cell-with-the-constant-voltage-board), use the channel and recorded timestamps to match each voltage and current sample to its setpoint.

A missing point can reflect timing, a failed write, or the panel query. A zero can also be a fallback for an unreadable cell channel or a failed feed-tank sensor poll. Check the [service logs]({{ '/troubleshooting/' | relative_url }}#read-the-service-logs) before using those values in an analysis. [System polling code](https://github.com/Mi-Hy/mfc-monitor-isolated/blob/main/controller/system.py)

## Connect your own dashboard

In Grafana, configure an InfluxDB data source for the bucket receiving controller measurements. Use credentials with read access to that bucket. Query `cell_measurements` or `system_data` and filter by the `device` tag before comparing runs from different monitors. [Grafana InfluxDB data source](https://grafana.com/docs/grafana/latest/datasources/influxdb/)
