import csv
import tempfile
import unittest
from datetime import datetime
from pathlib import Path

from attendance_system.repositories import AttendanceRepository, StudentRepository


class StudentRepositoryTests(unittest.TestCase):
    def setUp(self):
        self.temporary_directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary_directory.cleanup)
        self.path = Path(self.temporary_directory.name) / "StudentDetails.csv"
        self.repository = StudentRepository(self.path)

    def test_loads_legacy_student_file(self):
        self.path.write_text(
            "SERIAL NO.,ID,NAME\n1,401,Bhavitha\n",
            encoding="utf-8",
        )
        self.assertEqual(self.repository.load(), {401: "Bhavitha"})

    def test_loads_legacy_student_file_with_extra_columns_and_blank_rows(self):
        self.path.write_text(
            "SERIAL NO.,,ID,,NAME\n,,,,\n1,,401,,Bhavitha\n",
            encoding="utf-8",
        )
        self.assertEqual(self.repository.load(), {401: "Bhavitha"})

    def test_merges_legacy_file_with_new_application_records(self):
        legacy_path = Path(self.temporary_directory.name) / "StudentDetails.csv"
        current_path = Path(self.temporary_directory.name) / "students.csv"
        legacy_path.write_text(
            "SERIAL NO.,ID,NAME\n1,401,Bhavitha\n",
            encoding="utf-8",
        )
        current_path.write_text("id,name\n402,Pranitha\n", encoding="utf-8")
        repository = StudentRepository(current_path, legacy_path)
        self.assertEqual(
            repository.load(), {401: "Bhavitha", 402: "Pranitha"}
        )

    def test_adds_student_without_replacing_legacy_columns(self):
        self.path.write_text(
            "SERIAL NO.,ID,NAME\n1,401,Bhavitha\n",
            encoding="utf-8",
        )
        self.repository.add(402, "Pranitha")
        with self.path.open(newline="", encoding="utf-8") as file:
            rows = list(csv.reader(file))
        self.assertEqual(rows[-1], ["2", "402", "Pranitha"])

    def test_rejects_student_file_with_unrecognized_columns(self):
        self.path.write_text("serial,name\n1,Student\n", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "ID and NAME"):
            self.repository.load()


class AttendanceRepositoryTests(unittest.TestCase):
    def setUp(self):
        self.temporary_directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary_directory.cleanup)
        self.repository = AttendanceRepository(Path(self.temporary_directory.name))
        self.timestamp = datetime(2026, 12, 16, 9, 30, 0)

    def test_marks_student_only_once_per_day(self):
        self.assertTrue(self.repository.mark(401, "Bhavitha", self.timestamp))
        self.assertFalse(self.repository.mark(401, "Bhavitha", self.timestamp))
        self.assertEqual(
            self.repository.read(self.timestamp.date()),
            [["401", "Bhavitha", "16-12-2026", "09:30:00"]],
        )

    def test_rejects_unexpected_attendance_header(self):
        path = self.repository.file_for(self.timestamp.date())
        path.write_text("id,name,date,time\n", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "unexpected attendance CSV header"):
            self.repository.read(self.timestamp.date())


if __name__ == "__main__":
    unittest.main()
