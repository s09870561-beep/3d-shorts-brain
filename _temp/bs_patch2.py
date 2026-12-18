p="bs_extra.py";s=open(p,encoding="utf8").read()
a="            set_bee(B[k],Q,hz+(270-hz)*tr"
assert s.count(a)==1
s=s.replace(a,"            if f>622: C=CAM2(f);R_=(Vector(C[3:6])-Vector(C[:3])).cross(Vector((0,0,1))).normalized();Q=Q-R_*24*ease_in(622,632,f,1.6)      # they veer out of the picture on the left instead of vanishing\n"+a)
open(p,"w",encoding="utf8",newline="").write(s)
