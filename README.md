# Camera Node

A minimal MJPEG streaming camera application for the MemoryMesh architecture. This application captures webcam video and exposes it over the network for remote consumption.

## Installation

Install the required dependencies:

```bash
pip install -r requirements.txt
```

## Starting the Server

Run the application:

```bash
python main.py
```

The server will start on `0.0.0.0:8080` and begin capturing from the default webcam.

## Accessing the Stream

Once the server is running, the video stream is accessible at:

```
http://<device-ip>:8080/video
```

Replace `<device-ip>` with the IP address of the machine running this application.

## Consuming the Stream

### Using OpenCV (Python)

```python
import cv2

# Replace <camera-node-ip> with the actual IP address
cap = cv2.VideoCapture("http://<camera-node-ip>:8080/video")

while True:
    ret, frame = cap.read()
    if not ret:
        break
    
    cv2.imshow('Camera Stream', frame)
    
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()
```

### Using a Web Browser

Open the stream URL directly in a browser that supports MJPEG (e.g., Firefox):

```
http://<device-ip>:8080/video
```

### Using FFmpeg

```bash
ffmpeg -i http://<camera-node-ip>:8080/video -c copy output.mp4
```

## Logging

The application logs the following events:
- Webcam initialization status
- Client connection events
- Server startup information

## Notes

- The application uses `cv2.VideoCapture(0)` for webcam initialization
- Frames are JPEG encoded before transmission
- Uses `multipart/x-mixed-replace` for MJPEG streaming
- Designed to be lightweight for potential deployment on Arduino UNO Q