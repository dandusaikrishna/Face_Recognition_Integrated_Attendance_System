import unittest
from pathlib import Path

from attendance_system.recognition import FaceRecognitionService


class FaceRecognitionServiceTests(unittest.TestCase):
    def test_reads_student_id_from_current_training_file_name(self):
        self.assertEqual(
            FaceRecognitionService._student_id_from_filename(Path("401_1.jpg")),
            401,
        )

    def test_reads_student_id_from_legacy_training_file_name(self):
        self.assertEqual(
            FaceRecognitionService._student_id_from_filename(
                Path(" Bhargavi.5.403.101.jpg")
            ),
            403,
        )

    def test_rejects_unrecognized_training_file_name(self):
        with self.assertRaises(ValueError):
            FaceRecognitionService._student_id_from_filename(Path("face.jpg"))


if __name__ == "__main__":
    unittest.main()
