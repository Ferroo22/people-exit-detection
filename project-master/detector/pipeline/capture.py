import threading


def start_capture_loop(camera, frame_state):
    def loop():
        while frame_state["running"]:
            try:
                frame = camera.read()  # your Camera.read() returns frame or None

                if frame is None:
                    raise RuntimeError("Camera read returned None")

                with frame_state["lock"]:
                    frame_state["frame"] = frame  # overwrite → drop backlog

            except Exception as e:
                print("Capture loop error:", e)

                # Signal failure to camera manager
                frame_state["camera_failed"] = True
                break  # exit capture thread cleanly

    threading.Thread(target=loop, daemon=True).start()
