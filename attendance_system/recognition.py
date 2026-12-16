from pathlib import Path

import cv2
import numpy as np
from PIL import Image

from .config import AppPaths


class FaceRecognitionService:
    """Owns OpenCV cascade and LBPH model operations."""

    def __init__(self, paths: AppPaths):
        self.paths = paths

    @staticmethod
    def load_detector():
        cascade_path = (
            Path(cv2.data.haarcascades) / "haarcascade_frontalface_default.xml"
        )
        detector = cv2.CascadeClassifier(str(cascade_path))
        if detector.empty():
            raise RuntimeError(f"Could not load face detector: {cascade_path}")
        return detector

    @staticmethod
    def create_recognizer():
        try:
            return cv2.face.LBPHFaceRecognizer_create()
        except AttributeError as exc:
            raise RuntimeError(
                "OpenCV face-recognition support is unavailable; "
                "install opencv-contrib-python."
            ) from exc

    @staticmethod
    def _student_id_from_filename(image_path: Path) -> int:
        stem = image_path.stem
        if "_" in stem:
            return int(stem.split("_", maxsplit=1)[0])

        legacy_parts = stem.split(".")
        if len(legacy_parts) >= 4:
            return int(legacy_parts[-2])
        raise ValueError(f"Unrecognized training image name: {image_path.name}")

    def train(self) -> int:
        faces = []
        identifiers = []
        for image_path in self.paths.training_images.glob("*.jpg"):
            try:
                student_id = self._student_id_from_filename(image_path)
                with Image.open(image_path) as image:
                    face = np.array(image.convert("L"), dtype="uint8")
                if face.size:
                    identifiers.append(student_id)
                    faces.append(face)
            except (ValueError, OSError):
                continue

        if not faces:
            raise ValueError("No valid training images found.")

        recognizer = self.create_recognizer()
        recognizer.train(faces, np.array(identifiers))
        recognizer.write(str(self.paths.model_file))
        return len(set(identifiers))

    def load_model(self):
        recognizer = self.create_recognizer()
        model_file = self.paths.model_file
        if not model_file.exists() and self.paths.legacy_model_file.exists():
            model_file = self.paths.legacy_model_file
        recognizer.read(str(model_file))
        return recognizer
