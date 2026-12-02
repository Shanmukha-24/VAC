from __future__ import annotations

import argparse
import time
from collections import deque
from pathlib import Path

import cv2
import numpy as np
from config import (
    CANVAS_HEIGHT,
    CANVAS_WIDTH,
    DEFAULT_LOWER_HSV,
    DEFAULT_UPPER_HSV,
    TOP_BAR_HEIGHT,
)

COLORS = (
    ("BLUE", (255, 0, 0)),
    ("GREEN", (0, 255, 0)),
    ("RED", (0, 0, 255)),
    ("YELLOW", (0, 255, 255)),
)

def make_canvas() -> np.ndarray:
    canvas = np.full((CANVAS_HEIGHT, CANVAS_WIDTH, 3), 255, dtype=np.uint8)
    draw_toolbar(canvas)
    return canvas


def draw_toolbar(image: np.ndarray) -> None:
    cv2.rectangle(image, (0, 0), (CANVAS_WIDTH - 1, TOP_BAR_HEIGHT - 1), (245, 245, 245), -1)

    clear_box = (20, 12, 130, 62)
    cv2.rectangle(image, (clear_box[0], clear_box[1]), (clear_box[2], clear_box[3]), (20, 20, 20), 2)
    cv2.putText(image, "CLEAR", (39, 45), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (20, 20, 20), 2)

    for index, (name, color) in enumerate(COLORS):
        x1 = 155 + index * 155
        x2 = x1 + 125
        cv2.rectangle(image, (x1, 12), (x2, 62), color, -1)
        text_color = (255, 255, 255) if name != "YELLOW" else (30, 30, 30)
        cv2.putText(image, name, (x1 + 25, 43), cv2.FONT_HERSHEY_SIMPLEX, 0.55, text_color, 2)


def create_trackbars() -> None:
    cv2.namedWindow("Marker Calibration")
    cv2.createTrackbar("Lower Hue", "Marker Calibration", DEFAULT_LOWER_HSV[0], 180, lambda _: None)
    cv2.createTrackbar("Lower Saturation", "Marker Calibration", DEFAULT_LOWER_HSV[1], 255, lambda _: None)
    cv2.createTrackbar("Lower Value", "Marker Calibration", DEFAULT_LOWER_HSV[2], 255, lambda _: None)
    cv2.createTrackbar("Upper Hue", "Marker Calibration", DEFAULT_UPPER_HSV[0], 180, lambda _: None)
    cv2.createTrackbar("Upper Saturation", "Marker Calibration", DEFAULT_UPPER_HSV[1], 255, lambda _: None)
    cv2.createTrackbar("Upper Value", "Marker Calibration", DEFAULT_UPPER_HSV[2], 255, lambda _: None)
    cv2.createTrackbar("Brush Size", "Marker Calibration", 5, 25, lambda _: None)


def read_trackbars() -> tuple[np.ndarray, np.ndarray, int]:
    lower_hsv = np.array([
        cv2.getTrackbarPos("Lower Hue", "Marker Calibration"),
        cv2.getTrackbarPos("Lower Saturation", "Marker Calibration"),
        cv2.getTrackbarPos("Lower Value", "Marker Calibration"),
    ], dtype=np.uint8)
    upper_hsv = np.array([
        cv2.getTrackbarPos("Upper Hue", "Marker Calibration"),
        cv2.getTrackbarPos("Upper Saturation", "Marker Calibration"),
        cv2.getTrackbarPos("Upper Value", "Marker Calibration"),
    ], dtype=np.uint8)
    brush_size = cv2.getTrackbarPos("Brush Size", "Marker Calibration")
    return lower_hsv, upper_hsv, max(brush_size, 1)


def find_marker(mask: np.ndarray) -> tuple[tuple[int, int] | None, float]:
    kernel = np.ones((5, 5), np.uint8)
    mask = cv2.erode(mask, kernel, iterations=1)
    mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel)
    mask = cv2.dilate(mask, kernel, iterations=2)

    contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    if not contours:
        return None, 0.0

    contour = max(contours, key=cv2.contourArea)
    area = cv2.contourArea(contour)
    if area < 500:
        return None, 0.0

    (x, y), radius = cv2.minEnclosingCircle(contour)
    moments = cv2.moments(contour)
    if moments["m00"] == 0:
        return None, 0.0

    center = (int(moments["m10"] / moments["m00"]), int(moments["m01"] / moments["m00"]))
    return center, radius


def toolbar_action(center: tuple[int, int], canvas_width: int) -> str | None:
    x, y = center
    if y > TOP_BAR_HEIGHT:
        return None
    if 20 <= x <= 130:
        return "clear"

    for index, (name, _) in enumerate(COLORS):
        x1 = 155 + index * 155
        if x1 <= x <= x1 + 125:
            return name
    return None


def draw_lines(
    canvas: np.ndarray,
    live_frame: np.ndarray,
    points: dict[str, deque[tuple[int, int]]],
    brush_size: int,
) -> None:
    for name, color in COLORS:
        stroke = points[name]
        previous = None
        for point in stroke:
            if previous is not None:
                cv2.line(canvas, previous, point, color, brush_size)
                cv2.line(live_frame, previous, point, color, brush_size)
            previous = point


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Virtual Air Canvas using Python and OpenCV")
    parser.add_argument("--camera", type=int, default=0, help="Webcam index (default: 0)")
    parser.add_argument("--save", type=Path, default=Path("outputs/drawing.png"), help="Output image path")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    capture = cv2.VideoCapture(args.camera)
    if not capture.isOpened():
        print(f"Error: Could not open webcam at index {args.camera}.")
        return 1

    create_trackbars()
    canvas = make_canvas()
    points: dict[str, deque[tuple[int, int]]] = {name: deque(maxlen=4096) for name, _ in COLORS}
    current_color = "BLUE"
    last_action = None
    last_action_time = 0.0

    cv2.namedWindow("Paint", cv2.WINDOW_NORMAL)
    cv2.namedWindow("Tracking", cv2.WINDOW_NORMAL)
    cv2.resizeWindow("Paint", CANVAS_WIDTH, CANVAS_HEIGHT)

    while True:
        ok, frame = capture.read()
        if not ok:
            print("Error: Could not read a frame from the webcam.")
            break

        frame = cv2.flip(frame, 1)
        frame = cv2.resize(frame, (CANVAS_WIDTH, CANVAS_HEIGHT))
        hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
        lower_hsv, upper_hsv, brush_size = read_trackbars()
        mask = cv2.inRange(hsv, lower_hsv, upper_hsv)
        center, radius = find_marker(mask)

        draw_toolbar(frame)

        if center is not None:
            cv2.circle(frame, center, max(int(radius), brush_size), (0, 255, 255), 2)
            action = toolbar_action(center, CANVAS_WIDTH)

            if action is not None:
                now = time.monotonic()
                if action != last_action or now - last_action_time > 0.8:
                    if action == "clear":
                        canvas = make_canvas()
                        points = {name: deque(maxlen=4096) for name, _ in COLORS}
                    else:
                        current_color = action
                    last_action = action
                    last_action_time = now
            elif center[1] > TOP_BAR_HEIGHT:
                canvas_x = int(center[0] * CANVAS_WIDTH / frame.shape[1])
                canvas_y = int(center[1] * CANVAS_HEIGHT / frame.shape[0])
                points[current_color].append((canvas_x, canvas_y))

        draw_lines(canvas, frame, points, brush_size)

        cv2.putText(frame, f"Color: {current_color}", (20, CANVAS_HEIGHT - 20),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, (20, 20, 20), 2)
        cv2.putText(frame, "Q: quit  S: save  C: clear", (CANVAS_WIDTH - 280, CANVAS_HEIGHT - 20),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.55, (20, 20, 20), 2)

        cv2.imshow("Tracking", frame)
        cv2.imshow("Paint", canvas)
        cv2.imshow("Marker Mask", mask)

        key = cv2.waitKey(1) & 0xFF
        if key == ord("q"):
            break
        if key == ord("c"):
            canvas = make_canvas()
            points = {name: deque(maxlen=4096) for name, _ in COLORS}
        if key == ord("s"):
            args.save.parent.mkdir(parents=True, exist_ok=True)
            cv2.imwrite(str(args.save), canvas)
            print(f"Saved drawing to {args.save}")

    capture.release()
    cv2.destroyAllWindows()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
