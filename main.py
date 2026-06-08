import carla
import numpy as np
import cv2
import time
import math

WIDTH, HEIGHT = 800, 600
look_ahead = 5.0
camera_img = None

def on_camera_input(image):
    global camera_img
    array = np.frombuffer(image.raw_data, dtype=np.uint8)
    array = array.reshape((HEIGHT, WIDTH, 4))
    camera_img = array[:, :, :3].copy()

def get_control(vehicle, world_map, last_error):
    transform = vehicle.get_transform()
    loc = transform.location
    current_yaw = math.radians(transform.rotation.yaw)

    wp = world_map.get_waypoint(loc, project_to_road=True)
    target = wp.next(look_ahead)[0]

    target_yaw = math.atan2(target.transform.location.y - loc.y,
                            target.transform.location.x - loc.x)

    error = target_yaw - current_yaw
    error = math.atan2(math.sin(error), math.cos(error)) 

    steer = 0.8 * error + 0.2 * (error - last_error)
    steer = float(np.clip(steer, -0.4, 0.4))
    
    throttle = float(np.clip(0.35 - abs(steer) * 0.25, 0.22, 0.35))
    
    return carla.VehicleControl(throttle=throttle, steer=steer), error

def main():
    client = carla.Client("localhost", 2000)
    client.set_timeout(5.0)
    world = client.get_world()
    m = world.get_map()
    blueprints = world.get_blueprint_library()

    v_bp = blueprints.filter("model3")[0]
    vehicle = world.spawn_actor(v_bp, m.get_spawn_points()[0])
    
    c_bp = blueprints.find("sensor.camera.rgb")
    c_bp.set_attribute("image_size_x", str(WIDTH))
    c_bp.set_attribute("image_size_y", str(HEIGHT))
    
    cam = world.spawn_actor(c_bp, carla.Transform(carla.Location(x=1.5, z=1.7)), attach_to=vehicle)
    cam.listen(on_camera_input)

    print(f">> Araç '{vehicle.type_id}' spawn edildi. Otonom sürüş başlıyor...")

    prev_error = 0.0
    try:
        while True:
            control, prev_error = get_control(vehicle, m, prev_error)
            vehicle.apply_control(control)

            if camera_img is not None:
                frame = camera_img.copy()
                
                cv2.line(frame, (WIDTH//2, HEIGHT), (WIDTH//2, int(HEIGHT*0.6)), (0,0,255), 2)
                status = f"Steer: {control.steer:.2f} | Thr: {control.throttle:.2f}"
                cv2.putText(frame, status, (20, 40), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255,255,255), 2)


                cv2.imshow("CARLA Lane Follower", frame)
                if cv2.waitKey(1) & 0xFF == ord('q'):
                    break

            time.sleep(0.05)

    except KeyboardInterrupt:
        print("\n>> Sürüş durduruldu.")
    finally:
        # Temizlik aşaması
        for actor in [cam, vehicle]:
            if actor: actor.destroy()
        cv2.destroyAllWindows()
        print(">> Objeler temizlendi.")

if __name__ == "__main__":
    main()
