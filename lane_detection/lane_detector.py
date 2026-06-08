import cv2
import numpy as np


def detect_edges(frame):
    # 1. Grayscale
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

    # 2. Gaussian Blur
    blur = cv2.GaussianBlur(gray, (5, 5), 0)

    # 3. Canny Edge Detection
    edges = cv2.Canny(blur, 50, 150)

    return edges


def region_of_interest(edges):
    height, width = edges.shape
    mask = np.zeros_like(edges)

    polygon = np.array([[
        (0, height),
        (width, height),
        (int(0.55 * width), int(0.6 * height)),
        (int(0.45 * width), int(0.6 * height))
    ]], np.int32)

    cv2.fillPoly(mask, polygon, 255)
    cropped_edges = cv2.bitwise_and(edges, mask)

    return cropped_edges


def detect_lines(cropped_edges):
    # Probabilistic Hough Transform
    lines = cv2.HoughLinesP(
        cropped_edges,
        rho=2,
        theta=np.pi / 180,
        threshold=50,
        minLineLength=50,
        maxLineGap=150
    )
    return lines

def separate_lines(lines, frame):
    left_lines = []
    right_lines = []
    height, width, _ = frame.shape
    midpoint = width // 2

    if lines is None:
        return left_lines, right_lines

    for line in lines:
        x1, y1, x2, y2 = line[0]

        # Slope (eğim) hesapla
        if x2 - x1 == 0:
            continue  # dik çizgileri atla

        slope = (y2 - y1) / (x2 - x1)

        # Sol şerit çizgileri (negatif eğimli)
        if slope < 0 and x1 < midpoint and x2 < midpoint:
            left_lines.append((x1, y1, x2, y2))

        # Sağ şerit çizgileri (pozitif eğimli)
        elif slope > 0 and x1 > midpoint and x2 > midpoint:
            right_lines.append((x1, y1, x2, y2))

    return left_lines, right_lines
def average_slope_intercept(lines):
    if len(lines) == 0:
        return None

    x_coords = []
    y_coords = []
    slopes = []

    for x1, y1, x2, y2 in lines:
        if x2 - x1 == 0:
            continue  # dik çizgi hatalarını engelle

        slope = (y2 - y1) / (x2 - x1)
        intercept = y1 - slope * x1

        slopes.append(slope)
        x_coords.extend([x1, x2])
        y_coords.extend([y1, y2])

    if len(slopes) == 0:
        return None

    avg_slope = np.mean(slopes)
    avg_intercept = np.mean(y_coords) - avg_slope * np.mean(x_coords)

    return avg_slope, avg_intercept
def make_line_points(y_min, y_max, slope, intercept):
    if slope is None:
        return None

    x1 = int((y_min - intercept) / slope)
    x2 = int((y_max - intercept) / slope)

    return (x1, y_min, x2, y_max)
def compute_lane_error(left_line, right_line, frame):
    height, width, _ = frame.shape

    if left_line is None or right_line is None:
        return 0  # Çizgi yoksa error 0 döndür

    # Sol çizginin alt noktası
    left_x1, left_y1, left_x2, left_y2 = left_line

    # Sağ çizginin alt noktası
    right_x1, right_y1, right_x2, right_y2 = right_line

    # Lane center
    lane_center = int((left_x2 + right_x2) / 2)

    # Car center
    car_center = width // 2

    # Error
    error = lane_center - car_center

    return error
def process_frame(frame):
    # 1. Kenarları bul
    edges = detect_edges(frame)

    # 2. ROI uygula
    cropped_edges = region_of_interest(edges)

    # 3. HoughLines ile çizgileri bul
    lines = detect_lines(cropped_edges)

    # 4. Sol ve sağ çizgileri ayır
    left_lines, right_lines = separate_lines(lines, frame)

    # 5. Sol çizgi ortalaması
    left_params = average_slope_intercept(left_lines)
    right_params = average_slope_intercept(right_lines)

    height, width, _ = frame.shape
    y_min = int(height * 0.6)
    y_max = height

    # 6. Sol çizgi noktaları
    left_line = None
    if left_params is not None:
        left_line = make_line_points(y_min, y_max, left_params[0], left_params[1])

    # 7. Sağ çizgi noktaları
    right_line = None
    if right_params is not None:
        right_line = make_line_points(y_min, y_max, right_params[0], right_params[1])

    # 8. Error hesapla
    error = compute_lane_error(left_line, right_line, frame)

    # 9. Görsel çizimler (debug için)
    result = frame.copy()
    if left_line is not None:
        cv2.line(result, (left_line[0], left_line[1]), (left_line[2], left_line[3]), (255, 0, 0), 4)
    if right_line is not None:
        cv2.line(result, (right_line[0], right_line[1]), (right_line[2], right_line[3]), (0, 255, 0), 4)

    # 10. Lane center çizgisi
    lane_center_x = int(width / 2 + error)
    cv2.line(result, (lane_center_x, height), (lane_center_x, height - 50), (0, 0, 255), 4)

    return error, result
