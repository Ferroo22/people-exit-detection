import time
import numpy as np


def camera_wait_frame(width=640, height=480):
    """
    Placeholder frame shown in browser when camera is not connected.
    """
    frame = np.zeros((height, width, 3), dtype=np.uint8)
    return frame


def wait_for_camera(setup_camera_fn, camera_type, camera_source, stop_event, retry_sec=2):
    """
    Keeps trying to connect to the camera until successful or stopped.
    """
    while not stop_event.is_set():
        try:
            print("Attempting to connect to camera...")
            camera = setup_camera_fn(camera_type, camera_source)

            print("Camera connected")
            return camera


        except Exception as e:
            print("Camera not available:", e)

        time.sleep(retry_sec)

    return None


def camera_manager_loop(
    setup_camera_fn,
    camera_type,
    camera_source,
    frame_state,
    stop_event,
    runtime_state,
    start_capture_loop_fn,
):
    camera = None

    while not stop_event.is_set():
        camera = wait_for_camera(
            setup_camera_fn,
            camera_type,
            camera_source,
            stop_event
        )

        if camera is None:
            break

        runtime_state["camera_connected"] = True

        frame_state["frame"] = None
        frame_state["camera_failed"] = False

        start_capture_loop_fn(camera, frame_state)

        # Monitor camera health
        while not stop_event.is_set():
            time.sleep(0.5)
            
            if frame_state.get("camera_failed"):
                print("Camera disconnected (reported by capture loop)")
                runtime_state["camera_connected"] = False
                break

        camera.release()
        camera = None
