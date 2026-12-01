"""Skripty, které načítají pyannote, musí před jeho importem vypnout telemetrii pyannote.

pyannote.audio 4.1.1 posílá na otel.pyannote.ai název pipeline, délku nahrávky a počet mluvčích, dokud proměnná
prostředí PYANNOTE_METRICS_ENABLED není "false" (pyannote/audio/telemetry/metrics.py, is_metrics_enabled).
Test běží bez pyannote a bez stahování modelu: jen importuje modul a čte proměnnou.
"""
import os
import subprocess
import sys
from pathlib import Path

import pytest

SCRIPTS = Path(__file__).resolve().parent.parent / "scripts"


@pytest.mark.parametrize("modul", ["otisky", "rozdel_mluvci"])
@pytest.mark.parametrize("predem", ["true", "1", ""])
def test_import_vypne_telemetrii_pyannote(modul, predem):
    env = dict(os.environ, PYANNOTE_METRICS_ENABLED=predem, PYTHONDONTWRITEBYTECODE="1")
    kod = f"import os, {modul}; print(os.environ.get('PYANNOTE_METRICS_ENABLED'))"
    proc = subprocess.run([sys.executable, "-c", kod], cwd=SCRIPTS, env=env, capture_output=True, text=True)
    assert proc.returncode == 0, proc.stderr
    assert proc.stdout.strip() == "false"


@pytest.mark.parametrize("modul", ["otisky", "rozdel_mluvci"])
def test_import_vypne_telemetrii_bez_promenne(modul):
    env = {k: v for k, v in os.environ.items() if k != "PYANNOTE_METRICS_ENABLED"}
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    kod = f"import os, {modul}; print(os.environ.get('PYANNOTE_METRICS_ENABLED'))"
    proc = subprocess.run([sys.executable, "-c", kod], cwd=SCRIPTS, env=env, capture_output=True, text=True)
    assert proc.returncode == 0, proc.stderr
    assert proc.stdout.strip() == "false"
