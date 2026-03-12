# ************************************************************************* #
#                                                                           #
#                                                      :::      ::::::::    #
#  space_station.py                                  :+:      :+:    :+:    #
#                                                  +:+ +:+         +:+      #
#  By: qdecross <qdecross@student.42.fr>         +#+  +:+       +#+         #
#                                              +#+#+#+#+#+   +#+            #
#  Created: 2026/02/12 14:28:40 by qdecross        #+#    #+#               #
#  Updated: 2026/03/12 13:14:01 by qdecross        ###   ########.fr        #
#                                                                           #
# ************************************************************************* #

from pydantic import BaseModel, Field, ValidationError
from datetime import datetime
from typing import Optional


class SpaceStation(BaseModel):
    """
    Represents a space station's operational status and basic information.

    Attributes:
        station_id (str): Unique identifier (3-10 chars).
        name (str): Name of the station (1-50 chars).
        crew_size (int): Current number of crew members (1-20).
        power_level (float): Energy reserves in percentage (0.0-100.0).
        oxygen_level (float): Life support status in percentage (0.0-100.0).
        last_maintenance (datetime): Timestamp of last maintenance check.
        is_operational (bool): Overall status of the station. Defaults to True.
        notes (Optional[str]): Additional comments or logs.
    """

    station_id: str = Field(..., min_length=3, max_length=10)
    name: str = Field(..., min_length=1, max_length=50)
    crew_size: int = Field(..., ge=1, le=20)
    power_level: float = Field(..., ge=0.0, le=100.0)
    oxygen_level: float = Field(..., ge=0.0, le=100.0)
    last_maintenance: datetime
    is_operational: bool = Field(default=True)
    notes: Optional[str] = Field(default=None, max_length=200)


def main():
    """
    Main entry point for testing SpaceStation model validation.
    Attempts to create valid and invalid SpaceStation instances.
    """
    print("Space Station Data Validation")
    print("="*50)
    try:
        valid_station = SpaceStation(
            station_id="ISS001",
            name="International Space Station",
            crew_size=6,
            power_level=85.5,
            oxygen_level=92.3,
            last_maintenance="1996-02-19 16:00:00+00:00",
            is_operational=True,
            notes="test de note"
        )
        print("Valid station created:")
        print(f"ID: {valid_station.station_id}")
        print(f"Name: {valid_station.name}")
        print(f"Crew: {valid_station.crew_size} people")
        print(f"Power: {valid_station.power_level}%")
        print(f"Oxygen: {valid_station.oxygen_level}%")
        if valid_station.is_operational:
            print("Status: Operational")
        else:
            print("Status: Down")
    except Exception as e:
        print(f"Error: {e}")

    print("\n--- Testing Invalid Data ---")

    try:
        invalid_station = SpaceStation(
            station_id="BAD",
            name="Too Many People",
            crew_size=25,
            power_level=85.5,
            oxygen_level=92.3,
            last_maintenance="1996-02-19 16:00:00+00:00",
            is_operational=True,
        )
        print("Valid station created:")
        print(f"ID: {invalid_station.station_id}")
        print(f"Name: {invalid_station.name}")
        print(f"Crew: {invalid_station.crew_size} people")
        print(f"Power: {invalid_station.power_level}%")
        print(f"Oxygen: {invalid_station.oxygen_level}%")
        if invalid_station.is_operational:
            print("Status: Operational")
        else:
            print("Status: Down")
    except ValidationError as e:
        print("Expected validation error:")
        for error in e.errors():
            print(error['msg'])


if __name__ == "__main__":
    main()
