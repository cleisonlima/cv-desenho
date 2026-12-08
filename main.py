import cv2
import mediapipe as mp
import numpy as np
import time
from datetime import datetime

CAMERA_WIDTH = 960
CAMERA_HEIGHT = 540
THICKNESS = 8
ERASER_THICKNESS = 38

COLORS = [
    (0, 0, 255),
    (0, 255, 255),
    (255, 0, 255),
    (255, 255, 255),
    (255, 0, 0),
    (0, 255, 0),
]


def finger_is_up(hand_landmarks, tip_id, pip_id):
    tip = hand_landmarks.landmark[tip_id]
    pip = hand_landmarks.landmark[pip_id]
    return tip.y < pip.y


def point_from_landmark(landmark, width, height):
    return int(landmark.x * width), int(landmark.y * height)


def save_canvas(canvas):
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"desenho_{timestamp}.png"
    cv2.imwrite(filename, canvas)
    return filename


def main():
    cap = cv2.VideoCapture(0)
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, CAMERA_WIDTH)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, CAMERA_HEIGHT)

    if not cap.isOpened():
        raise RuntimeError("Não foi possível abrir a câmera. Verifique permissões e se ela está disponível.")

    mp_hands = mp.solutions.hands
    mp_drawing = mp.solutions.drawing_utils
    hands = mp_hands.Hands(
        static_image_mode=False,
        max_num_hands=1,
        model_complexity=0,
        min_detection_confidence=0.65,
        min_tracking_confidence=0.65,
    )

    canvas = np.zeros((CAMERA_HEIGHT, CAMERA_WIDTH, 3), dtype=np.uint8)
    previous_point = None
    brush_thickness = THICKNESS
    tool = "brush"
    brush_color = COLORS[0]
    status_message = "APONTE O DEDO PARA DESENHAR"
    status_until = 0.0
    previous_time = time.time()

    cv2.namedWindow("Desenho por Visão Computacional", cv2.WINDOW_NORMAL)

    try:
        while True:
            ok, frame = cap.read()
            if not ok:
                break

            frame = cv2.flip(frame, 1)
            frame_height, frame_width = frame.shape[:2]
            if canvas.shape[:2] != (frame_height, frame_width):
                canvas = np.zeros((frame_height, frame_width, 3), dtype=np.uint8)

            rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            rgb.flags.writeable = False
            results = hands.process(rgb)
            rgb.flags.writeable = True

            overlay = frame.copy()

            # Barra superior e paleta de cores
            cv2.rectangle(overlay, (0, 0), (frame_width, 82), (25, 25, 25), -1)

            cv2.putText(overlay, "BRUSH", (18, 29), cv2.FONT_HERSHEY_SIMPLEX, 0.65, (255, 255, 255), 2)
            cv2.rectangle(overlay, (15, 38), (105, 72), (55, 55, 55), -1)
            cv2.rectangle(overlay, (15, 38), (105, 72), (0, 255, 255) if tool == "brush" else (120, 120, 120), 3)

            cv2.putText(overlay, "ERASER", (128, 29), cv2.FONT_HERSHEY_SIMPLEX, 0.65, (255, 255, 255), 2)
            cv2.rectangle(overlay, (125, 38), (215, 72), (55, 55, 55), -1)
            cv2.rectangle(overlay, (125, 38), (215, 72), (0, 255, 255) if tool == "eraser" else (120, 120, 120), 3)

            cv2.putText(overlay, "CLEAR", (238, 29), cv2.FONT_HERSHEY_SIMPLEX, 0.65, (255, 255, 255), 2)
            cv2.rectangle(overlay, (235, 38), (325, 72), (55, 55, 55), -1)

            cv2.putText(overlay, "SAVE", (348, 29), cv2.FONT_HERSHEY_SIMPLEX, 0.65, (255, 255, 255), 2)
            cv2.rectangle(overlay, (345, 38), (435, 72), (55, 55, 55), -1)

            color_x = 500
            for color in COLORS:
                cv2.rectangle(overlay, (color_x, 38), (color_x + 52, 72), color, -1)
                if color == brush_color:
                    cv2.rectangle(overlay, (color_x - 3, 35), (color_x + 55, 75), (0, 255, 255), 3)
                color_x += 58

            cv2.putText(overlay, "1 dedo: desenhar | 2 dedos: pausa | Q: sair", (660, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.48, (220, 220, 220), 1)

            index_up = False
            drawing_point = None

            if results.multi_hand_landmarks:
                for hand_landmarks in results.multi_hand_landmarks:
                    mp_drawing.draw_landmarks(overlay, hand_landmarks, mp_hands.HAND_CONNECTIONS)

                    index_tip = hand_landmarks.landmark[8]
                    middle_tip = hand_landmarks.landmark[12]
                    index_up = finger_is_up(hand_landmarks, 8, 6)
                    middle_up = finger_is_up(hand_landmarks, 12, 10)
                    ring_up = finger_is_up(hand_landmarks, 16, 14)
                    pinky_up = finger_is_up(hand_landmarks, 20, 18)

                    drawing_point = point_from_landmark(index_tip, frame_width, frame_height)
                    cv2.circle(overlay, drawing_point, 9, brush_color if tool == "brush" else (255, 255, 255), -1)

                    if index_up and middle_up:
                        previous_point = None
                        status_message = "PAUSA - retire um dedo"
                        status_until = time.time() + 0.12

                    elif index_up and not middle_up:
                        x, y = drawing_point
                        if y < 82:
                            previous_point = None

                            if 15 <= x <= 105:
                                tool = "brush"
                                status_message = "PINCEL"
                                status_until = time.time() + 0.8
                            elif 125 <= x <= 215:
                                tool = "eraser"
                                status_message = "BORRACHA"
                                status_until = time.time() + 0.8
                            elif 235 <= x <= 325:
                                canvas[:] = 0
                                status_message = "TELA LIMPA"
                                status_until = time.time() + 1.0
                            elif 345 <= x <= 435:
                                filename = save_canvas(canvas)
                                status_message = f"SALVO: {filename}"
                                status_until = time.time() + 2.0
                            else:
                                color_x = 500
                                for color in COLORS:
                                    if color_x <= x <= color_x + 52:
                                        brush_color = color
                                        status_message = "COR ALTERADA"
                                        status_until = time.time() + 0.8
                                        break
                                    color_x += 58
                        else:
                            thickness = ERASER_THICKNESS if tool == "eraser" else brush_thickness
                            color = (0, 0, 0) if tool == "eraser" else brush_color
                            if previous_point is not None:
                                cv2.line(canvas, previous_point, drawing_point, color, thickness, cv2.LINE_AA)
                            else:
                                cv2.circle(canvas, drawing_point, thickness // 2, color, -1, cv2.LINE_AA)
                            previous_point = drawing_point
                    else:
                        previous_point = None

            # Fundos transparentes mostram a câmera e o desenho juntos
            gray = cv2.cvtColor(canvas, cv2.COLOR_BGR2GRAY)
            _, mask = cv2.threshold(gray, 1, 255, cv2.THRESH_BINARY)
            mask_inv = cv2.bitwise_not(mask)
            frame_background = cv2.bitwise_and(overlay, overlay, mask=mask_inv)
            canvas_foreground = cv2.bitwise_and(canvas, canvas, mask=mask)
            combined = cv2.add(frame_background, canvas_foreground)

            now = time.time()
            fps = 1.0 / max(now - previous_time, 1e-6)
            previous_time = now

            if now < status_until:
                cv2.rectangle(combined, (12, 96), (360, 142), (20, 20, 20), -1)
                cv2.putText(combined, status_message, (24, 126), cv2.FONT_HERSHEY_SIMPLEX, 0.58, (0, 255, 255), 2)

            cv2.rectangle(combined, (12, frame_height - 44), (150, frame_height - 10), (20, 20, 20), -1)
            cv2.putText(combined, f"FPS: {int(fps)}", (24, frame_height - 20), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (0, 255, 0), 1)

            cv2.imshow("Desenho por Visão Computacional", combined)

            key = cv2.waitKey(1) & 0xFF
            if key == ord("q"):
                break
            if key == ord("c"):
                canvas[:] = 0
            if key == ord("s"):
                filename = save_canvas(canvas)
                status_message = f"SALVO: {filename}"
                status_until = time.time() + 2.0
            if key == ord("b"):
                tool = "brush"
            if key == ord("e"):
                tool = "eraser"
            if key in (ord("+"), ord("=")):
                brush_thickness = min(brush_thickness + 2, 40)
            if key == ord("-"):
                brush_thickness = max(brush_thickness - 2, 2)
    finally:
        hands.close()
        cap.release()
        cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
