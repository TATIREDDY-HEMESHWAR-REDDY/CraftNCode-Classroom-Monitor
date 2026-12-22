import cv2
import numpy as np
import pytest

import cv_attendance as att


def synthetic_face(seed, noise_seed):
    """A stand-in 'face': a fixed smooth texture per student plus fresh noise per photo."""
    base = cv2.GaussianBlur(np.random.default_rng(seed).integers(0, 256, (120, 120)).astype(np.uint8), (9, 9), 0)
    noise = np.random.default_rng(1000 + noise_seed).normal(0, 6, base.shape)
    return np.clip(base + noise, 0, 255).astype(np.uint8)


@pytest.fixture()
def trained(tmp_path):
    for sid, seed in [("21BCE1001", 1), ("21BCE1002", 2), ("21BCE1003", 3)]:
        d = tmp_path / "faces" / sid
        d.mkdir(parents=True)
        for i in range(5):
            cv2.imwrite(str(d / f"{i}.png"), synthetic_face(seed, seed * 10 + i))
    model, labels = tmp_path / "m.yml", tmp_path / "labels.txt"
    att.train_from_folder(str(tmp_path / "faces"), model_path=str(model), labels_path=str(labels))
    return att.load_model(str(model), str(labels))


def test_recognises_each_enrolled_student(trained):
    recognizer, names = trained
    assert names == ["21BCE1001", "21BCE1002", "21BCE1003"]
    for seed, sid in enumerate(names, start=1):
        who, confidence = att.identify(recognizer, names, synthetic_face(seed, 999))
        assert who == sid and confidence < att.CONFIDENCE_THRESHOLD


def test_unfamiliar_face_is_unknown(trained):
    # Synthetic textures all look alike to LBPH, so use an image with clearly different
    # structure (a gradient) as the unenrolled person.
    recognizer, names = trained
    stranger = np.tile(np.linspace(0, 255, 120).astype(np.uint8), (120, 1))
    who, confidence = att.identify(recognizer, names, stranger)
    assert who == "Unknown" and confidence >= att.CONFIDENCE_THRESHOLD


def test_no_model_means_unknown_not_a_made_up_id():
    assert att.identify(None, [], synthetic_face(1, 1)) == ("Unknown", None)
    assert att.load_model("missing.yml", "missing.txt") == (None, [])


def test_log_marks_each_student_once_and_never_unknown(tmp_path):
    log = att.AttendanceLog(str(tmp_path / "log.txt"))
    assert log.mark("21BCE1001")
    assert not log.mark("21BCE1001")
    assert not log.mark("Unknown")
    lines = (tmp_path / "log.txt").read_text().splitlines()
    assert len(lines) == 1 and lines[0].endswith("Logged Attendance for: 21BCE1001")


def test_track_attendance_on_a_video_without_a_model(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    path = str(tmp_path / "blank.avi")
    out = cv2.VideoWriter(path, cv2.VideoWriter_fourcc(*"MJPG"), 5, (320, 240))
    for _ in range(5):
        out.write(np.zeros((240, 320, 3), np.uint8))
    out.release()
    assert att.track_attendance(path, show=False) == []
