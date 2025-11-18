import time
from datetime import datetime
from typing import Optional

import cv2
import numpy as np
import streamlit as st

from db import ensure_tables, insert_record, fetch_recent
from emotion import detect_emotion_from_bgr

st.set_page_config(page_title="Face Emotion Detection", page_icon="😊", layout="wide")

# Ensure DB table exists on startup
ensure_tables()

st.title("Face Emotion Detection System")

with st.sidebar:
    st.header("Recent Records")
    recent = fetch_recent(10)
    if not recent:
        st.info("No records yet.")
    else:
        for r in recent:
            st.caption(
                f"{r['captured_at']}: {r['name']} - {r['emotion']} ({round(r['confidence'] or 0, 2)})"
            )

st.markdown("Fill the form, then click the camera button to detect emotions.")

with st.form("user_form"):
    col1, col2 = st.columns(2)
    with col1:
        name = st.text_input("Name", max_chars=100)
        mobile = st.text_input("Mobile Number", max_chars=20)
        father_name = st.text_input("Father Name", max_chars=100)
    with col2:
        address = st.text_area("Address", height=100)
        bio = st.text_area("Bio", height=100)
    submitted = st.form_submit_button("Save Form & Continue")

if submitted:
    if not name or not mobile:
        st.error("Please provide at least Name and Mobile Number.")
    else:
        st.success("Form saved in session; proceed to detection below.")
        st.session_state["form_data"] = {
            "name": name,
            "mobile": mobile,
            "father_name": father_name or "",
            "address": address or "",
            "bio": bio or "",
        }

# Camera and detection controls
st.subheader("Camera & Emotion Detection")
colA, colB = st.columns([3, 2])

with colA:
    start_btn = st.button("Open Camera & Detect", type="primary")
    stop_btn = st.button("Stop & Save")
    frame_area = st.empty()
    label_area = st.empty()

with colB:
    st.write("Latest Detected Emotion")
    latest_label = st.empty()
    latest_conf = st.empty()

if "latest_emotion" not in st.session_state:
    st.session_state["latest_emotion"] = None
    st.session_state["latest_confidence"] = 0.0

if start_btn:
    st.session_state["detecting"] = True

if stop_btn:
    st.session_state["detecting"] = False
    form = st.session_state.get("form_data")
    if not form:
        st.error("Fill and save the form first.")
    else:
        emotion = st.session_state.get("latest_emotion") or "neutral"
        conf = float(st.session_state.get("latest_confidence") or 0.0)
        insert_record(
            name=form["name"],
            mobile=form["mobile"],
            father_name=form.get("father_name", ""),
            address=form.get("address", ""),
            bio=form.get("bio", ""),
            emotion=emotion,
            confidence=conf,
            captured_at=datetime.utcnow(),
        )
        st.success(f"Saved record with emotion: {emotion} ({round(conf, 2)})")

# Run detection loop when active
if st.session_state.get("detecting"):
    # Use camera index 0; adjust if needed
    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        st.error("Unable to open camera. Try a different index or check permissions.")
        st.session_state["detecting"] = False
    else:
        # Target FPS control
        last_time = 0.0
        target_fps = 10.0
        try:
            while st.session_state.get("detecting"):
                ok, frame = cap.read()
                if not ok:
                    st.warning("Failed to read from camera.")
                    break
                # Resize for speed
                h, w = frame.shape[:2]
                scale = 640 / max(w, h)
                if scale < 1.0:
                    frame = cv2.resize(frame, (int(w * scale), int(h * scale)))

                # Detect emotion
                label, conf = detect_emotion_from_bgr(frame)

                # Draw label
                cv2.rectangle(frame, (0, 0), (frame.shape[1], 40), (0, 0, 0), -1)
                cv2.putText(
                    frame,
                    f"{label} ({conf:.2f})",
                    (10, 28),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.8,
                    (0, 255, 255),
                    2,
                    cv2.LINE_AA,
                )

                st.session_state["latest_emotion"] = label
                st.session_state["latest_confidence"] = float(conf)

                # Display
                frame_area.image(frame, channels="BGR", use_container_width=True)
                label_area.info(f"Detected: {label} ({conf:.2f})")
                latest_label.write(f"Emotion: {label}")
                latest_conf.write(f"Confidence: {conf:.2f}")

                # Simple FPS throttle
                now = time.time()
                sleep_for = max(0.0, (1.0 / target_fps) - (now - last_time))
                time.sleep(sleep_for)
                last_time = now
        finally:
            cap.release()
            cv2.destroyAllWindows()
