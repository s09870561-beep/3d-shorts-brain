# camera moves: Iwo frames from the measured path (audio/cam_motion.json); the sky section is placed by hand
# (the camera rides a plane at 60 m/s there, so the screen-speed measure saturates)
CAMW = [((18, "air", .6, -15), dict(drift=.3)),                      # riding grenade A down
        ((51, "whip", .25, -10), dict(drift=-.4)),                    # whip to Jack
        ((114, "snap", .35), dict(low=-4, drift=.3)),                 # whip-dolly down the trench into the dive
        ((312, "air", 1.8, -17), dict(a=286, b=340)),                 # crane up over the blast: friends run
        ((371, "whip", .5, -11), dict(drift=.35, low=-5)),            # swoop down onto the hand
        ((423, "swish", .7, -15), dict(drift=-.2)),                   # slide to his face
        ((468, "air", 1.2, -15), dict()),                             # rise to the X-ray top view
        ((576, "snap", .5, -8), dict(low=-3, drift=.3)),              # whip up into the sky / cloud
        ((590, "air", .9, -14), dict(drift=-.3)),                     # out of the cloud onto the C-130
        ((612, "deep", .9, -14), dict()),                             # vertigo push over the door
        ((643, "whip", .35, -10), dict(drift=.3)),                    # the jump
        ((674, "snap", .4, -9), dict(low=-3, drift=-.3)),             # camera dives out after him
        ((704, "air", .9, -13), dict(drift=.3)),                      # swing to the side: the streamer and reserve
        ((773, "deep", 1.0, -14), dict(drift=-.2)),                   # crane down into the grass
        ((817, "whip", .3, -9), dict(drift=.2)),                      # whip up, cloud
        ((833, "snap", .35, -9), dict(low=-4, drift=-.2)),            # into the medal macro
        ((888, "swish", .4, -12), dict(drift=.2)),                    # pull back over the President's shoulder
        ((1032, "swish", .3, -13), dict()),                           # S12 move
        ((1056, "snap", .3, -8), dict(low=-3, drift=.2))]             # whip back to the trench = frame 1
rise(1049, 1062, -17, 2.2, 1474, 1.0)
