---
layout: page
title: MFC Monitor documentation
---

The Mi-Hy MFC Monitor measures voltage and current from up to eight microbial fuel cells (MFCs). Each channel has isolated measurement circuitry and can use a programmable load to regulate its terminal voltage. The controller can also record feed-tank temperature, pH, electrical conductivity, dissolved oxygen, and oxidation-reduction potential. [Hardware design](https://github.com/Mi-Hy/mfc-monitor-hardware)

## Start here

- [Operate a configured monitor]({{ '/user-guide/' | relative_url }}) to take or schedule measurements and characterize a cell using the constant-voltage board.
- [Review MFC01 wiring]({{ '/wiring/' | relative_url }}) with eight cell channels, the ENV-SDS sensor kit, and editable Fritzing sketches for individual, series, and parallel connections.
- [View the public Grafana example](https://grafana.dramcoserver.be/public-dashboards/04406d26b8bc4e8185402c5f2b8dda37) to explore recorded measurements without access to the controller.
- [Set up a Raspberry Pi]({{ '/setup/' | relative_url }}) to run the controller, connect InfluxDB, and check the first readings.
- [Read the Grafana dashboard]({{ '/grafana/' | relative_url }}) to check units, timestamps, and channel labels.
- [Troubleshoot the monitor]({{ '/troubleshooting/' | relative_url }}) when readings are missing or a task does not complete.

## Where to go for each task

| Component | What you use it for |
| --- | --- |
| Raspberry Pi web interface | Run measurements, edit schedules, calibrate sensors, and control the load. |
| InfluxDB | Store and query time-stamped readings from the controller. |
| Grafana | View measurements and compare trends over time. The public example is read-only. |

## Project repositories

- [Raspberry Pi controller and web interface](https://github.com/Mi-Hy/mfc-monitor-isolated)
- [Schematics and PCB designs](https://github.com/Mi-Hy/mfc-monitor-hardware)
