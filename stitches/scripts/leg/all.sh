#!/bin/bash
# full rebuild of the leg: geometry + rig, cloth + shoes, wound + look, stills
L="D:/3d shorts/stitches/leg.blend"
./run.sh s1_legs.py && ./run.sh s2_cloth.py "$L" && ./run.sh s3_dress.py "$L" && ./run.sh t_final.py "$L"; echo ALLDONE
