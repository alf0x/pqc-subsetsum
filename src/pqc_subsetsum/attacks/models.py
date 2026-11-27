"""Common data models for cryptanalysis algorithms."""

from dataclasses import dataclass
from enum import Enum

from pqc_subsetsum.crypto.models import BitVector


class AttackStatus(str, Enum):
    """Possible outcomes of a cryptanalysis algorithm."""

    FOUND = "found"
    NO_SOLUTION = "no_solution"
    LIMIT_REACHED = "limit_reached"


@dataclass(frozen=True, slots=True)
class AttackResult:
    """Result and computational metrics of an attack."""

    status: AttackStatus
    message: BitVector | None = None
    table_cells: int = 0
    nodes_visited: int = 0
