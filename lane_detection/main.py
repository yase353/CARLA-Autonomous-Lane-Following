import carla
import cv2
import numpy as np
import queue
import time

from lane_detector import process_frame   # YASEMİN'İN FONKSİYONU


# ===============================
# PID SINIFI (TUBA İÇİN)
# ===============================
class PID:
    def __init__(self, kp, ki, kd):
        self.kp = kp
        self.ki = ki
        self.kd = kd
        self.integral = 0
        self.prev_error = 0

    def calculate(self, error, dt=0.05):
        self.integral += error * dt
        derivative = (error - self.prev_error) / dt
        output = self.kp * error + self.ki * self.integral + self.kd * derivative
        self.prev_error = error
        return float(np.clip(output, -1, 1))   # Direksiyon [-1,1] arası olmalı


# ===============================
# CARLA'YA BAĞLAN
# ===============================
client = carla.Client("localhost", 2000)
client.set_timeout(2.0)

world = client.get_world()
blueprint_library = world.get_blueprint_library()


# ===============================
# ARAÇ SPAWN ETME
# ===============================
vehicle_bp = blueprint_library.filter("model3")[0]
spawn_point = world.get_map().get_spawn_points()[0]
vehicle = world.spawn_actor(vehicle_bp, spawn_point)


# ===============================
# KAMERA SENSÖRÜ EKLEME
# ===============================
camera_bp = blueprint_library.find("sensor.camera.rgb")
camera_bp.set_attribute("image_size_x", "640")
camera_bp.set_attribute("image_size_y", "480")

camera_transform = carla.Transform(carla.Location(x=1.5, z=2.4))
camera = world.spawn_actor(camera_bp, camera_transform, attach_to=vehicle)

image_queue = queue.Queue()
camera.listen(lambda image: image_queue.put(image))


# ===============================
# PID AYARLARI
# ===============================
pid = PID(kp=0.005, ki=0.0, kd=0.002)


# ===============================
# FRAME DÖNGÜSÜ (ANA LOOP)
# ===============================
def carla_image_to_opencv(image):
    array = np.frombuffer(image.raw_data, dtype=np.uint8)
    array = array.reshape((image.height, image.width, 4))
    frame_bgr = array[:, :, :3][:, :, ::-1]
    return frame_bgr


print("Sistem çalışıyor...")

try:
    while True:
        # 1) Kameradan görüntü al
        image = image_queue.get()
        frame = carla_image_to_opencv(image)

        # 2) Yasemin'in lane detection pipeline'ı
        error, processed = process_frame(frame)

        print("ERROR =", error)

        # 3) PID çıktısı
        steer = pid.calculate(error)
        print("STEER =", steer)

        # 4) Araca uygulama
        control = carla.VehicleControl()
        control.throttle = 0.35
        control.steer = steer
        vehicle.apply_control(control)

        # 5) Debug görüntüleri göster
        cv2.imshow("Processed", processed)
        cv2.waitKey(1)

except KeyboardInterrupt:
    print("Durduruluyor...")

finally:
    camera.stop()
    vehicle.destroy()
    cv2.destroyAllWindows()
