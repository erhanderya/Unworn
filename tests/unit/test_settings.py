"""Tests for typed settings."""

from poem2song.config.settings import Settings


def test_settings_can_be_loaded_from_kwargs() -> None:
    """Direct initialization should preserve typed values."""

    settings = Settings(
        app_env="test",
        log_level="DEBUG",
        minimax_group_id="group-123",
    )

    assert settings.app_env == "test"
    assert settings.log_level == "DEBUG"
    assert settings.minimax_group_id == "group-123"
