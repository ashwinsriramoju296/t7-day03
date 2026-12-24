#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p data
curl -s -m 60 -o data/neows.json "https://api.nasa.gov/neo/rest/v1/feed?start_date=2026-12-19&end_date=2026-12-23&api_key=DEMO_KEY"
curl -sSL -m 90 -o data/modis.csv "https://firms.modaps.eosdis.nasa.gov/data/active_fire/modis-c6.1/csv/MODIS_C6_1_Global_7d.csv"
curl -sL -m 60 -o data/power_kuwait.json "https://power.larc.nasa.gov/api/temporal/daily/point?parameters=ALLSKY_SFC_SW_DWN&community=RE&longitude=47.98&latitude=29.37&start=20261101&end=20261215&format=JSON"
echo "fetched"
