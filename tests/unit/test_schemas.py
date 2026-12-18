# aiops-motoru/tests/unit/test_schemas.py
#
# Adım: 1.2  (IMPLEMENTATION_PLAN.md)
#
# Amaç:
#   Pydantic şemalarının doğrulama testleri.
#
# Nasıl çalışır:
#   - Geçersiz öncelik, eksik alan, fazladan alan gibi durumlar reddedilmeli.
#
# İlişkili dosyalar:
#   - shared/aiops_common/schemas.py

from __future__ import annotations

from datetime import UTC, datetime, timedelta, timezone

import pytest
from pydantic import ValidationError

from aiops_common.schemas import SCHEMA_VERSION, LogEvent, LogLevel, ParsedLog, Priority


def make_log(**overrides: object) -> dict[str, object]:
    data: dict[str, object] = {
        "service": "shop-api",
        "timestamp": datetime(2026, 12, 17, 9, 0, 0, tzinfo=UTC),
        "level": "ERROR",
        "message": "payment failed for order 42",
        "source": "docker_logs",
    }
    data.update(overrides)
    return data


def make_parsed(**overrides: object) -> dict[str, object]:
    data = make_log(template_id=7, template="payment failed for order <*>", parameters=["42"])
    data.update(overrides)
    return data


# --- Priority ---


def test_priority_has_four_levels():
    assert [p.value for p in Priority] == ["P1", "P2", "P3", "P4"]


def test_invalid_priority_is_rejected():
    with pytest.raises(ValueError):
        Priority("P5")


# --- LogEvent ---


def test_valid_log_event():
    event = LogEvent(**make_log())
    assert event.service == "shop-api"
    assert event.level is LogLevel.ERROR
    assert event.schema_version == SCHEMA_VERSION


def test_missing_field_is_rejected():
    data = make_log()
    del data["message"]
    with pytest.raises(ValidationError):
        LogEvent(**data)


def test_extra_field_is_rejected():
    with pytest.raises(ValidationError):
        LogEvent(**make_log(unexpected="x"))


def test_empty_service_is_rejected():
    with pytest.raises(ValidationError):
        LogEvent(**make_log(service=""))


def test_invalid_level_is_rejected():
    with pytest.raises(ValidationError):
        LogEvent(**make_log(level="LOUD"))


@pytest.mark.parametrize(
    ("raw", "expected"),
    [
        ("error", LogLevel.ERROR),
        ("Warn", LogLevel.WARNING),
        ("WARNING", LogLevel.WARNING),
        ("fatal", LogLevel.CRITICAL),
        (" info ", LogLevel.INFO),
    ],
)
def test_level_is_normalized(raw, expected):
    assert LogEvent(**make_log(level=raw)).level is expected


def test_naive_timestamp_is_rejected():
    with pytest.raises(ValidationError):
        LogEvent(**make_log(timestamp=datetime(2026, 12, 17, 9, 0, 0)))


def test_timestamp_is_converted_to_utc():
    istanbul = timezone(timedelta(hours=3))
    event = LogEvent(**make_log(timestamp=datetime(2026, 12, 17, 12, 0, 0, tzinfo=istanbul)))
    assert event.timestamp == datetime(2026, 12, 17, 9, 0, 0, tzinfo=UTC)
    assert event.timestamp.utcoffset() == timedelta(0)


def test_json_round_trip():
    event = LogEvent(**make_log())
    restored = LogEvent.model_validate_json(event.model_dump_json())
    assert restored == event


def test_invalid_schema_version_is_rejected():
    with pytest.raises(ValidationError):
        LogEvent(**make_log(schema_version=0))


# --- ParsedLog ---


def test_valid_parsed_log_keeps_log_fields():
    parsed = ParsedLog(**make_parsed())
    assert parsed.template_id == 7
    assert parsed.parameters == ["42"]
    assert parsed.service == "shop-api"


def test_parsed_log_requires_template():
    data = make_parsed()
    del data["template_id"]
    with pytest.raises(ValidationError):
        ParsedLog(**data)


def test_parsed_log_parameters_default_to_empty():
    data = make_parsed()
    del data["parameters"]
    assert ParsedLog(**data).parameters == []


def test_parsed_log_negative_template_id_is_rejected():
    with pytest.raises(ValidationError):
        ParsedLog(**make_parsed(template_id=-1))


def test_parsed_log_json_round_trip():
    parsed = ParsedLog(**make_parsed())
    assert ParsedLog.model_validate_json(parsed.model_dump_json()) == parsed
