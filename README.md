# Screening satellite scenes for disturbance

I used Landsat time series to examine exposed ground near forests, farms and mining areas. This three-date screening exercise groups adjacent pixels so an analyst can prioritize which locations to check.

In the simulated 30 m scene, two adjacent burn candidates share an edge with a third. A fourth touches the group only diagonally and receives a separate record.

## Run the example

The example uses only the Python 3.11+ standard library. Run these commands from the repository root.

```sh
python disturbance.py
python disturbance.py example.json -o report.json
python -m unittest -v
```

[Sample input](example.json) · [Example output](result.json) · [Implementation](disturbance.py) · [Tests](test_disturbance.py)

## How it works

The grid references three observations per key, each with blue, red, near-infrared and shortwave infrared reflectance. Null observations indicate a quality mask. The detector combines vegetation decline, a normalized burn ratio change and a bare soil contrast. For this simplified four-band exercise SWIR is a common proxy. Use the appropriate individual SWIR bands for a calibrated sensor workflow.

Four-neighbor grouping joins cells with the same flag. Areas assume square pixels. Each reported cell is a zero-based row and column.

## Interpretation and limits

These thresholds demonstrate a triage rule. A flag cannot establish fire, mining or a cause of forest loss. Compare against a longer seasonal baseline and independent evidence before interpretation.

Author · Cedric Singa
