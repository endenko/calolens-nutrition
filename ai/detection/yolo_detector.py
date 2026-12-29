"""YOLO segmentation experimental adapter (E1–E5, lazy ultralytics import)."""

from __future__ import annotations

from pathlib import Path

from ai.inference.interfaces import BoundingBox, DetectedFoodInstance


class YOLOSegmentationAdapter:
    """Adapter supporting YOLOv8s-seg, YOLO11s-seg, YOLO26s-seg, and YOLOE experiments.

    Never assumes a generic checkpoint recognizes Vietnamese food categories without
    evaluation. Weights are loaded lazily so tests run without GPU/ultralytics installed.
    """

    def __init__(
        self, weights_path: str, model_version: str, *, conf_threshold: float = 0.25
    ) -> None:
        self.weights_path = weights_path
        self.model_version = model_version
        self.conf_threshold = conf_threshold
        self._model = None

    def _load(self) -> None:
        if self._model is not None:
            return
        if not Path(self.weights_path).exists():
            raise FileNotFoundError(f"YOLO checkpoint not found: {self.weights_path}")
        try:
            from ultralytics import YOLO  # type: ignore[import-not-found]
        except ImportError as exc:
            raise RuntimeError(
                "ultralytics is not installed. Install it in your research GPU environment."
            ) from exc
        self._model = YOLO(self.weights_path)

    def predict(self, image_path: str) -> list[DetectedFoodInstance]:
        self._load()
        assert self._model is not None
        results = self._model.predict(image_path, conf=self.conf_threshold, verbose=False)
        instances: list[DetectedFoodInstance] = []
        for r in results:
            names = r.names
            for idx, box in enumerate(r.boxes):
                xyxyn = box.xyxyn[0].tolist()
                cls_id = int(box.cls[0].item())
                conf = float(box.conf[0].item())
                instances.append(
                    DetectedFoodInstance(
                        instance_id=f"inst_{idx:03d}",
                        bounding_box=BoundingBox(xyxyn[0], xyxyn[1], xyxyn[2], xyxyn[3], True),
                        predicted_class=str(names.get(cls_id, cls_id)),
                        model_version=self.model_version,
                        detection_confidence=conf,
                    )
                )
        return instances
