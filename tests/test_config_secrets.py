import sys
from types import SimpleNamespace

import generator


def test_get_config_reads_st_secrets_first(monkeypatch):
    fake_streamlit = SimpleNamespace(
        secrets={"GEMINI_API_KEY": "secret-from-cloud", "GEMINI_MODEL": "gemini-cloud"}
    )
    monkeypatch.setitem(sys.modules, "streamlit", fake_streamlit)
    monkeypatch.setenv("GEMINI_API_KEY", "env-key")
    monkeypatch.setenv("GEMINI_MODEL", "env-model")

    assert generator._get_config_value("GEMINI_API_KEY") == "secret-from-cloud"
    assert generator.get_model_name() == "gemini-cloud"


def test_get_config_falls_back_to_env_when_secrets_unavailable(monkeypatch):
    class BrokenSecrets:
        def get(self, key):
            raise RuntimeError("No secrets.toml found")

    fake_streamlit = SimpleNamespace(secrets=BrokenSecrets())
    monkeypatch.setitem(sys.modules, "streamlit", fake_streamlit)
    monkeypatch.setenv("GEMINI_API_KEY", "local-env-key")
    monkeypatch.setenv("GEMINI_MODEL", "local-env-model")

    assert generator._get_config_value("GEMINI_API_KEY") == "local-env-key"
    assert generator.get_model_name() == "local-env-model"
