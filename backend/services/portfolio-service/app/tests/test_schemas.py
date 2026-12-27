import pytest
from pydantic import ValidationError

from app.schemas.portfolio import ContactCreate


def test_contact_payload_accepts_valid_email_and_message():
    payload = ContactCreate(
        name="Nitesh Verma",
        email="nitesh@example.com",
        message="I would like to discuss a project.",
    )

    assert payload.email == "nitesh@example.com"


@pytest.mark.parametrize(
    "values",
    [
        {"name": "N", "email": "nitesh@example.com", "message": "A message long enough."},
        {"name": "Nitesh", "email": "not-an-email", "message": "A message long enough."},
        {"name": "Nitesh", "email": "nitesh@example.com", "message": "Short"},
    ],
)
def test_contact_payload_rejects_invalid_input(values):
    with pytest.raises(ValidationError):
        ContactCreate(**values)
