import cv2
import numpy as np
from lane_detector import process_frame

# 300x300 sahte bir görüntü oluştur (beyaz arka plan)
frame = np.full((300, 300, 3), 255, dtype=np.uint8)

# Görüntünün içine sol ve sağ şerit benzetmesi çiziyoruz
cv2.line(frame, (120, 300), (140, 150), (0, 0, 0), 4)  # Sol şerit
cv2.line(frame, (180, 300), (160, 150), (0, 0, 0), 4)  # Sağ şerit

# Pipeline'ı çalıştır
error, result = process_frame(frame)

print("ERROR =", error)

cv2.imshow("Frame", frame)
cv2.imshow("Result", result)
cv2.waitKey(0)
cv2.destroyAllWindows()
