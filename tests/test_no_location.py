"""The dashboard is public, so nothing it publishes may say where the pool is."""
import json

import pentair
import weather


def test_weather_export_leaves_out_the_coordinates(tmp_path, monkeypatch):
    monkeypatch.setenv("WX_LAT", "12.3456")
    monkeypatch.setenv("WX_LON", "-65.4321")
    monkeypatch.setattr(weather, "fetch_forecast", lambda lat, lon: [{"name": "Today"}])
    out = tmp_path / "weather.json"
    weather.export_weather(out)
    assert json.loads(out.read_text()) == {"days": [{"name": "Today"}]}


def test_pool_system_state_leaves_out_the_zip_code():
    system = {"TIMZON": "-5", "ZIP": "00000", "LOCX": "12.3456", "LOCY": "-65.4321"}
    state = pentair.normalize({pentair.SYSTEM_OBJECT: system}, {})
    assert state["utc_offset_hours"] == -5
    assert not {"zip", "locx", "locy"} & {key.lower() for key in state}
    assert not any(secret in json.dumps(state) for secret in ("00000", "12.3456", "65.4321"))
    assert not {"ZIP", "LOCX", "LOCY"} & set(pentair.SYSTEM_KEYS)
