# MFC Monitor documentation

The [user guide](docs/user-guide.md) covers the Raspberry Pi controls, measurement schedules, sensor calibration, and constant-voltage loads. The [Grafana guide](docs/grafana.md) explains how to view and interpret the data and links to the [public example dashboard](https://grafana.dramcoserver.be/public-dashboards/04406d26b8bc4e8185402c5f2b8dda37).

The [MFC01 wiring guide](docs/wiring.md) includes an overview of the cell channels and ENV-SDS sensor kit, with editable Fritzing sketches for individual cells and stacks. Regenerate the sketches and connector diagrams from the repository root with `python tools/build_wiring.py`.

## Publish on GitHub Pages

1. In **Settings → Pages → Build and deployment**, set **Source** to **GitHub Actions**. [GitHub Pages publishing instructions](https://docs.github.com/en/pages/getting-started-with-github-pages/configuring-a-publishing-source-for-your-github-pages-site#publishing-with-a-custom-github-actions-workflow)
2. Push to `main`. The [Pages workflow](.github/workflows/pages.yml) builds `docs/` with Jekyll and deploys the site. To deploy again, open **Actions → Deploy documentation to GitHub Pages** and select **Run workflow** on `main`.
3. After the deployment succeeds, open the [Mi-Hy MFC Monitor documentation](https://mi-hy.github.io/mfc-monitor-docs/).
