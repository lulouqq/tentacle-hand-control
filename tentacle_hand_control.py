import cv2
import mediapipe as mp
import paho.mqtt.client as mqtt
import json

mp_hands = mp.solutions.hands
mp_drawing = mp.solutions.drawing_utils

# Dependencies: pip install -r requirements.txt
# MQTT settings for the robot: set your broker below.
# If the broker needs a login, uncomment:
# client.username_pw_set("user", "pass")

MQTT_BROKER = "localhost"
MQTT_PORT = 1883
MQTT_TOPIC_LEFT = "robot/left_hand"
MQTT_TOPIC_RIGHT = "robot/right_hand"

client = mqtt.Client()
client.connect(MQTT_BROKER, MQTT_PORT, 60)
client.loop_start()

hands = mp_hands.Hands(
    max_num_hands=2,
    min_detection_confidence=0.5,
    model_complexity=1,
    static_image_mode=False
)

cap = cv2.VideoCapture(0)

TARGET_FPS = 20
_min_interval = 1.0 / TARGET_FPS
_last_pub = 0.0

def is_fist(landmarks):
    tip_ids = [4, 8, 12, 16, 20]
    folded_count = 0

    for tip_id in tip_ids:
        tip = landmarks.landmark[tip_id]
        base = landmarks.landmark[tip_id-2]

        if tip.y > base.y:
            folded_count += 1

    return folded_count >= 4

try:
    while True:
        ret, frame = cap.read()
        if not ret:
            break

        frame = cv2.flip(frame, 1) # mirror the camera image
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

        height, width, _ = frame.shape

        result = hands.process(rgb)

        if result.multi_hand_landmarks:
            for hand_landmarks, handedness in zip(result.multi_hand_landmarks, result.multi_handedness):
                label = handedness.classification[0].label

                wrist = hand_landmarks.landmark[0]
                x = int(wrist.x * width)
                y = int(wrist.y * height)
                z = wrist.z

                hand_is_fist = is_fist(hand_landmarks)
                hand_state = 'Fist' if hand_is_fist else 'Open'

                data = {'x': x, 'y': y, 'z': z, 'state': hand_state}

                if label == 'Left':
                    try:
                        client.publish(MQTT_TOPIC_LEFT, json.dumps(data))
                    except Exception as e:
                        print("MQTT LEFT publish error:", e)
                    print("LEFT:", data)

                elif label == 'Right':
                    try:
                        client.publish(MQTT_TOPIC_RIGHT, json.dumps(data))
                    except Exception as e:
                        print("MQTT RIGHT publish error:", e)
                    print("RIGHT:", data)

                mp_drawing.draw_landmarks(frame, hand_landmarks, mp_hands.HAND_CONNECTIONS,)
                cv2.putText(frame, label, (10, 40), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)

        cv2.imshow("Hands", frame)
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break
finally:
    cap.release()
    cv2.destroyAllWindows()

    try:
        client.loop_stop()
        client.disconnect()
    except Exception:
        pass