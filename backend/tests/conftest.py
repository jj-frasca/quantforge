from hypothesis import settings

# ADR-427: wall-clock is pytest-timeout's job (pytest.ini); a per-example deadline only made
# numerical properties fail under load. Loaded here so every @settings(...) inherits it.
settings.register_profile("quantforge", deadline=None)
settings.load_profile("quantforge")
