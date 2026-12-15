---
layout: default
title: MFC Monitor documentation
description: Operate the eight-channel MFC Monitor, review MFC01 wiring, or explore the public Grafana example.
---

<section class="home-hero panel" aria-labelledby="page-title">
  <div class="hero-copy">
    <h1 id="page-title">MFC Monitor<br>documentation</h1>
    <p>Measure voltage and current from up to eight microbial fuel cells, control their loads, and track feed-tank conditions.</p>
    <div class="hero-actions">
      <a class="action action-primary" href="{{ '/user-guide/' | relative_url }}">Open the user guide <span aria-hidden="true">→</span></a>
      <a class="action" href="https://grafana.dramcoserver.be/public-dashboards/26a486ae76ec4ea5b211697d573ac41a">View the public dashboard MFC01 <span aria-hidden="true">↗</span></a>
      <a class="action" href="https://grafana.dramcoserver.be/public-dashboards/04406d26b8bc4e8185402c5f2b8dda37">View the public dashboard MFC02 <span aria-hidden="true">↗</span></a>
    </div>
  </div>
  <section class="measurement-flow" aria-labelledby="measurement-path">
    <h2 id="measurement-path">Measurement path</h2>
    <ol class="flow-steps" role="list">
      <li><strong>Cells and sensors</strong><span>Cell voltage, current, and water quality</span></li>
      <li><strong>Raspberry Pi</strong><span>Runs measurements and controls loads</span></li>
      <li><strong>InfluxDB</strong><span>Stores time-stamped readings</span></li>
      <li><strong>Grafana</strong><span>Shows trends in the recorded data</span></li>
    </ol>
  </section>
</section>

<section class="home-section" aria-labelledby="start-here">
  <h2 id="start-here">Start here</h2>
  <ul class="guide-grid" role="list">
    <li><a class="guide-card" href="{{ '/user-guide/' | relative_url }}"><strong>Operate the monitor <span aria-hidden="true">→</span></strong><span>Take or schedule readings, calibrate sensors, and set a constant-voltage load.</span></a></li>
    <li><a class="guide-card" href="{{ '/wiring/' | relative_url }}"><strong>Review MFC01 wiring <span aria-hidden="true">→</span></strong><span>Trace each channel and the ENV-SDS probes. Open the editable Fritzing sketches.</span></a></li>
    <li><a class="guide-card" href="{{ '/setup/' | relative_url }}"><strong>Set up a Raspberry Pi <span aria-hidden="true">→</span></strong><span>Install the controller, connect InfluxDB, and check the first readings.</span></a></li>
    <li><a class="guide-card" href="{{ '/grafana/' | relative_url }}"><strong>Read the Grafana dashboard <span aria-hidden="true">→</span></strong><span>Find readings by device and channel. Check units, timestamps, and time ranges.</span></a></li>
    <li><a class="guide-card" href="{{ '/troubleshooting/' | relative_url }}"><strong>Troubleshoot the monitor <span aria-hidden="true">→</span></strong><span>Check service logs and trace missing or unexpected measurements.</span></a></li>
  </ul>
</section>

<section class="home-section repo-panel panel" aria-labelledby="project-repositories">
  <h2 id="project-repositories">Project repositories</h2>
  <ul>
    <li><a href="https://github.com/Mi-Hy/mfc-monitor-isolated">Raspberry Pi controller and web interface</a></li>
    <li><a href="https://github.com/Mi-Hy/mfc-monitor-hardware">Schematics and PCB designs</a></li>
  </ul>
</section>
