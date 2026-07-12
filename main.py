import cv2
import logging
import requests
import threading
import time
from fastapi import FastAPI, Request
from fastapi.responses import StreamingResponse
import uvicorn

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

app = FastAPI()

# Initialize webcam
cap = cv2.VideoCapture(0)

if not cap.isOpened():
    logger.error("Failed to open webcam")
    raise RuntimeError("Could not open webcam")

logger.info("Webcam started successfully")

# Backend server URL
BACKEND_URL = "http://10.91.54.95/video-stream"

# Streaming control
streaming_active = False
stream_thread = None


def stream_to_backend():
    """Continuously stream video frames to the backend server."""
    global streaming_active
    while streaming_active:
        ret, frame = cap.read()
        if not ret:
            logger.warning("Failed to read frame from webcam")
            time.sleep(0.1)
            continue

        # Encode frame as JPEG
        _, buffer = cv2.imencode('.jpg', frame)
        frame_bytes = buffer.tobytes()

        try:
            response = requests.post(
                BACKEND_URL,
                data=frame_bytes,
                headers={'Content-Type': 'image/jpeg'},
                timeout=5
            )
            if response.status_code != 200:
                logger.warning(f"Backend returned status {response.status_code}")
        except requests.RequestException as e:
            logger.error(f"Failed to send frame to backend: {e}")

        # Control frame rate
        time.sleep(0.033)  # ~30 FPS


def generate_frames():
    """Generate MJPEG frames for streaming."""
    while True:
        ret, frame = cap.read()
        if not ret:
            logger.warning("Failed to read frame from webcam")
            continue

        # Encode frame as JPEG
        _, buffer = cv2.imencode('.jpg', frame)
        frame_bytes = buffer.tobytes()

        # Yield frame in MJPEG format
        yield (b'--frame\r\n'
               b'Content-Type: image/jpeg\r\n\r\n' + frame_bytes + b'\r\n')


@app.get('/video')
async def video_stream(request: Request):
    """Stream video feed as MJPEG."""
    logger.info(f"Client connected: {request.client.host}")
    
    return StreamingResponse(
        generate_frames(),
        media_type='multipart/x-mixed-replace; boundary=frame'
    )


@app.post('/start-stream')
async def start_stream():
    """Start streaming video to backend server."""
    global streaming_active, stream_thread
    
    if streaming_active:
        return {"status": "already streaming"}
    
    streaming_active = True
    stream_thread = threading.Thread(target=stream_to_backend, daemon=True)
    stream_thread.start()
    logger.info("Started streaming to backend")
    return {"status": "streaming started"}


@app.post('/stop-stream')
async def stop_stream():
    """Stop streaming video to backend server."""
    global streaming_active
    
    streaming_active = False
    logger.info("Stopped streaming to backend")
    return {"status": "streaming stopped"}


if __name__ == '__main__':
    logger.info("Server starting on 0.0.0.0:8080")
    uvicorn.run(app, host='0.0.0.0', port=8080)