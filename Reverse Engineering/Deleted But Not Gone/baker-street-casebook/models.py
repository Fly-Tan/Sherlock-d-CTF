"""Data models for cases and clues."""
from dataclasses import dataclass, field

@dataclass
class Case:
    number: int
    title: str
    solved: bool = False
    clues: list = field(default_factory=list)

@dataclass
class Clue:
    text: str
    weight: int = 1
