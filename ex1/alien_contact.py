# ************************************************************************* #
#                                                                           #
#                                                      :::      ::::::::    #
#  alien_contact.py                                  :+:      :+:    :+:    #
#                                                  +:+ +:+         +:+      #
#  By: qdecross <qdecross@student.42.fr>         +#+  +:+       +#+         #
#                                              +#+#+#+#+#+   +#+            #
#  Created: 2026/02/12 15:20:03 by qdecross        #+#    #+#               #
#  Updated: 2026/03/12 13:21:37 by qdecross        ###   ########.fr        #
#                                                                           #
# ************************************************************************* #

from enum import Enum
from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field, model_validator, ValidationError


class ContactType(str, Enum):
    """
    Enumeration representing different types of alien contact.

    Attributes:
        RADIO: Contact via radio signals.
        VISUAL: Visual confirmation of contact.
        PHYSICAL: Physical interaction or presence.
        TELEPATHIC: Communication via thought transfer.
    """
    RADIO = "radio"
    VISUAL = "visual"
    PHYSICAL = "physical"
    TELEPATHIC = "telepathic"


class AlienContact(BaseModel):
    """
    Represents a documented alien contact event with validation rules.

    Attributes:
        contact_id (str): Unique identifier starting with 'AC', length 5-15.
        timestamp (datetime): When the contact occurred.
        location (str): Where the contact occurred, length 3-100.
        contact_type (ContactType): Classification of the contact.
        signal_strength (float): Strength of signal (0.0-10.0).
        duration_minutes (int): Duration of contact in minutes (1-1440).
        witness_count (int): Number of witnesses (1-100).
        message_received (Optional[str]): Decoded message content if any.
        is_verified (bool): Whether the contact has been officially verified.
    """
    contact_id: str = Field(..., min_length=5, max_length=15)
    timestamp: datetime
    location: str = Field(..., min_length=3, max_length=100)
    contact_type: ContactType
    signal_strength: float = Field(..., ge=0.0, le=10.0)
    duration_minutes: int = Field(..., ge=1, le=1440)
    witness_count: int = Field(..., ge=1, le=100)
    message_received: Optional[str] = Field(default=None, max_length=500)
    is_verified: bool = Field(default=False)

    @model_validator(mode="after")
    def check_business_rules(self) -> 'AlienContact':
        """
        Validates business logic constraints for alien contacts.

        Raises:
            ValueError: If contact_id format is invalid.
            ValueError: If unverified physical contact.
            ValueError: If telepathic contact has insufficient witnesses.
            ValueError: If strong signal has no associated message.

        Returns:
            AlienContact: The validated model instance.
        """
        if not self.contact_id.startswith("AC"):
            raise ValueError('Contact ID must start with "AC"')

        if self.contact_type == ContactType.PHYSICAL and not self.is_verified:
            raise ValueError("Physical contact reports must be verified")

        if self.contact_type == ContactType.TELEPATHIC\
                and self.witness_count < 3:
            raise ValueError("Telepathic contact requires "
                             "at least 3 witnesses")

        if self.signal_strength > 7.0\
                and not self.message_received:
            raise ValueError("Strong signals (>7.0) "
                             "should include received messages")

        return self


def main():
    """
    Main entry point for testing AlienContact validation logic.
    Creates valid and invalid instances to demonstrate Pydantic behavior.
    """

    print("\nAlien Contact Log Validation")
    print("=" * 30)

    try:
        valid_log = AlienContact(
            contact_id="AC_2024_001",
            timestamp="2024-10-31T23:45:00",
            location="Area 51, Nevada",
            contact_type=ContactType.RADIO,
            signal_strength=8.5,
            duration_minutes=45,
            witness_count=5,
            message_received="Greetings from Zeta Reticuli",
            is_verified=True
        )

        print("Valid contact report:")
        print(f"ID: {valid_log.contact_id}")
        print(f"Type: {valid_log.contact_type.value}")
        print(f"Location: {valid_log.location}")
        print(f"Signal: {valid_log.signal_strength}/10")
        print(f"Duration: {valid_log.duration_minutes} minutes")
        print(f"Witnesses: {valid_log.witness_count}")
        print(f"Message: '{valid_log.message_received}'")

    except Exception as e:
        print(f"Unexpected Error: {e}")

    print("\n" + "=" * 30)

    try:
        _ = AlienContact(
            contact_id="AC_9999_BAD",
            timestamp="2024-11-01T00:00:00",
            location="Unknown Mind",
            contact_type=ContactType.TELEPATHIC,
            signal_strength=4.2,
            duration_minutes=10,
            witness_count=1,
            is_verified=False
        )
        print("Error: Invalid contact should not be created!")

    except ValidationError as e:
        print("Expected validation error:")
        for error in e.errors():
            print(error['msg'].replace("Value error, ", ""))


if __name__ == "__main__":
    main()
