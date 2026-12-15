import json
w=json.load(open(r"D:\3d shorts\elevator\vo\vo_words_v2.json",encoding="utf-8"))
def at(word, n=1):
    k=0
    for x in w:
        if x["w"].lower().strip(".,?!").startswith(word.lower()):
            k+=1
            if k==n: return x["s"]
    raise KeyError(word)
cues={"jumping":at("Jumping"),"this":at("this"),"bonk":at("this")+0.40,"cable":at("cable"),"snapped":at("snapped"),
"two_half":at("two"),"bottom":at("bottom"),"m54":at("54"),"crash":at("crash"),"concrete":at("concrete"),
"bestjump":at("best"),"seven":at("seven"),"congrats":at("congrats"),"m47":at("47"),"worse":at("worse"),
"weightless":at("weightless"),"split":at("split"),"rocket":at("rock"),"ceiling":at("ceiling"),"too_late":at("Too"),
"over":at("over"),"floor":at("floor"),"works":at("works"),"lie":at("Lie"),"spread":at("spread"),"relax":at("relax"),
"elevators":at("Elevators"),"eight":at("eight"),"brakes":at("brakes"),"rails":at("rails"),"y1945":at("1945"),
"bomber":at("bomber"),"empire":at("Empire"),"operator":at("operator"),"rides":at("rides"),"snap":at("snap",2),
"she":at("She"),"f75":at("75"),"lives":at("lives"),"so_if":at("So"),"drops":at("drops"),"dont":at("don't"),"jump_end":at("jump",4),
"end":43.09}
json.dump(cues,open(r"D:\3d shorts\elevator\vo\cue_times_v2.json","w"),indent=1)
print(json.dumps(cues))
print("frames @30fps:", round(43.09*30))
