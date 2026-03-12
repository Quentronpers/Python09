# ************************************************************************* #
#                                                                           #
#                                                      :::      ::::::::    #
#  space_crew.py                                     :+:      :+:    :+:    #
#                                                  +:+ +:+         +:+      #
#  By: qdecross <qdecross@student.42.fr>         +#+  +:+       +#+         #
#                                              +#+#+#+#+#+   +#+            #
#  Created: 2026/02/12 15:43:50 by qdecross        #+#    #+#               #
#  Updated: 2026/03/12 13:26:05 by qdecross        ###   ########.fr        #
#                                                                           #
# ************************************************************************* #

from enum import Enum
from datetime import datetime
from typing import List
from pydantic import BaseModel, Field, model_validator, ValidationError


class Rank(str, Enum):
    """
    Enumeration of crew member ranks in ascending order of authority.

    Attributes:
        CADET: Entry-level rank.
        OFFICER: Standard operational rank.
        LIEUTENANT: Junior leadership rank.
        CAPTAIN: Senior leadership rank.
        COMMANDER: Highest operational authority.
    """

    CADET = "cadet"
    OFFICER = "officer"
    LIEUTENANT = "lieutenant"
    CAPTAIN = "captain"
    COMMANDER = "commander"


class CrewMember(BaseModel):
    """
    Represents an individual crew member detailed profile.

    Attributes:
        member_id (str): Unique ID (3-10 chars).
        name (str): Full name (2-50 chars).
        rank (Rank): Current rank.
        age (int): Age in years (18-80).
        specialization (str): Primary field of expertise (3-30 chars).
        years_experience (int): Professional experience in years (0-50).
        is_active (bool): Whether the member is currently available.
    """
    member_id: str = Field(..., min_length=3, max_length=10)
    name: str = Field(..., min_length=2, max_length=50)
    rank: Rank
    age: int = Field(..., ge=18, le=80)
    specialization: str = Field(..., min_length=3, max_length=30)
    years_experience: int = Field(..., ge=0, le=50)
    is_active: bool = Field(default=True)


class SpaceMission(BaseModel):
    """
    Represents a planned or ongoing space mission.

    Attributes:
        mission_id (str): Unique ID starting with 'M', length 5-15.
        mission_name (str): Descriptive name (3-100 chars).
        destination (str): Target celestial body or location.
        launch_date (datetime): Scheduled launch.
        duration_days (int): Mission length in days (1-3650).
        crew (List[CrewMember]): List of assigned crew (1-12 members).
        mission_status (str): Current state (e.g., 'planned').
        budget_millions (float): Cost in millions (1.0-10000.0).
    """
    mission_id: str = Field(..., min_length=5, max_length=15)
    mission_name: str = Field(..., min_length=3, max_length=100)
    destination: str = Field(..., min_length=3, max_length=50)
    launch_date: datetime
    duration_days: int = Field(..., ge=1, le=3650)
    crew: List[CrewMember] = Field(..., min_length=1, max_length=12)
    mission_status: str = Field(default="planned")
    budget_millions: float = Field(..., ge=1.0, le=10000.0)

    @model_validator(mode='after')
    def validate_mission_rules(self) -> 'SpaceMission':
        """
        Validates complex business rules for mission viability.

        Raises:
            ValueError: If mission_id doesn't start with 'M'.
            ValueError: If any assigned crew member is inactive.
            ValueError: If crew lacks a Captain or Commander.
            ValueError: If long missions (>1 year) lack 50% experienced crew.

        Returns:
            SpaceMission: The validated mission object.
        """
        if not self.mission_id.startswith('M'):
            raise ValueError("Mission ID must start with 'M'")
        if not all(member.is_active for member in self.crew):
            raise ValueError("All crew members must be active")
        has_leadership = any(
            member.rank in [Rank.COMMANDER, Rank.CAPTAIN]
            for member in self.crew
        )
        if not has_leadership:
            raise ValueError("Mission must have at least one "
                             "Commander or Captain")
        if self.duration_days > 365:
            experienced_count = sum(
                1 for member in self.crew if member.years_experience >= 5
            )
            if experienced_count < (len(self.crew) / 2):
                raise ValueError("Long missions (> 365 days) need 50% "
                                 "experienced crew (5+ years)")

        return self


def main():
    """
    Main entry point for testing SpaceMission and CrewMember validation.
    Creates valid and invalid mission scenarios to demonstrate rules.
    """

    print("\nSpace Mission Crew Validation")
    print("=" * 40)

    try:
        crew_members = [
            CrewMember(
                member_id="SC001",
                name="Sarah Connor",
                rank=Rank.COMMANDER,
                age=35,
                specialization="Mission Command",
                years_experience=12,
                is_active=True
            ),
            CrewMember(
                member_id="JS002",
                name="John Smith",
                rank=Rank.LIEUTENANT,
                age=29,
                specialization="Navigation",
                years_experience=6,
                is_active=True
            ),
            CrewMember(
                member_id="AJ003",
                name="Alice Johnson",
                rank=Rank.OFFICER,
                age=24,
                specialization="Engineering",
                years_experience=2,
                is_active=True
            )
        ]

        valid_mission = SpaceMission(
            mission_id="M2024_MARS",
            mission_name="Mars Colony Establishment",
            destination="Mars",
            launch_date="2030-05-15T10:00:00Z",
            duration_days=900,
            crew=crew_members,
            budget_millions=2500.0
        )

        print("\nValid mission created:")
        print(f"Mission: {valid_mission.mission_name}")
        print(f"ID: {valid_mission.mission_id}")
        print(f"Destination: {valid_mission.destination}")
        print(f"Duration: {valid_mission.duration_days} days")
        print(f"Budget: ${valid_mission.budget_millions}M")
        print(f"Crew size: {len(valid_mission.crew)}")
        print("Crew members:")
        for member in valid_mission.crew:
            print(f" - {member.name} ({member.rank.value}) - "
                  f"{member.specialization}")

    except Exception as e:
        print(f"Unexpected Error: {e}")

    print("\n" + "=" * 40)

    try:
        rookies = [
            CrewMember(
                member_id="RK001", name="Rookie One", rank=Rank.CADET,
                age=20, specialization="Cleaning", years_experience=0,
                is_active=True
            ),
            CrewMember(
                member_id="RK002", name="Rookie Two", rank=Rank.OFFICER,
                age=22, specialization="Cooking", years_experience=1,
                is_active=True
            )
        ]

        _ = SpaceMission(
            mission_id="M_FAIL_01",
            mission_name="Doomed Mission",
            destination="Sun",
            launch_date="2025-01-01T00:00:00Z",
            duration_days=10,
            crew=rookies,
            budget_millions=10.0
        )
        print("Error: Invalid mission should not be created!")

    except ValidationError as e:
        print("Expected validation error:")
        for error in e.errors():
            print(error['msg'].replace("Value error, ", ""))


if __name__ == "__main__":
    main()
