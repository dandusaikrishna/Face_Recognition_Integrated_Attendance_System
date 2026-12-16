import csv
from datetime import date, datetime
from pathlib import Path


class StudentRepository:
    """CSV-backed student records with support for the legacy project format."""

    def __init__(self, path: Path, legacy_path: Path | None = None):
        self.path = path
        self.legacy_path = legacy_path

    def load(self) -> dict[int, str]:
        students = {}
        sources = [self.path]
        if self.legacy_path is not None and self.legacy_path != self.path:
            sources.insert(0, self.legacy_path)

        for source in sources:
            if source.exists():
                students.update(self._load_file(source))
        return students

    @staticmethod
    def _load_file(path: Path) -> dict[int, str]:
        try:
            with path.open(newline="", encoding="utf-8") as file:
                reader = csv.DictReader(file)
                columns = {
                    (column or "").strip().casefold(): column
                    for column in (reader.fieldnames or [])
                }
                id_column = columns.get("id")
                name_column = columns.get("name")
                if id_column is None or name_column is None:
                    raise ValueError("student CSV must contain ID and NAME columns")

                students = {}
                for row in reader:
                    id_text = (row.get(id_column) or "").strip()
                    name = (row.get(name_column) or "").strip()
                    if not id_text and not name:
                        continue
                    student_id = int(id_text)
                    if not name:
                        raise ValueError(f"Student {student_id} has an empty name.")
                    students[student_id] = name
                return students
        except (OSError, csv.Error, KeyError, TypeError, ValueError) as exc:
            raise ValueError(
                f"Could not read student records in {path.name}: {exc}"
            ) from exc

    def add(self, student_id: int, name: str) -> None:
        new_file = not self.path.exists() or self.path.stat().st_size == 0
        if new_file:
            self.path.parent.mkdir(parents=True, exist_ok=True)
            row = [student_id, name]
            with self.path.open("a", newline="", encoding="utf-8") as file:
                writer = csv.writer(file)
                writer.writerow(["id", "name"])
                writer.writerow(row)
            return

        with self.path.open(newline="", encoding="utf-8") as existing_file:
            reader = csv.DictReader(existing_file)
            fieldnames = reader.fieldnames or []
            columns = {
                (column or "").strip().casefold(): column for column in fieldnames
            }
            id_column = columns.get("id")
            name_column = columns.get("name")
            if id_column is None or name_column is None:
                raise ValueError("student CSV must contain ID and NAME columns")
            serial_column = columns.get("serial no.")
            serial_number = sum(1 for _ in reader) + 1 if serial_column else None

        with self.path.open("a", newline="", encoding="utf-8") as file:
            writer = csv.writer(file)
            if serial_column:
                values = {
                    id_column: student_id,
                    name_column: name,
                    serial_column: serial_number,
                }
                writer.writerow([values.get(column) for column in fieldnames])
            else:
                writer.writerow([student_id, name])


class AttendanceRepository:
    """Daily attendance CSV storage."""

    HEADER = ["Id", "Name", "Date", "Time"]

    def __init__(self, directory: Path):
        self.directory = directory

    def file_for(self, day: date | None = None) -> Path:
        day = day or datetime.now().date()
        return self.directory / f"Attendance_{day:%d-%m-%Y}.csv"

    def read(self, day: date | None = None) -> list[list[str]]:
        path = self.file_for(day)
        if not path.exists():
            return []

        try:
            with path.open(newline="", encoding="utf-8") as file:
                rows = list(csv.reader(file))
            if rows and rows[0][:4] != self.HEADER:
                raise ValueError("unexpected attendance CSV header")
            return [row for row in rows[1:] if len(row) >= 4]
        except (OSError, csv.Error, UnicodeError, ValueError) as exc:
            raise ValueError(f"Could not read attendance file: {exc}") from exc

    def mark(
        self,
        student_id: int,
        name: str,
        at: datetime | None = None,
    ) -> bool:
        at = at or datetime.now()
        path = self.file_for(at.date())
        if any(row[0] == str(student_id) for row in self.read(at.date())):
            return False

        new_file = not path.exists()
        self.directory.mkdir(parents=True, exist_ok=True)
        with path.open("a", newline="", encoding="utf-8") as file:
            writer = csv.writer(file)
            if new_file:
                writer.writerow(self.HEADER)
            writer.writerow(
                [
                    student_id,
                    name,
                    at.strftime("%d-%m-%Y"),
                    at.strftime("%H:%M:%S"),
                ]
            )
        return True
