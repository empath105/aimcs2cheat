import pymem
import win32api
import win32con
import math
import time

pm = pymem.Pymem("cs2.exe")
client_base = pymem.process.module_from_name(pm.process_handle, "client.dll").lpBaseOfDll

entity_base = client_base + 0x1BF7EA8
localplayer_base = client_base + 0x01BEAEB8

pitch_base = client_base + 0x1E38670
yaw_base = client_base + 0x1E38670 + 4

print(" Aimbot запущен!")
print(" X - Aimbot на ближайшего врага")
print(" F2 - Выход")

while True:
    if win32api.GetAsyncKeyState(win32con.VK_F2):
        print("Выход...")
        break

    try:
        lp = pm.read_ulonglong(localplayer_base)
        if not lp:
            continue

        lx = pm.read_float(lp + 0xF48)
        ly = pm.read_float(lp + 0xF48 + 4)
        lz = pm.read_float(lp + 0xF48 + 8)
        lc = pm.read_float(lp + 0x3E8)

        closest = None
        best_sq = float("inf")

        for i in range(24):
            try:
                ep = pm.read_ulonglong(entity_base + 0x10 * i)
                if not ep or ep == lp:
                    continue

                ec = pm.read_float(ep + 0x3E8)
                if ec == lc:
                    continue

                hp = pm.read_int(ep + 0x34C)
                if not (1 < hp < 101):
                    continue

                ex = pm.read_float(ep + 0xF48)
                ey = pm.read_float(ep + 0xF48 + 4)
                ez = pm.read_float(ep + 0xF48 + 8) + 1

                dx = ex - lx
                dy = ey - ly
                dz = ez - lz

                dist_sq = dx * dx + dy * dy + dz * dz

                if dist_sq < best_sq:
                    best_sq = dist_sq
                    closest = (dx, dy, dz)

            except Exception:
                continue

        if closest and win32api.GetAsyncKeyState(ord("X")):
            dx, dy, dz = closest
            yaw = math.degrees(math.atan2(dy, dx))
            horiz = math.hypot(dx, dy)
            pitch = -math.degrees(math.atan2(dz, horiz))

            current_pitch = pm.read_float(pitch_base)
            current_yaw = pm.read_float(yaw_base)

            smooth_pitch = current_pitch + (pitch - current_pitch) / 12
            smooth_yaw = current_yaw + (yaw - current_yaw) / 8

            pm.write_float(pitch_base, smooth_pitch)
            pm.write_float(yaw_base, smooth_yaw)



    except Exception as e:
        print(f"Ошибка: {e}")
        time.sleep(0.1)

    time.sleep(0.01)