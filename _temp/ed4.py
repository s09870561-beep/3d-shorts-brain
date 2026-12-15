p='freefall/audio/mix_ff.py'; s=open(p,encoding='utf-8').read()
def R(o,n,c=1):
    global s; assert s.count(o)==c,(o,s.count(o)); s=s.replace(o,n)
# tame isolated spikes inside hits before the sum, so the limiter never has to pull 10 dB
R('h=np.abs(BUS["hit"]).max(1); hs=','''for k_,c_ in (("hit",db(-5.5)),("wh",db(-10)),("foley",db(-13)),("fx",db(-14))): BUS[k_]=np.tanh(BUS[k_]/c_)*c_
h=np.abs(BUS["hit"]).max(1); hs=''')
R('acth=act*(1-.75*gate)','''acth=act*(1-.75*gate)
fr_=1+np.arange(L)/SR*30; acth=np.where((fr_>920.5)&(fr_<942),act*1.45,acth); acth=np.where((fr_>667)&(fr_<690),act*1.25,acth); acth=uniform_filter1d(acth,int(.02*SR))     # the words "glass roof" and "fast enough" come through the debris''')
R('wh(2607,619,-15,.8,-.2,mx=.15); wh(2607,622,-14,.75,.2,mx=.12)','wh(2607,619.5,-19,.8,-.2,mx=.05); wh(2607,622,-16,.75,.2,mx=.08)')
R('lim(mix*g,db(-3.0))','lim(mix*g,db(-3.6))')
R('"max GR",round(-20*np.log10(gr.min()),1),"dB")','"max GR",round(-20*np.log10(gr.min()),1),"dB at frames",[int(1+i*.1*30) for i in np.argsort(gr[:L//4800*4800].reshape(-1,4800).min(1))[:10]],"share over 3 dB",round(float((gr<.708).mean()),3))')
open(p,'w',encoding='utf-8').write(s)
