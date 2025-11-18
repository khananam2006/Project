from __future__ import annotations
import cv2
from fer import FER
from typing import Tuple, Optional

_detector: Optional[FER] = None


def get_detector() -> FER:
    global _detector
    if _detector is None:
        _detector = FER(mtcnn=True)
    return _detector


def detect_emotion_from_bgr(frame_bgr) -> Tuple[str, float]:
    """
    Returns (emotion_label, confidence). If none detected, returns ("neutral", 0.0).
    """
    detector = get_detector()
    # Convert BGR to RGB for fer
    frame_rgb = cv2.cvtColor(frame_bgr, cv2.COLOR_BGR2RGB)
    result = detector.top_emotion(frame_rgb)
    if result is None:
        return ("neutral", 0.0)
    label, score = result
    return (label or "neutral", float(score or 0.0))
