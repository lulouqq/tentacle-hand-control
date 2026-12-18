# Tentacle Hand Control

Computer vision controller for the bionic tentacles of **[Flora](https://robohall.tech/projects/flora)**, a five-metre robotic installation with 800+ living plants by media-art studio Robohall. It was shown for 30 days at the Moscow 2030 exhibition-forum at Bauman Moscow State Technical University (2025). Visitors moved the tentacles with their hands in front of a camera.

![Robotic tentacle](tentacle.jpg)

## How it works

1. A webcam captures video, and each frame is mirrored so movements feel natural.
2. MediaPipe Hands tracks up to two hands in real time and labels each one as left or right.
3. For each hand, the script reads the wrist position (x, y, z) and checks whether the hand is open or a fist by comparing each fingertip with the joint below it.
4. The result is sent as JSON over MQTT, with a separate topic for each hand. The robot's controller subscribes to these topics and moves the tentacle.

Example message on `robot/left_hand`:

```json
{"x": 312, "y": 240, "z": -0.04, "state": "Fist"}
```

## Run it

```bash
pip install -r requirements.txt
python tentacle_hand_control.py
```

Set `MQTT_BROKER` and `MQTT_PORT` in the script to your broker. Press `q` to quit.

## Tech

Python, OpenCV, MediaPipe, MQTT (paho-mqtt)

## My part

I wrote the computer vision side: hand tracking, gesture detection and publishing commands over MQTT. The robot hardware and its controller were built by Robohall.
