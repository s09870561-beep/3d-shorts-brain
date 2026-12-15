# rebuild materials, sky and lights from look_l.py without touching geometry
SHIN_Y = float(E_.dot((V((0, -1, 0)) - (W_ - E_).normalized() * V((0, -1, 0)).dot((W_ - E_).normalized())).normalized())); HLmm = HL * 1000
skin_material(); fabric_material(); sock_material(); sky_world(); lights()
