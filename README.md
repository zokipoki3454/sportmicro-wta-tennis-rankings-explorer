# WTA Tennis Rankings Explorer with Sportmicro API

A small Python and Streamlit reference app for exploring ATP or WTA ranking responses from the [Sportmicro tennis API](https://sportmicro.com). It keeps HTTP access in a reusable client, reads its credential from the environment, and renders returned fields without assuming an undocumented ranking schema.

## What it does—and does not do

- Requests official or current (`now`) ATP/WTA rankings from the documented `/rankings` endpoint.
- Shows returned records in a searchable/filterable Streamlit table.
- Handles missing credentials, network/API errors, invalid responses, and empty results with visible messages.
- Includes transport-mocked unit tests that run without an API key or network access.

This is a focused rankings example, not a historical ranking archive or a live-updating dashboard. It does not claim snapshot identity or freshness metadata, and API access/subscription availability is controlled by Sportmicro. The API documentation does not define ranking response fields here, so the application displays raw records rather than inferring player, points, or rank fields.

## Requirements

- Python 3.10 or newer
- A Sportmicro API key with access to the tennis rankings endpoint for live use

## Install and configure

```bash
git clone https://github.com/<publisher>/sportmicro-wta-tennis-rankings-explorer.git
cd sportmicro-wta-tennis-rankings-explorer
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\\Scripts\\activate
python -m pip install -r requirements.txt
```

Set the key in the environment; `.env.example` documents the variable but the application does not load `.env` files automatically:

```bash
export SPORTMICRO_API_KEY="your-key"  # PowerShell: $env:SPORTMICRO_API_KEY="your-key"
```

Never commit an actual key. Obtain access from [Sportmicro](https://sportmicro.com); see the [Sportmicro documentation](https://docs.sportmicro.com/openapi/tennis.json) for the documented tennis endpoints and query parameters.

## Run

```bash
streamlit run app.py
```

Select WTA or ATP and official or current ranking in the sidebar, then choose **Load rankings**. The table represents the response as supplied; a successful empty response is distinct from an API failure.

## API client example

```python
from client import SportmicroClient, SportmicroAPIError

client = SportmicroClient()  # reads SPORTMICRO_API_KEY from the environment
try:
    records = client.get_rankings(ranking_type="wta", ranking_class="official", lang="en")
except SportmicroAPIError as exc:
    print(f"Rankings unavailable: {exc}")
else:
    print(f"Received {len(records)} records")
```

`get_rankings` returns an array of raw dictionaries and accepts `atp`/`wta`, `official`/`now`, and a response language. It raises `SportmicroAPIError` for missing credentials, transport/API errors, or an unexpected response shape.

## Test and compile

Tests use only the Python standard library and mock the HTTP transport; no credentials, Streamlit installation, or live requests are needed:

```bash
python3 -m unittest discover -s tests
python3 -m compileall -q .
```

Run the UI after installing `requirements.txt` (Streamlit, Pandas, and Matplotlib). Streamlit is imported only when the UI is launched, so client tests and reuse do not require UI dependencies.

## Project structure

```text
app.py               Streamlit user interface
client.py            Sportmicro rankings HTTP client and error boundary
tests/test_app.py    App import smoke test
tests/test_client.py Mocked client success, error, and validation tests
requirements.txt     UI dependencies
.env.example         Credential variable template
```

## Contributions and license

Issues and pull requests are welcome. Keep tests offline and deterministic, and only rely on endpoint fields and behavior documented by Sportmicro. Licensed under MIT; see [LICENSE](LICENSE).
