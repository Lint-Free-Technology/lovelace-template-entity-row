# template-entity-row tests

This repository uses [ha-testcontainer](https://github.com/Lint-Free-Technology/ha-testcontainer)
for Home Assistant visual tests.

## Prerequisites

- Docker
- Python 3.11+
- Node.js 20.19 or later in the 20.x series, or 22.12 or later
- Node dependencies installed and build generated (`npm ci && npm run build`)

## Setup

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e '.[test]'
playwright install chromium
```

## Setup and run tests (VS Code tasks or CLI)

Home Assistant test version is read from `tests/HA_VERSION`.

### VS Code tasks

Open **Run Task...** and use:

- `Python: Set up virtual environment`
- `HA: Start persistent server` (optional when iterating)
- `pytest: Smoke tests`
- `pytest: Feature tests`
- `pytest: All tests` (smoke, feature, then visual scenarios; stops on failure)
- `pytest: Visual scenarios`
- `pytest: Visual scenarios (Update)`
- `pytest: Visual scenario - single`
- `pytest: Doc images`
- `pytest: Doc images (Update)`

### CLI

```bash
./tests/run-pytest.sh @tests/smoke.txt
./tests/run-pytest.sh @tests/feature.txt
./tests/run-pytest.sh --all
pytest tests/visual/test_scenarios.py
pytest tests/visual/test_doc_images.py
pytest tests/visual/test_scenarios.py -k templates
SNAPSHOT_UPDATE=1 pytest tests/visual/test_scenarios.py
DOC_IMAGE_UPDATE=1 pytest tests/visual/test_doc_images.py
```

The smoke and feature suite selections are listed in `tests/smoke.txt` and
`tests/feature.txt`, one pytest test path per line. Add new tests to the
appropriate list. The script activates `.venv` and sources `.ha_env` if it
exists; the visual scenarios require Home Assistant and Docker unless a
persistent server is configured. Build the bundle before running these tests.
