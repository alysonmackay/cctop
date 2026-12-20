from __future__ import annotations

from dataclasses import asdict, dataclass, field
from enum import Enum
from pathlib import Path


class Status(str, Enum):
    DONE = "DONE"
    RUNNING = "RUNNING"
    FAILED = "FAILED"
    SUSPICIOUS = "SUSPICIOUS"
    UNKNOWN = "UNKNOWN"

class JobType(str, Enum):
    SP = "SP"
    OPT = "OPT" 
    FREQ = "FREQ" 
    OPTTS = "OPTTS" 
    CASSCF = "CASSCF"
    MRCI = "MRCI" 
    TDDFT = "TDDFT"
    UNKNOWN = "UNKNOWN"

@dataclass(slots=True)
class Warning:
    code: str
    message: str
    line: int | None = None


@dataclass(slots=True)
class ConfigWeight:
    weight: str
    occupation: str


@dataclass(slots=True)
class McscfState:
    root: int
    energy: float
    multiplicity: int | None = None
    block: int | None = None
    reference_weight: str | None = None
    weights: list[ConfigWeight] = field(default_factory=list)
    kind: str | None = None  # "reference" (initial) or "final" for MRCI


@dataclass(slots=True)
class LocalizedOrbital:
    mo: int
    composition: str


@dataclass(slots=True)
class LocalizedOrbitals:
    active_range: tuple[int, int] | None = None
    strongly_local_count: int = 0
    bond_count: int = 0
    delocalized_count: int = 0
    strongly_local: list[LocalizedOrbital] = field(default_factory=list)
    bonds: list[LocalizedOrbital] = field(default_factory=list)
    delocalized: list[LocalizedOrbital] = field(default_factory=list)


@dataclass(slots=True)
class ActiveOccupation:
    mo: int
    occupation: float


@dataclass(slots=True)
class SaTransition:
    state_index: int
    root: int
    multiplicity: int
    de_eh: float
    de_ev: float
    de_cm: float


@dataclass(slots=True)
class SaCasscfTransitions:
    lowest_root: int
    lowest_multiplicity: int
    lowest_energy_eh: float
    transitions: list[SaTransition] = field(default_factory=list)


@dataclass(slots=True)
class BrokenSymmetryCoupling:
    s_high_spin: float | None = None
    s2_high_spin: float | None = None
    s2_broken_sym: float | None = None
    energy_high_spin: float | None = None
    energy_broken_sym: float | None = None
    delta_e_ev: float | None = None
    delta_e_cm: float | None = None
    coupling_type: str | None = None  # "antiferromagnetic" or "ferromagnetic"
    j1_noodleman: float | None = None
    j2_bencini: float | None = None
    j3_yamaguchi: float | None = None
    # Corresponding-orbital overlaps (index, overlap), in ORCA's printed order.
    # All ~1.000 for a normal UHF solution; the trailing entries drop below 1
    # for the non-orthogonal magnetic orbitals of a broken-symmetry solution.
    orbital_overlaps: list[tuple[int, float]] = field(default_factory=list)


@dataclass(slots=True)
class NevptResult:
    root: int
    multiplicity: int | None
    reference_energy: float
    correction: float
    total_energy: float


@dataclass(slots=True)
class Calculation:
    path: Path
    program: str = "UNKNOWN"
    version: str | None = None
    status: Status = Status.UNKNOWN
    method: str | None = None
    basis: str | None = None
    charge: int | None = None
    multiplicity: int | None = None
    job_type: JobType = JobType.UNKNOWN
    final_energy: float | None = None
    gibbs_energy: float | None = None
    imaginary_frequency_count: int | None = None
    lowest_frequency: float | None = None
    runtime_seconds: int | None = None
    nprocs: int | None = None
    maxcore_mb: int | None = None
    termination: str | None = None
    warnings: list[Warning] = field(default_factory=list)
    casscf_final_energy: float | None = None
    casscf_states: list[McscfState] = field(default_factory=list)
    mrci_states: list[McscfState] = field(default_factory=list)
    nevpt2_results: list[NevptResult] = field(default_factory=list)
    localized_orbitals: LocalizedOrbitals | None = None
    active_occupations: list[ActiveOccupation] = field(default_factory=list)
    sa_casscf_transitions: SaCasscfTransitions | None = None
    nevpt2_transitions: SaCasscfTransitions | None = None
    bs_coupling: BrokenSymmetryCoupling | None = None

    @property
    def warning_count(self) -> int:
        return len(self.warnings)

    def to_record(self, root: Path | None = None) -> dict[str, object]:
        record = asdict(self)
        record["path"] = str(self.path if root is None else self.path.relative_to(root))
        record["status"] = self.status.value
        record["warnings"] = [asdict(warning) for warning in self.warnings]
        record["warning_count"] = self.warning_count
        for key in (
            "casscf_final_energy",
            "casscf_states",
            "mrci_states",
            "nevpt2_results",
            "localized_orbitals",
            "active_occupations",
            "sa_casscf_transitions",
            "nevpt2_transitions",
            "bs_coupling",
        ):
            record.pop(key, None)
        return record


EXPORT_FIELDS = [
    "path",
    "status",
    "program",
    "version",
    "method",
    "basis",
    "charge",
    "multiplicity",
    "final_energy",
    "gibbs_energy",
    "imaginary_frequency_count",
    "lowest_frequency",
    "runtime_seconds",
    "nprocs",
    "maxcore_mb",
    "termination",
    "warning_count",
]
