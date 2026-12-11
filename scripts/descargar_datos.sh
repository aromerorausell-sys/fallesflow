#!/usr/bin/env bash
# Descarga SOLO los datos que usa FallesFlow (~60 MB) del dataset abierto valencia-urban-mobility.
# Fuente: Ajuntament de València, portal de datos abiertos (CC-BY 4.0) · Generalitat Valenciana (CC-BY).
set -e
cd "$(dirname "$0")/.."
pip install -q huggingface_hub
hf download femartip/valencia-urban-mobility --repo-type dataset \
  --include "espires_VLC2/year=2023/month=03/*" \
            "espires_VLC2/year=2024/month=02/*" \
            "espires_VLC2/year=2024/month=03/*" \
            "gva_air_quality/year=2023/*" \
            "gva_air_quality/year=2024/*" \
  --local-dir data
echo "✅ Datos en ./data"
