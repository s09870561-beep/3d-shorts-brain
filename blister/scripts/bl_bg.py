"""v3 background (user, 2026-12-18): plain light-blue gradient like Zack D. Films, no sun glow, clouds or bokeh discs.
Only what the camera sees changes (the Is Camera Ray branch of the world); lighting and reflections keep the old sky.
Gradient runs in screen space (Window y). STOPS are linear-light colours, calibrated with _temp/bg_cal.py so the
finished PNG (AgX + compositor) shows TARGET (sRGB 0-255) at the centre column."""
import bpy
TARGET=[(0.,(176,222,243)),(.35,(184,227,246)),(.62,(160,212,236)),(1.,(100,187,214))]
STOPS=[(0.0, (0.53799, 0.89249, 1.09408)), (0.35, (0.61513, 0.98368, 1.18642)), (0.62, (0.40488, 0.73353, 0.92563)), (1.0, (0.16717, 0.53666, 0.71259))]   # bg_cal.py, foot world, 2026-12-18, max error 2.2/255
def _lin(c): c=c/255.;return c/12.92 if c<=.04045 else ((c+.055)/1.055)**2.4
def stops(): return STOPS or [(p,tuple(_lin(v) for v in c)) for p,c in TARGET]
def zack_bg(SC,S=None):
    nt=SC.world.node_tree;lp=next(n for n in nt.nodes if n.type=="LIGHT_PATH");m=next(l.to_node for l in lp.outputs["Is Camera Ray"].links if l.to_node.type=="MIX_SHADER")
    bg=m.inputs[2].links[0].from_node;old=[n for n in nt.nodes if n.get("zack")]
    for n in old: nt.nodes.remove(n)
    tc=nt.nodes.new("ShaderNodeTexCoord");sp=nt.nodes.new("ShaderNodeSeparateXYZ");cr=nt.nodes.new("ShaderNodeValToRGB");bk=nt.nodes.new("ShaderNodeBackground")
    for n in(tc,sp,cr,bk): n["zack"]=1
    nt.links.new(tc.outputs["Window"],sp.inputs[0]);nt.links.new(sp.outputs[1],cr.inputs[0]);nt.links.new(cr.outputs[0],bk.inputs["Color"]);bk.inputs["Strength"].default_value=1.
    S=S or stops();el=cr.color_ramp.elements;cr.color_ramp.interpolation="EASE"
    while len(el)<len(S): el.new(.5)
    for e,(p,c) in zip(el,S): e.position=p;e.color=(*c,1.)
    nt.links.new(bk.outputs[0],m.inputs[2]);return cr
