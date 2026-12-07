from hypothesis import given, settings
from hypothesis import strategies as st


def test_suite_profile_has_no_wall_clock_deadline() -> None:
    assert settings.default.deadline is None


@settings(max_examples=5)
@given(st.integers())
def test_per_test_settings_inherit_profile_deadline(_: int) -> None:
    assert settings.default.deadline is None


def test_decorated_settings_inherit_profile_deadline() -> None:
    assert settings(max_examples=5).deadline is None
