from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class AppPaths:
    """Filesystem locations used by the application."""

    root: Path

    @classmethod
    def from_project_root(cls, root: Path | None = None) -> "AppPaths":
        return cls((root or Path(__file__).resolve().parent.parent).resolve())

    @property
    def training_images(self) -> Path:
        return self.root / "TrainingImage"

    @property
    def model_directory(self) -> Path:
        return self.root / "TrainingImageLabel"

    @property
    def attendance_directory(self) -> Path:
        return self.root / "Attendance"

    @property
    def student_file(self) -> Path:
        return self.root / "StudentDetails" / "students.csv"

    @property
    def legacy_student_file(self) -> Path:
        return self.root / "StudentDetails" / "StudentDetails.csv"

    @property
    def model_file(self) -> Path:
        return self.model_directory / "trainer.yml"

    @property
    def legacy_model_file(self) -> Path:
        return self.model_directory / "Trainner.yml"

    @property
    def password_file(self) -> Path:
        return self.model_directory / "password.json"

    @property
    def legacy_password_file(self) -> Path:
        return self.model_directory / "psd.txt"

    def ensure_directories(self) -> None:
        for directory in (
            self.training_images,
            self.model_directory,
            self.attendance_directory,
            self.student_file.parent,
        ):
            directory.mkdir(parents=True, exist_ok=True)


SAMPLES_PER_PERSON = 50
CONFIDENCE_THRESHOLD = 50
