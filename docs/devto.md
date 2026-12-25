---
title: "How to Build a WTA Tennis Rankings Explorer with Sportmicro"
description: "Build a small Python rankings browser by isolating the API boundary, testing failures offline, and rendering provider records without guessing their schema."
tags: python, api, opensource, tennis
---

A sports-data example can look fine while quietly depending on a network request during tests, guessing at fields in a response, or crashing when the API key is absent. Those are not small details: they decide whether another developer can actually run and extend the example.

This walkthrough follows the implementation in the [WTA Tennis Rankings Explorer repository](https://github.com/<publisher>/sportmicro-wta-tennis-rankings-explorer). It uses Python and Streamlit, with rankings fetched from [Sportmicro](https://sportmicro.com). The goal is a small, inspectable integration—not a promise of historical rankings, automatic refresh, or fields that the documented API schema does not specify.

## 1. Start from the documented resource

The Sportmicro tennis API documents `GET /rankings`, with optional `type` and `class` filters. Its examples use `type=eq.wta` or `type=eq.atp`, and `class=eq.official` or `class=eq.now`. The API base is `https://tennis.sportmicro.com`; the request path used by the app is therefore `/rankings` on that host.

The endpoint documentation describes ranking records as an array but does not give the fields of each ranking object. That matters. It would be easy to render assumed properties such as player name and points, but doing so would turn a plausible guess into a brittle integration. This app presents the returned object fields as a table instead.

The API documentation also identifies an update period of 30 minutes and recommends limiting calls to once per hour. The app fetches only when the user asks it to load rankings. It does not poll in the background.

## 2. Put HTTP and credential handling in one client

The Streamlit view should not build URLs or decide how HTTP errors work. `client.py` owns that boundary. The client reads `SPORTMICRO_API_KEY` from the environment, accepts injected credentials for simple callers, validates the supported ranking selectors, constructs the documented query, and returns raw object records.

```python
client = SportmicroClient()
records = client.get_rankings(
    ranking_type="wta",
    ranking_class="official",
    lang="en",
)
```

Keeping this functionality outside the UI is useful in several ways: the client can be used from a script, the UI stays focused on user interaction, and a test can replace the HTTP transport without running Streamlit or contacting an external service.

Credentials belong in the process environment, never in source code. The repository includes `.env.example` as a reminder of the required variable, but it intentionally does not load `.env` files by itself. For local use, set the variable in your shell and keep the real value out of version control.

## 3. Make failures data-access behavior, not crashes

A request can fail before it reaches Sportmicro, return an HTTP error, or produce content that is not the expected JSON array. The client reports these conditions as `SportmicroAPIError`. That gives the caller one predictable error boundary, rather than forcing the UI to understand urllib's transport exceptions and JSON decoder errors individually.

The Streamlit app catches that client-level exception and tells the user the request was unavailable, with a next step to check network access and key configuration. A successful empty list is handled separately: it means the request completed but no records were returned for the selected options. Treating an empty result as a failed request would make those situations harder to distinguish.

This separation is valuable even for a small UI. The client should explain what went wrong to the caller; the caller chooses how that information is presented.

## 4. Test the boundary without a subscription or live API

A unit test should not depend on the account's request quota. The client tests patch `client.urlopen`, the transport boundary, and provide a small response fixture. That lets them check successful parsing and URL construction deterministically.

```python
@patch("client.urlopen")
def test_get_rankings_success_builds_documented_query(mock_urlopen):
    mock_urlopen.return_value = FakeResponse(b'[{"rank": 1}]')
    records = SportmicroClient(api_key="test-key").get_rankings()
    assert records == [{"rank": 1}]
```

Other tests verify an HTTP 429 is surfaced as a client error, a missing key prevents a network request, and an unexpected response shape is rejected. The fixture is only test input; it is never presented as live application data.

The app module delays its Streamlit import until `main()` is run. As a result, the client tests and a basic app import check work in the standard-library test environment even when Streamlit is not installed. The actual UI still requires the dependencies listed in `requirements.txt`.

Run the project checks with:

```bash
python3 -m unittest discover -s tests
python3 -m compileall -q .
```

## 5. Render what the provider returned

The interface lets a user select WTA or ATP and official or current rankings. On submit, it shows a loading spinner, then displays an error, a no-records message, or the records in a table. It doesn't transform provider data into a fabricated ranking model.

This is a deliberate boundary, not a claim that raw tables are the ideal final product. If a later API schema documents stable record fields, a typed model and clearer player-focused display could be added with tests against the documented contract. If the provider changes its shape, raw records make the change visible rather than silently substituting incorrect values.

## Implemented behavior vs. possible next steps

What is implemented today: a single-page ranking request flow, environment-based credential access, defensive response handling, raw-record display, and deterministic mocked tests. It does not store history, identify ranking snapshots, cache responses, or refresh automatically.

Those would be reasonable follow-on features, but they need explicit product and API decisions. Snapshot identity requires fields that distinguish one published ranking from another; no such version field is asserted by this example. Caching should reflect the documented update cadence and should not imply data is fresher than it is. Automatic polling should respect the documented recommended call frequency rather than repeatedly fetching on every UI rerun.

## Try it locally

Install Python dependencies with `python -m pip install -r requirements.txt`, set `SPORTMICRO_API_KEY`, then run `streamlit run app.py`. The [Sportmicro tennis API documentation](https://docs.sportmicro.com/openapi/tennis.json) is the reference for the rankings endpoint and its filters.

The useful lesson is broader than tennis: keep transport at a narrow boundary, test that boundary with mocked responses, distinguish empty data from failed requests, and render only what the upstream contract actually supports.
