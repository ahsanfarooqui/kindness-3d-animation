import cairocffi as cairo, math, random, sys, subprocess, os
import numpy as np, cv2
from math import sin, cos, pi, hypot
W,H,FPS=1920,1080,30
G=880                      # ground line
FONT="Poppins"
# ---------- helpers
def hx(h,a=1.0):
    h=h.lstrip('#'); return tuple(int(h[i:i+2],16)/255 for i in (0,2,4))+(a,)
def col(c,h,a=1.0): c.set_source_rgba(*(hx(h,a) if isinstance(h,str) else h))
def cl(u): return 0. if u<0 else 1. if u>1 else u
def ss(t,a,b): u=cl((t-a)/(b-a)); return u*u*(3-2*u)
def lerp(a,b,u): return a+(b-a)*u
def back(t,a,b):
    u=cl((t-a)/(b-a)); k=1.7; u-=1; return 1+(k+1)*u**3+k*u*u
def trap(u,r=.14):
    u=cl(u); v=1/(1-r)
    if u<r: return v*u*u/(2*r)
    if u>1-r: return 1-v*(1-u)**2/(2*r)
    return v*(u-r/2)
def move(t,keys):
    x=keys[0][1]
    for (t0,x0),(t1,x1) in zip(keys,keys[1:]):
        if t>=t0: x=x0+(x1-x0)*trap((t-t0)/(t1-t0),min(.3,.35/(t1-t0)))
    return x
def ell(c,x,y,rx,ry):
    c.save(); c.translate(x,y); c.scale(rx,ry); c.new_sub_path(); c.arc(0,0,1,0,2*pi); c.restore()
def rr(c,x,y,w,h,r):
    c.new_sub_path(); c.arc(x+w-r,y+r,r,-pi/2,0); c.arc(x+w-r,y+h-r,r,0,pi/2); c.arc(x+r,y+h-r,r,pi/2,pi); c.arc(x+r,y+r,r,pi,1.5*pi); c.close_path()
def fill(c,h,a=1.0): col(c,h,a); c.fill()
def line(c,pts,w,h,a=1.0):
    c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND); c.set_line_width(w)
    c.move_to(*pts[0]); [c.line_to(*p) for p in pts[1:]]; col(c,h,a); c.stroke()
def heart(c,x,y,r,rot=0):
    c.save(); c.translate(x,y); c.rotate(rot); c.scale(r,r)
    c.move_to(0,.95); c.curve_to(-1.5,-.1,-.95,-1.15,0,-.45); c.curve_to(.95,-1.15,1.5,-.1,0,.95); c.close_path(); c.restore()
def glow(c,x,y,r,h,a):
    if a<=0: return
    g=cairo.RadialGradient(x,y,0,x,y,r); R=hx(h)
    for o,k in ((0,1),(.25,.5),(.55,.16),(1,0)): g.add_color_stop_rgba(o,*R[:3],a*k)
    c.save(); c.set_operator(cairo.OPERATOR_ADD); c.set_source(g); c.rectangle(x-r,y-r,2*r,2*r); c.fill(); c.restore()
BR=[0]
def spark(c,x,y,t,a=1.,r=17):
    p=1+.12*sin(t*5+x*.01)
    if BR[0]:
        g=cairo.RadialGradient(x,y,0,x,y,95*p*r/17)
        for o,k in ((0,.95),(.35,.55),(1,0)): g.add_color_stop_rgba(o,1,.80,.25,k*a)
        c.set_source(g); ell(c,x,y,95*p*r/17,95*p*r/17); c.fill(); heart(c,x,y,r*p*1.22,.12*sin(t*2.3)); fill(c,'#f28a1c',a)
    else: glow(c,x,y,110*p*r/17,'#ffb63d',.62*a)
    heart(c,x,y,r*p,.12*sin(t*2.3)); fill(c,'#ffd04a' if BR[0] else '#ffe08a',a)
    heart(c,x-r*.1,y-r*.12,r*.5*p); fill(c,'#fffbe6',a)
def shadow(c,x,s=1,a=.2,w=78): ell(c,x,G+6,w*s,13*s); fill(c,'#1c2340',a)
def text(c,s,x,y,size,h,a=1,bold=True):
    c.select_font_face(FONT,cairo.FONT_SLANT_NORMAL,cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL); c.set_font_size(size)
    e=c.text_extents(s); c.move_to(x-e[2]/2-e[0],y); col(c,h,a); c.show_text(s)
# ---------- cast
HERO=dict(skin='#c98a5e',hair='#2b2130',ht='hero',top='#1f8a8c',top2='#187173',pants='#33416b',shoe='#f2efe6',arm=1)
GRAN=dict(skin='#e2b08c',hair='#e9e6ee',ht='gran',top='#a8527e',top2='#8c4069',pants='#6d5a86',shoe='#5b3b4a',skirt=('#6b5b95',118))
GIRL=dict(skin='#b97a50',hair='#46291f',ht='girl',top='#f2705d',top2='#d95b4a',pants='#b97a50',shoe='#ffffff',skirt=('#f2705d',62))
MAN =dict(skin='#d19a72',hair='#8d8a90',ht='man',top='#6f7f5c',top2='#5c6b4c',pants='#5a4c46',shoe='#3b312f')
def ik(ax,ay,bx,by,l,bend):
    dx,dy=bx-ax,by-ay; d=hypot(dx,dy) or 1e-6
    if d>2*l*.995: k=2*l*.995/d; dx*=k;dy*=k; d=2*l*.995
    h=math.sqrt(max(0,l*l-d*d/4)); return (ax+dx/2+bend*h*dy/d, ay+dy/2-bend*h*dx/d),(ax+dx,ay+dy)
def shoulder(hip,lean): return (sin(lean)*112, -hip-cos(lean)*112)
def idle(hip): return 13*cl((hip-100)/46)
def hand_w(x,s,f,hip,lean,d):
    hip+=idle(hip)
    a,b=shoulder(hip,lean); return x+f*s*(a+d[0]), G+s*(b+d[1])
def gait(p,st):
    p%=1
    if p<.6: return st*(.5-p/.6),0
    q=(p-.6)/.4; q=q*q*(3-2*q); return st*(q-.5),sin(pi*q)*24
def person(c,x,s,f,L,t,amp=0,stride=112,lean=0,hip=146,feet=None,near=None,far=None,head=0,look=(0,0),mouth='smile',brow=0,
           nitem=None,fitem=None,backu=False,scarf=0,medal=0,y=G,closed=False,tear=0,bagpack=False,wet=0):
    sh=shadow(c,x,s,.2 if y>G-5 else .1)
    c.save(); c.translate(x,y); c.scale(s*f,s)
    ph=f*x/(stride/.6*s)
    if feet is None:
        a,la=gait(ph,stride); b,lb=gait(ph+.5,stride)
        feet=[(lerp(13,a,amp),la*amp),(lerp(-13,b,amp),lb*amp)]
        hip-=5*amp*abs(cos(2*pi*ph)); lean+=.05*amp
    hip+=idle(hip)*(1-amp)
    breathe=sin(t*2.2+x*.01)*1.2
    sx,sy=shoulder(hip,lean); sy+=breathe
    sw=sin(2*pi*ph)*.62*amp
    def hand(g,ang):
        d=(sin(ang)*112+4,cos(ang)*108)
        if g: w=g[2] if len(g)>2 else 1; d=(lerp(d[0],g[0],w),lerp(d[1],g[1],w))
        return d
    def arm(off,d,colr,item,down=1):
        ax,ay=sx+off,sy+12; el,hd=ik(ax,ay,ax+d[0],ay+d[1],60,-1 if d[1]>-40 else -1)
        if item: item(c,*hd)
        line(c,[(ax,ay),el,hd],27,colr); ell(c,hd[0]+(hd[0]-el[0])*.1,hd[1]+(hd[1]-el[1])*.1,13.5,13.5); fill(c,L['skin'])
    def leg(off,ft,colr):
        kn,an=ik(off,-hip+4,ft[0]+off*.4,-ft[1]-15,72,1)
        line(c,[(off,-hip+4),kn,an],25 if 'skirt' in L else 32,colr)
        c.save(); c.translate(*an); c.rotate(ft[1]*.012); rr(c,-15,-6,46,21,9); fill(c,L['shoe']); c.restore()
    if backu:
        c.save(); c.translate(sx-20,sy+20); c.rotate(-.55); umbrella(c,0,-55,pi,0,.72); c.restore()
    arm(12,hand(far,sw),L['top2'],fitem)
    dk=tuple(v*.82 for v in hx(L['pants'])[:3])+(1,)
    leg(7,feet[1],dk); leg(-5,feet[0],L['pants'])
    # torso
    if 'skirt' in L:
        k,ln=L['skirt']; m=(feet[0][0]+feet[1][0])/2*.4
        c.move_to(-30,-hip-14); c.line_to(32,-hip-14); c.curve_to(38,-hip+20,52+m,-hip+ln-20,54+m,-hip+ln); c.curve_to(20+m,-hip+ln+9,-20+m,-hip+ln+9,-50+m,-hip+ln); c.curve_to(-48+m,-hip+ln-20,-34,-hip+20,-30,-hip-14); fill(c,k)
    c.move_to(-32,-hip+12); c.curve_to(-38,-hip-40,sx-44,sy+40,sx-34,sy+8); c.curve_to(sx-26,sy-10,sx+26,sy-10,sx+34,sy+8)
    c.curve_to(sx+42,sy+40,38,-hip-40,34,-hip+12); c.curve_to(12,-hip+20,-12,-hip+20,-32,-hip+12); fill(c,L['top'])
    if L['ht']=='hero':
        line(c,[(sx+13,sy+6),(12,-hip+10)],3,L['top2']);
    if L['ht']=='man':
        for q in (.25,.5,.75): ell(c,lerp(sx,0,q)+14,lerp(sy,-hip,q),4,4); fill(c,'#3f4a34')
    # head
    c.save(); c.translate(sx+4,sy-2); c.rotate(lean*.5+head); rr(c,-14,-22,28,34,12); fill(c,tuple(v*.88 for v in hx(L['skin'])[:3])+(1,))
    c.translate(3,-58); hd=L['ht']; hr=L['hair']
    if hd=='girl':
        ell(c,-6,8,60,54); fill(c,hr)
        for q in(-1,1): ell(c,-10+q*58,20+3*sin(t*5+q)*(.4+amp),19,32); fill(c,hr); ell(c,-9+q*52,-6,9,9); fill(c,'#ffd166')
    if hd=='gran': ell(c,-40,-44,25,24); fill(c,hr)
    ell(c,0,0,51,53); fill(c,L['skin'])
    if hd=='man':
        c.move_to(-50,2); c.curve_to(-54,46,-24,78,14,72); c.curve_to(46,66,56,32,50,8); c.curve_to(40,26,34,22,20,19); c.curve_to(-4,16,-22,24,-32,2); c.close_path(); fill(c,hr)
    ell(c,-31,6,10,13); fill(c,tuple(v*.9 for v in hx(L['skin'])[:3])+(1,))
    if hd=='man':
        c.move_to(-54,-10); c.curve_to(-58,-74,52,-78,54,-12); c.close_path(); fill(c,'#b5523f'); rr(c,-59,-24,117,20,10); fill(c,'#cf6a52'); ell(c,-4,-66,12,12); fill(c,'#cf6a52')
    else:
        c.move_to(-54,14); c.curve_to(-64,-74,52,-82,53,-10); c.curve_to(42,-20,30,-30,18,-34)
        c.curve_to(2,-20,-18,-16,-28,-14); c.curve_to(-32,-4,-34,4,-36,12); c.close_path(); fill(c,hr)
        if hd=='hero': c.move_to(-10,-50); c.curve_to(6,-78,40,-76,50,-52); c.curve_to(34,-56,26,-50,24,-36); c.close_path(); fill(c,hr)
    lx,ly=look[0]*6,look[1]*6
    ex=(8+lx,36+lx*.7); ey=-2+ly
    bl=((t+x*.0013)%3.3)<.12
    for e in ex:
        if closed or bl:
            c.set_line_width(4); c.arc(e,ey-2,7,.15*pi,.85*pi); col(c,'#2a1d2b'); c.stroke()
        else: ell(c,e,ey,5.2,7.2); fill(c,'#2a1d2b'); ell(c,e+1.8,ey-2.6,1.8,2); fill(c,'#ffffff')
        d=1 if e==ex[0] else -1
        line(c,[(e-8,ey-16-brow*3*(-d)),(e+8,ey-16+brow*3*(-d))],4,hr if hd!='gran' else '#bdb6c4')
    if hd=='gran':
        c.set_line_width(3)
        for e in ex: c.new_sub_path(); c.arc(e,ey,14,0,2*pi); col(c,'#6b4a5c'); c.stroke()
    for e in(-4,46): ell(c,e+lx*.5,15,9,6); fill(c,'#f0695a',.30)
    mx,my=23+lx*.8,21+ly*.5
    c.set_line_width(4); c.set_line_cap(cairo.LINE_CAP_ROUND); M='#6b2b33'
    if mouth=='smile': c.new_sub_path(); c.arc(mx,my-5,12,.15*pi,.85*pi); col(c,M); c.stroke()
    elif mouth=='sad': c.new_sub_path(); c.arc(mx,my+11,10,1.2*pi,1.8*pi); col(c,M); c.stroke()
    elif mouth=='o': ell(c,mx,my+3,6,8); fill(c,M)
    elif mouth=='flat': line(c,[(mx-7,my+2),(mx+7,my+2)],4,M)
    else:
        c.move_to(mx-15,my-4); c.curve_to(mx-12,my+20,mx+12,my+20,mx+15,my-4); c.close_path(); fill(c,M)
        ell(c,mx,my+9,6,3.6); fill(c,'#ee7c78')
    if tear:
        q=(t*.9)%1; ell(c,ex[0]-2,8+q*26,4,6); fill(c,'#8fd8ff',tear*(1-q)); q=(t*.9+.5)%1; ell(c,ex[1]+3,8+q*26,4,6); fill(c,'#8fd8ff',tear*(1-q))
    if wet:
        for i in range(3):
            q=(t*.8+i*.37)%1; ell(c,-38+i*34,-20+q*50,3,5); fill(c,'#bfe6ff',wet*(1-q))
    c.restore()
    if scarf>0:
        c.save(); c.translate(sx+4,sy-6); c.scale(1,scarf); rr(c,-37,-12,76,27,13); fill(c,'#e4572e'); rr(c,8,4,24,66+3*sin(t*3),8); fill(c,'#cc4722'); line(c,[(11,56),(29,56)],4,'#ffd166'); c.restore()
    if medal>0:
        mxx,myy=sx+10,sy+58
        line(c,[(sx-16,sy-2),(mxx,myy),(sx+30,sy-2)],7,'#d6336c',medal); ell(c,mxx,myy+12,24*medal,24*medal); fill(c,'#f2a900'); ell(c,mxx,myy+12,18*medal,18*medal); fill(c,'#ffd75e'); heart(c,mxx,myy+12,9*medal); fill(c,'#e0415f')
    arm(-14,hand(near,-sw),L['top'],nitem)
    c.restore()
def umbrella(c,x,y,ang,op,s=1.):
    """hand at x,y; shaft up at ang 0"""
    c.save(); c.translate(x,y); c.rotate(ang); c.scale(s,s)
    line(c,[(0,26),(0,-206)],6,'#6b4a35'); c.set_line_width(8); c.new_sub_path(); c.arc(11,26,11,0,pi); col(c,'#6b4a35'); c.stroke()
    w=lerp(17,150,op); h=lerp(150,88,op); yb=lerp(-48,-108,op); yt=yb-h
    n=4
    c.move_to(-w,yb); c.curve_to(-w*.95,yb-h*.75,-w*.4,yt,0,yt); c.curve_to(w*.4,yt,w*.95,yb-h*.75,w,yb)
    for i in range(n): a=w-2*w*i/n; b=w-2*w*(i+1)/n; c.curve_to(a-(a-b)*.25,yb-15*op,b+(a-b)*.25,yb-15*op,b,yb)
    c.close_path(); fill(c,'#ffc52e')
    c.move_to(-w*.5,yb); c.curve_to(-w*.45,yb-h*.6,-w*.2,yt,0,yt); c.curve_to(w*.2,yt,w*.45,yb-h*.6,w*.5,yb); c.curve_to(w*.35,yb-15*op,w*.15,yb-15*op,0,yb); c.curve_to(-w*.15,yb-15*op,-w*.35,yb-15*op,-w*.5,yb); fill(c,'#f5a51c')
    c.restore()
def bag(c,x,y,k=0):
    line(c,[(x-14,y+34),(x-10,y),(x+10,y),(x+14,y+34)],5,'#8a5a33')
    for dx,r,h in((-14,13,'#ff8b3d'),(8,15,'#e4572e'),(22,10,'#ffb347')): ell(c,x+dx,y+34,r,r); fill(c,h)
    line(c,[(x-24,y+34),(x-32,y+8)],8,'#5fa35a')
    c.move_to(x-34,y+36); c.line_to(x+34,y+36); c.line_to(x+29,y+104); c.line_to(x-29,y+104); c.close_path(); fill(c,'#d9a066'); c.rectangle(x-31,y+54,62,8); fill(c,'#c68a50')
def cat(c,x,y,s=1,f=1,mode='sit',t=0,rot=0):
    c.save(); c.translate(x,y); c.rotate(rot); c.scale(s*f,s); O='#f08a3c'; D='#d06d25'
    if mode=='sit':
        c.set_line_width(11); c.set_line_cap(cairo.LINE_CAP_ROUND); c.move_to(-22,-10); c.curve_to(-60,-4,-56,-44+8*sin(t*3),-42,-50+8*sin(t*3)); col(c,D); c.stroke()
        ell(c,-4,-28,26,31); fill(c,O); ell(c,6,-22,12,20); fill(c,'#ffe6cc'); rr(c,-6,-10,30,11,5); fill(c,O); h=(8,-68)
    else:
        c.set_line_width(11); c.set_line_cap(cairo.LINE_CAP_ROUND); c.move_to(-34,-28); c.curve_to(-60,-40,-66,-60,-78,-56); col(c,D); c.stroke()
        for p in((-26,-10,-46,6),(26,-12,48,2),(14,-10,30,8),(-14,-10,-30,10)): line(c,[p[:2],p[2:]],11,D)
        ell(c,0,-24,42,20); fill(c,O); h=(42,-42)
    c.translate(*h);
    for q in(-1,1): c.move_to(q*24,-6); c.line_to(q*22,-34); c.line_to(q*4,-20); c.close_path(); fill(c,O)
    ell(c,0,0,27,23); fill(c,O); ell(c,3,8,13,9); fill(c,'#ffe6cc')
    for e in(-7,13): ell(c,e,-2,3.6,5); fill(c,'#2a1d2b')
    ell(c,3,5,3.5,2.6); fill(c,'#c24a4a'); [line(c,[(q*14,-20),(q*8,-13)],4,D) for q in(-.4,.4)]
    c.restore()
def dog(c,x,y,s=1,f=1,t=0,wag=1,sad=0):
    c.save(); c.translate(x,y); c.scale(s*f,s); B='#9c6b43'; D='#6f4527'
    c.save(); c.translate(-30,-22); c.rotate(-.6+.5*wag*sin(t*16)); line(c,[(0,0),(-26,-16)],11,B); c.restore()
    ell(c,-6,-28,31,30); fill(c,B); ell(c,8,-24,14,21); fill(c,'#f3dfc4'); rr(c,-2,-11,14,13,6); fill(c,B); rr(c,14,-11,14,13,6); fill(c,B)
    c.translate(12,-68); c.rotate(.14*sad+.06*wag*sin(t*8)); ell(c,0,0,29,26); fill(c,B); ell(c,15,8,18,13); fill(c,'#f3dfc4'); ell(c,27,3,6,5); fill(c,'#2a1d2b')
    for e in(2,18): ell(c,e,-6,3.8,5); fill(c,'#2a1d2b')
    c.save(); c.translate(-18,-14); c.rotate(.2+.1*wag*sin(t*8)); ell(c,-3,16,11,22); fill(c,D); c.restore()
    if not sad: ell(c,17,20,5,8); fill(c,'#ee7c78')
    c.restore()
# ---------- scenery
def tree(c,x,y,s,a,b,tr='#7a5240'):
    c.save(); c.translate(x,y); c.scale(s,s); c.move_to(-15,4); c.line_to(-9,-150); c.line_to(9,-150); c.line_to(15,4); fill(c,tr)
    for dx,dy,r in((-55,-170,62),(55,-175,64),(0,-235,76),(0,-160,60)): ell(c,dx,dy,r,r); fill(c,a)
    for dx,dy,r in((-28,-250,34),(38,-200,30),(-62,-186,26)): ell(c,dx,dy,r,r); fill(c,b)
    c.restore()
def house(c,x,y,w,h,wall,roof,door,win,trim='#fff6e6',lit=0,dpos=.25):
    c.rectangle(x,y-h,w,h); fill(c,wall); c.rectangle(x+w*.72,y-h-105,34,70); fill(c,roof)
    c.move_to(x-26,y-h+6); c.line_to(x+w*.5,y-h-115); c.line_to(x+w+26,y-h+6); c.close_path(); fill(c,roof)
    dx=x+w*dpos-42; rr(c,dx-8,y-178,100,190,40); fill(c,trim); rr(c,dx,y-170,84,182,34); fill(c,door); ell(c,dx+68,y-82,5,5); fill(c,'#ffd166')
    c.rectangle(dx-22,y-8,128,10); fill(c,trim)
    for wx,wy in((x+w*.68,y-165),(x+w*.68,y-h+45),(x+w*.22,y-h+45)):
        if wy>y-150 or (wy<y-190 or wx>dx+120):
            rr(c,wx-41,wy-7,82,94,8); fill(c,trim); rr(c,wx-34,wy,68,80,4); fill(c,win); line(c,[(wx,wy),(wx,wy+80)],5,trim); line(c,[(wx-34,wy+40),(wx+34,wy+40)],5,trim)
            rr(c,wx-46,wy+84,92,16,5); fill(c,roof)
            for i in range(5): ell(c,wx-34+i*17,wy+82,9,9); fill(c,['#ff7a6b','#ffd166','#7cc47f'][i%3])
def lamp(c,x,y):
    line(c,[(x,y),(x,y-430)],11,'#39405f'); rr(c,x-26,y-12,52,16,6); fill(c,'#39405f'); c.move_to(x-22,y-436); c.line_to(x+22,y-436); c.line_to(x+30,y-500); c.line_to(x-30,y-500); c.close_path(); fill(c,'#ffe9a8'); c.move_to(x-40,y-498); c.line_to(x,y-528); c.line_to(x+40,y-498); c.close_path(); fill(c,'#39405f')
def cloud(c,x,y,s,h='#ffffff',a=.9):
    for dx,dy,r in((-70,0,38),(-25,-22,52),(35,-12,46),(80,6,32)): ell(c,x+dx*s,y+dy*s,r*s,r*s)
    rr(c,x-108*s,y,220*s,38*s,19*s); fill(c,h,a)
def surf(w): s=cairo.ImageSurface(cairo.FORMAT_ARGB32,w,H); return s,cairo.Context(s)
def sky(stops):
    s,c=surf(W); g=cairo.LinearGradient(0,0,0,G)
    for o,h in stops: g.add_color_stop_rgba(o,*hx(h))
    c.set_source(g); c.paint(); return s,c
def hills(c,w,base,am,h,seed,wl=620):
    c.move_to(0,H);
    for x in range(0,w+20,16): c.line_to(x,base-am*(.6*sin(x/wl*2*pi/1.6+seed)+.4*sin(x/wl*2*pi*.9+seed*2.3)))
    c.line_to(w,H); c.close_path(); fill(c,h)
def street(c,w,kerb='#e9d8c4',road='#8b8fa8',pave='#d9c3ae'):
    c.rectangle(0,G-22,w,H); fill(c,pave);
    for x in range(0,w,120): line(c,[(x,G-20),(x-46,G+58)],3,kerb,.6)
    c.rectangle(0,G+58,w,16); fill(c,kerb); c.rectangle(0,G+74,w,H); fill(c,road)
    for x in range(40,w,260): rr(c,x,G+132,120,12,6); fill(c,kerb,.7)
def grass(c,w,a,b,path,seed=1):
    c.rectangle(0,G-40,w,H); fill(c,a); c.rectangle(0,G-14,w,64); fill(c,path); c.rectangle(0,G+50,w,H); fill(c,b)
    r=random.Random(seed)
    for i in range(int(w/14)):
        x=r.random()*w; y=G+75+r.random()*120; line(c,[(x-6,y-14),(x,y),(x+5,y-16)],3,a,.8)
    for i in range(int(w/75)):
        x=r.random()*w; y=G+80+r.random()*100
        for k in range(5): ell(c,x+7*cos(k*1.257),y+7*sin(k*1.257),5,5)
        fill(c,r.choice(['#ffffff','#ffd6e0','#ffe08a'])); ell(c,x,y,4,4); fill(c,'#f2a900')
_c={}
def cached(k,fn):
    if k not in _c: _c[k]=fn()
    return _c[k]
def put(c,s,x): c.set_source_surface(s,x,0); c.paint()
def bg_morning():
    s,c=sky([(0,'#8ed3e6'),(.55,'#cfeadf'),(1,'#ffe3b8')]); ell(c,1500,300,250,250); fill(c,'#fff3c4',.35); ell(c,1500,300,160,160); fill(c,'#fff3c4',.5); ell(c,1500,300,95,95); fill(c,'#fff6d6')
    f,d=surf(2500); hills(d,2500,640,70,'#a9d8c0',1); hills(d,2500,740,60,'#86c5a4',2.4)
    for i in range(9): tree(d,120+i*290,800-(i%3)*22,.5,'#6db592','#86c9a6')
    n,e=surf(3300)
    e.rectangle(0,G-60,3300,60); fill(e,'#7fbf8a')
    P=[('#f7c8a0','#c65d4b','#2f7f86'),('#f3e3b3','#4a7c8c','#c65d4b'),('#b9dcd2','#b5523f','#8a5a9c'),('#f2b5a7','#5a5f8f','#3f8f6a'),('#fbe0a6','#c65d4b','#3c6ea0')]
    xs=[60,620,1180];
    for i,x in enumerate(xs): house(e,x,G-20,350,330+40*(i%2),*P[i],'#bfe7f2')
    house(e,2080,G-20,380,360,'#e8c3dc','#7a4a78','#e4572e','#bfe7f2'); house(e,2720,G-20,350,340,*P[4],'#bfe7f2')
    for x,q in((520,1.15),(1080,1.0),(1660,1.2),(1900,.9),(2590,1.1)): tree(e,x,G-20,q,'#4f9f78','#72bb8c')
    street(e,3300); return s,f,n
def bg_park():
    s,c=sky([(0,'#64bfe0'),(.6,'#bfe6ea'),(1,'#f4f1cf')]);
    f,d=surf(2200); hills(d,2200,660,60,'#a4d79f',3); hills(d,2200,760,50,'#7fc489',.6)
    for i in range(8): tree(d,40+i*300,820-(i%2)*18,.62,'#5fae77','#80c58c')
    n,e=surf(W); grass(e,W,'#79c06a','#5fae5c','#ecd9ad',4)
    # big tree w/ branch
    e.move_to(330,G-6); e.curve_to(420,G-90,410,500,400,330); e.line_to(520,300); e.curve_to(515,420,520,G-120,600,G-6); e.close_path(); fill(e,'#7a5240')
    e.move_to(480,380); e.curve_to(640,330,780,292,985,284); e.line_to(985,302); e.curve_to(800,322,660,372,505,455); e.close_path(); fill(e,'#7a5240')
    for dx,dy,r in((250,230,170),(430,130,200),(620,170,150),(150,90,170),(330,300,120),(700,70,130)): ell(e,dx,dy,r,r); fill(e,'#3f9464')
    for dx,dy,r in((300,130,90),(520,90,80),(180,250,60),(640,130,60),(420,250,50)): ell(e,dx,dy,r,r); fill(e,'#5fb27a')
    for dx,dy in((930,272),(860,296)): ell(e,dx,dy,24,14); fill(e,'#5fb27a')
    return s,f,n
def bg_rain():
    s,c=sky([(0,'#5d7088'),(.6,'#8fa0ad'),(1,'#b9bfc0')]);
    f,d=surf(2300)
    r=random.Random(5); x=0
    while x<2300:
        w=r.randint(120,220); h=r.randint(260,460); d.rectangle(x,G-h,w,h); fill(d,r.choice(['#7b8da0','#71839a','#8595a5']))
        for yy in range(G-h+30,G-80,62):
            for xx in range(int(x)+22,int(x)+w-30,46): d.rectangle(xx,yy,20,30); fill(d,'#ffe3a0' if r.random()<.18 else '#95a6b5')
        x+=w+4
    n,e=surf(2400)
    e.rectangle(700,G-520,1000,510); fill(e,'#a8705d')
    r=random.Random(2)
    for yy in range(G-515,G-30,30):
        for xx in range(700,1620,64):
            if r.random()<.2: rr(e,xx+(yy//30%2)*30,yy,50,20,4); fill(e,'#94604f')
    e.rectangle(690,G-540,1020,28); fill(e,'#6f4a42')
    for xx in(790,1440):
        rr(e,xx,G-400,190,210,8); fill(e,'#5b3f3a'); rr(e,xx+10,G-390,170,190,4); fill(e,'#6f8597'); line(e,[(xx+95,G-390),(xx+95,G-200)],7,'#5b3f3a')
        for i in range(5): e.rectangle(xx-15+i*44,G-425,44,40); fill(e,'#7aa39f' if i%2 else '#e8e2d4')
    house(e,130,G-20,400,360,'#9fb0b0','#5a5f7a','#7c5a6c','#ffe3a0'); house(e,1830,G-20,400,380,'#b3a7ae','#6c5266','#4f7280','#ffe3a0')
    lamp(e,620,G-14); street(e,2400,'#b3aeb0','#596179','#9b9aa2')
    for x,w in((420,90),(900,130),(1500,110),(1900,100)): ell(e,x,G+30,w,11); fill(e,'#c5d3de',.55)
    return s,f,n
def bg_night():
    s,c=sky([(0,'#1b2147'),(.6,'#34406f'),(1,'#5a5f8f')])
    f,d=surf(2100); hills(d,2100,680,50,'#2f3a66',3)
    for i in range(9): tree(d,20+i*260,830,.75,'#2a3a5e','#34486c','#26304e')
    n,e=surf(W); grass(e,W,'#35506a','#2b4460','#6a7193',9)
    lamp(e,1330,G-10); tree(e,210,G-20,1.5,'#27485a','#33596a','#33304e'); tree(e,1720,G-20,1.35,'#27485a','#33596a','#33304e')
    return s,f,n
def bench(c,x):
    for q in(-150,150): line(c,[(x+q,G),(x+q,G-92)],12,'#2c3352'); line(c,[(x+q-6,G-92),(x+q-14,G-190)],10,'#2c3352')
    for yy in(-190,-155): rr(c,x-190,G+yy,380,24,8); fill(c,'#b47a4e')
    rr(c,x-196,G-100,392,22,8); fill(c,'#c98d5d')
def bg_party():
    s,c=sky([(0,'#231d55'),(.5,'#5b3a80'),(.85,'#d9748a'),(1,'#ffb88a')]); r=random.Random(3)
    for i in range(150):
        X_,Y_=r.random()*W,r.random()*480
        if 560<X_<1360 and 170<Y_<380: continue
        ell(c,X_,Y_,*(2*[r.choice([1.4,2,2.8])])); fill(c,'#fff6dc',.35+.6*r.random())
    f,d=surf(2100); hills(d,2100,700,50,'#5a4478',3); hills(d,2100,780,40,'#4a3c6c',1)
    for i in range(9): tree(d,20+i*260,840,.7,'#453a68','#574a7e','#3b2f58')
    n,e=surf(W); grass(e,W,'#5b8a6a','#497a60','#e2b98f',12)
    for x in(70,1850): line(e,[(x,G-10),(x,130)],16,'#4a3550'); ell(e,x,122,16,16); fill(e,'#ffd166')
    return s,f,n
# ---------- weather, bits
R=random.Random(11); DROPS=[(R.random()*2300,R.random()*H,.75+R.random()*.6) for _ in range(330)]
def rain(c,t,a,block=None):
    if a<=0: return
    c.set_line_width(2.6); c.set_line_cap(cairo.LINE_CAP_ROUND)
    for i,(x,y,v) in enumerate(DROPS):
        if i>len(DROPS)*a: break
        yy=(y+t*1500*v)%(H+60)-40; xx=(x-yy*.12)
        if block:
            hit=False
            for bx,by,bw in block:
                if abs(xx-bx)<bw and yy>by: hit=True
            if hit: continue
        c.move_to(xx,yy); c.line_to(xx-4.5*v,yy+38*v)
    col(c,'#dcecf7',.5); c.stroke()
    for i in range(int(34*a)):
        q=(t*2.2+i*.61)%1; k=int(t*2.2+i*.61); x=(i*397+k*733)%W; y=G+5+(i*53+k*31)%170
        c.set_line_width(2.4); ell(c,x,y,4+20*q,1.5+6*q); col(c,'#e6f2fa',.55*(1-q)); c.stroke()
CF=[(R.uniform(-1,1),R.uniform(.55,1),R.choice(['#ff6b5e','#ffd166','#4ecdc4','#ff9ecb','#8ce08a','#ffffff']),R.uniform(4,9),R.random()*6,R.uniform(9,16)) for _ in range(230)]
def confetti(c,t,x0,y0):
    if t<=0: return
    for i,(vx,vy,h,w,p,sz) in enumerate(CF):
        d=(1-math.exp(-2.1*t))/2.1; x=x0+vx*1900*d+26*sin(t*3+p); y=y0-vy*1750*d+ (t-d)*215
        if y>G+150: continue
        c.save(); c.translate(x,y); c.rotate(p+t*w*.5); c.scale(1,abs(cos(t*w+p))*.9+.1); c.rectangle(-sz/2,-sz/3,sz,sz*.66); fill(c,h); c.restore()
def mult(c,h):
    c.save(); c.set_operator(cairo.OPERATOR_MULTIPLY); col(c,h); c.paint(); c.restore()
def orbit(c,n,x,y,t,a=1,fr=0):
    for i in range(n):
        ang=t*1.1+i*2*pi/3; spark(c,x-70+72*cos(ang)-i*18,y-60+34*sin(ang*1.3)+i*30-20,t+i,a)
def amp(fn,t): return cl(abs(fn(t+.02)-fn(t-.02))/.04/110)
def born(c,t,t0,sx,sy,tx,ty):
    """spark pops out then travels to its orbit place"""
    if t<t0: return
    p=back(t,t0,t0+.5); u=ss(t,t0+.7,t0+1.7); x=lerp(sx,tx,u); y=lerp(sy-70*p,ty,u)-90*sin(pi*u)
    q=cl((t-t0)/.7)
    if q<1:
        for k in range(10): a=k*pi/5; line(c,[(sx+cos(a)*(40+80*q),sy-70+sin(a)*(40+80*q)),(sx+cos(a)*(55+95*q),sy-70+sin(a)*(55+95*q))],6,'#ffae2b' if BR[0] else '#ffe08a',1-q)
    spark(c,x,y,t,1,lerp(17,36*p,1-u))
# ---------- scenes
def s1(c,t):
    s,f,n=cached('am',bg_morning); hf=lambda t:260+215*t; x=hf(t); cam=max(0,(x-560)*.55)
    put(c,s,0); [cloud(c,(300+i*640+t*9)%2300-150,150+90*(i%2),1-.2*i%.4) for i in (0,2)]
    put(c,f,-cam*.3);
    c.save(); c.translate(-cam,0); put(c,n,0)
    for i in range(3):
        bx=700+i*90+t*150; by=430+i*34+18*sin(t*2+i); w=sin(t*11+i)*15; c.set_line_width(5); c.move_to(bx-22,by-w); c.curve_to(bx-10,by-10,bx-4,by-4,bx,by); c.curve_to(bx+4,by-4,bx+10,by-10,bx+22,by-w); col(c,'#3d5a73'); c.stroke()
    wv=ss(t,2.3,2.7)*(1-ss(t,4.2,4.6)); person(c,x,1.12,1,HERO,t,amp=1,backu=True,mouth='open' if wv>.5 else 'smile',near=(94+14*sin(t*13),-58,wv)); c.restore()
    a=ss(t,.7,1.5)*(1-ss(t,4.9,5.5));
    if a>0:
        d=(1-back(t,.7,1.6))*50; text(c,'Kindness',960,225+d,150,'#1d4f63',a); text(c,'comes back around',960,302+d,58,'#1d4f63',a,False)
def s2(c,t):
    s,f,n=cached('am',bg_morning); put(c,s,0)
    hf=lambda t:move(t,[(0,1000),(2.3,1530),(3.5,1530),(7.0,2100)]); gf=lambda t:move(t,[(0,1735),(3.5,1735),(7.0,2318)])
    cam=lerp(780,1330,ss(t,2.8,7.4)); [cloud(c,(200+i*640+t*9)%2300-150,150+90*(i%2),1-.2*i%.4) for i in range(3)]
    put(c,f,-cam*.3); c.save(); c.translate(-cam,0); put(c,n,0)
    x,g=hf(t),gf(t); cr=ss(t,2.2,2.8)*(1-ss(t,3.0,3.5)); hold=t>=2.85 and t<7.55; dn=ss(t,7.0,7.5)*(1-ss(t,7.6,8.1))
    b=max(cr,dn); hip=lerp(146,92,b); lean=.55*b
    glad=t>3.1; ga=amp(gf,t)
    if t<2.85:
        shadow(c,1600,.6); bag(c,1575,G-104); bag(c,1632,G-104)
    if t>=7.55: bag(c,2130,G-104); bag(c,2190,G-104)
    # granny
    hop=0
    tired=1-ss(t,2.6,3.1)
    wip=tired*(.5+.5*sin(t*3)); clap=ss(t,7.7,8.1)
    gfac=-1 if (t<3.5 or t>7.1) else 1
    person(c,g,.98,gfac,GRAN,t,amp=ga,stride=62,lean=.2-.08*glad,near=(lerp(36,48,wip),lerp(-18,-46,wip),tired) if t<3.5 else (44,18+5*sin(t*9)*(t<9),clap),far=(46,20,clap),mouth='flat' if tired>.5 else 'open' if t>7.6 else 'smile',brow=1.2 if tired>.5 else 0,closed=8.1<t<9.4)
    it=(lambda c,a,b:bag(c,a,b-4)) if hold else None
    reach=(48,100,1) if b>0 else None; amh=amp(hf,t); wv=ss(t,8.5,8.8)
    nr=(lerp(8,48,b),108,1) if hold or b>0 else (94+14*sin(t*13),-58,wv)
    fr=(lerp(38,78,b),104,1) if hold or b>0 else None
    person(c,x,1.12,1,HERO,t,amp=amh,backu=True,hip=hip,lean=lean,feet=[(34,0),(-34,0)] if b>.3 else None,near=nr,far=fr,nitem=it,fitem=it,mouth='open' if t>7.7 else 'smile',look=(.4,.1))
    born(c,t,8.0,2215,G-400,x-120+30*cos(t),G-450+20*sin(t*1.7)); c.restore()
def s3(c,t):
    s,f,n=cached('park',bg_park); put(c,s,0); [cloud(c,(500+i*700+t*10)%2300-150,130+70*(i%2),1.1) for i in range(3)]; put(c,f,-60-t*4); put(c,n,0)
    hf=lambda t:move(t,[(0,430),(2.9,1085)]); x=hf(t); a=amp(hf,t)
    up=ss(t,3.0,3.5)*(1-ss(t,6.3,6.9)); op=back(t,3.3,3.75)*(1-ss(t,6.2,6.6)); op=max(0,op)
    d=(66,-88); HX,HY=hand_w(x,1.12,1,146,0,(d[0]+12,d[1]+12)); top=HY-(206)*1.12+6
    P0=(905,284); P1=(HX,top-2+16*max(0,sin((t-4.75)*14))*math.exp(-5*max(0,t-4.75))*(t>4.75)); P2=(HX+140,top+92); gx=1440; P3=(gx-44,G-150)
    # girl
    got=t>5.95; jp=abs(sin((t-6)*6.5))*32*(1-ss(t,7.4,7.8)) if got else 0
    cg=(48,36,1) if got else (88,-66 if t<5 else -20,1)
    person(c,gx,.76,-1,GIRL,t,y=G-jp,near=cg,far=(56 if got else 76,34 if got else -78,1),mouth='open' if got else ('sad' if t<3.6 else 'o'),brow=0 if got else 1.6,tear=0 if got else 1-ss(t,3.5,4),look=(.3,0) if got else (.4,-1),head=0 if got else -.16,closed=got and t<7.3)
    um=lambda c,a,b:umbrella(c,a,b,0,op,1) if up>.02 else None
    wv=ss(t,7.6,7.9)
    person(c,x,1.12,1,HERO,t,amp=a,backu=up<=.02,near=(94+14*sin(t*13),-58,wv),far=(d[0],d[1],up) if up>0 else None,fitem=um,look=(.3,-.9*ss(t,1.8,2.4)*(1-ss(t,5.6,6))),head=-.14*ss(t,1.8,2.4)*(1-ss(t,5.6,6)),mouth='open' if t>5.9 else 'o' if 2<t<3 else 'smile')
    # cat path
    if t<4.2: cat(c,P0[0],P0[1]+3,.95,1,'sit',t)
    elif t<4.75: u=(t-4.2)/.55; cat(c,lerp(P0[0],P1[0],u),lerp(P0[1],P1[1],u)-90*sin(pi*u),.95,1,'leap',t,lerp(-.5,.4,u))
    elif t<5.35: u=((t-4.75)/.6)**1.5; cat(c,lerp(P1[0],P2[0],u),P1[1]+(P2[1]-P1[1])*u*u,.95,1,'leap',t,.1+.7*u)
    elif t<5.95: u=(t-5.35)/.6; cat(c,lerp(P2[0],P3[0],u),lerp(P2[1],P3[1],u)-60*sin(pi*u),.95,1,'leap',t,.8-.8*u)
    else: cat(c,P3[0]+6,P3[1]-jp+14,.8,-1,'sit',t)
    if t<4.1 and (t%1.6)<.7:
        for k in range(3): q=-.7+k*.45; line(c,[(905+18+cos(q)*48,218+sin(q)*48),(923+cos(q)*66,218+sin(q)*66)],5,'#ffffff')
    if got:
        for k in range(3):
            q=((t-6)*.6+k*.33)%1; heart(c,gx-60+k*55+10*sin(t*3+k),G-330-q*100,11); fill(c,'#ff6b7f',(1-q)*(1-ss(t,7.6,8.2)))
    orbit(c,1,x,G-400,t); born(c,t,6.7,gx,G-330,x-150+30*cos(t*1.2),G-560+20*sin(t))
def s4(c,t):
    s,f,n=cached('rain',bg_rain); put(c,s,0); [cloud(c,(i*430+t*16)%2500-250,90+60*(i%2),1.7,'#48596e',.8) for i in range(6)]
    hf=lambda t:move(t,[(0,560),(3.0,1130),(6.7,1130),(9.2,1660)]); x=hf(t); cam=lerp(150,470,ss(t,1,5)); put(c,f,-cam*.4)
    c.save(); c.translate(-cam,0); put(c,n,0); mx=1370
    kn=ss(t,3.4,4.0)*(1-ss(t,5.9,6.5)); hip=lerp(146,86,kn); ln=.18*kn
    gv=ss(t,4.2,5.0); hd=(80,6); md=(82,2)
    hs=hand_w(x,1.12,1,hip,ln,(hd[0]-14,hd[1]+12)); ms=hand_w(mx,1.08,-1,24,0,(md[0]-14,md[1]+12))
    cold=1-ss(t,4.8,5.3); sv=sin(t*42)*2.2*cold
    # cardboard + man + pup
    rr(c,mx-120,G-6,270,16,5); fill(c,'#b98a5d')
    ux,uy=lerp(hs[0],ms[0],gv),lerp(hs[1],ms[1],gv)-24*sin(pi*gv)
    if gv>.0: umbrella(c,ux,uy,lerp(0,.05,gv),1,1.12)
    person(c,mx+sv,1.08,-1,MAN,t,hip=24,feet=[(92,0),(74,0)],near=(md[0],md[1],ss(t,4.3,4.8)) if t>4.3 else (40,38,1),far=(44,42,1),mouth='flat' if t<4.2 else 'o' if t<4.9 else 'open',brow=1.3*cold,look=(.4,-.6*ss(t,3,3.4)),head=.18*cold*(1-ss(t,3,3.5))-.1*ss(t,3.2,3.6))
    dog(c,mx+165+sv*.8,G+8,.95,-1,t,1-cold,cold)
    away=t>6.6
    um=(lambda c,a,b:umbrella(c,a,b,.0,1,1)) if gv<=0 else None
    reach=(lerp(hd[0],104,ss(t,4.2,4.8)),lerp(hd[1],14,gv),1-ss(t,5.1,5.6))
    person(c,x,1.12,1,HERO,t,amp=amp(hf,t),hip=hip,lean=ln,feet=[(46,0),(-52,0)] if kn>.25 else None,near=reach,nitem=um,mouth='flat' if 2.4<t<4 else 'smile',brow=1 if 2.4<t<4.2 else 0,look=(.4,.8*kn),head=.14*kn,wet=ss(t,5.2,6.2))
    c.restore()
    mult(c,'#c3cedd')
    c.save(); c.translate(-cam,0)
    orbit(c,2,x+10*kn,G-370+60*kn,t); born(c,t,5.3,mx-90,G-330,x-170,G-360); glow(c,620,G-468,260,'#ffcf70',.5); c.restore()
    r=lambda q:q-cam
    b=[(r(x+22),G-420,165)] if gv<.5 else [(r(ux),uy-215,165)]
    rain(c,t,lerp(.45,1,ss(t,0,3)),b)
def s5(c,t):
    s,f,n=cached('night',bg_night); z=1+.05*ss(t,0,7); c.save(); c.translate(960,760); c.scale(z,z); c.translate(-960,-760)
    put(c,s,0); [cloud(c,(i*420+t*9)%2500-250,110+60*(i%2),1.7,'#141a3a',.75*(1-ss(t,6,8))) for i in range(6)]
    put(c,f,-70); put(c,n,0); X=960; bench(c,X)
    mf=lambda t:move(t,[(.9,-90),(4.5,768)]); gf=lambda t:move(t,[(1.6,2060),(5.1,1215)]); kf=lambda t:move(t,[(1.9,2230),(5.3,1400)])
    see=ss(t,4.3,4.8); sc=ss(t,5.5,6.0); joy=t>5.6; shv=sin(t*40)*1.8*(1-see)
    m,g,k=mf(t),gf(t),kf(t); hu=(82,-44)
    person(c,k,.76,-1,GIRL,t,amp=amp(kf,t),stride=90,near=(48,36,1),far=(52,34,1),mouth='open' if t>4 else 'smile'); cat(c,k-34,G-124,.72,-1,'sit',t)
    person(c,X+shv,1.12,1,HERO,t,hip=84,feet=[(66,0),(52,0)],lean=lerp(.34,.02,see),head=lerp(.32,-.12,see),near=lerp3((52,62),(30,76),see),far=lerp3((60,56),(44,72),see),mouth='sad' if t<4.4 else 'o' if t<5.5 else 'open',brow=lerp(1.5,0,see),look=(0,lerp(.7,-.5,see)*(1-sc)),wet=1-see,scarf=sc,closed=1.2<t<2.0)
    give=ss(t,5.0,5.4)*(1-ss(t,6.0,6.5))
    person(c,g,.98,-1,GRAN,t,amp=amp(gf,t),stride=70,lean=.14+.1*give,near=(lerp(50,104,give),lerp(30,-24,give),1),far=(lerp(46,96,give),lerp(34,-18,give),1),mouth='open' if t>4.4 else 'smile',nitem=(lambda c,a,b:(rr(c,a-12,b-8,46,40,9),fill(c,'#e4572e'),rr(c,a-6,b+20,20,46,6),fill(c,'#cc4722'))) if t<5.6 else None)
    ho=hand_w(m,1.08,1,146,0,(hu[0]+12,hu[1]+12));
    um=lambda c,a,b:umbrella(c,a,b,lerp(.0,.32,ss(t,3.6,4.5)),1,1.05)
    dog(c,m-150,G+8-16*abs(sin(t*9))*amp(mf,t),.95,1,t,1)
    person(c,m,1.08,1,MAN,t,amp=amp(mf,t),far=(*hu,1),fitem=um,mouth='open' if t>4.2 else 'smile')
    mult(c,tuple(lerp(a,b,.5*sc) for a,b in zip(hx('#a2aed6'),hx('#c9b8dc'))))
    glow(c,1330,G-478,560,'#ffc56a',.62);
    ri=ss(t,6.3,8.4)
    for i in range(3):
        a=t*.9+i*2.1; bx=X-150+i*150+22*cos(a); by=G-440+20*sin(a*1.3)-(40 if i==1 else 0)
        spark(c,lerp(bx,X+(i-1)*260,ri),lerp(by,-160,ri*ri),t+i,lerp(.45,1,see),lerp(14,24,see))
    c.restore()
    ux=ho[0]+70; rain(c,t,1-ss(t,5.4,7.0),[(ux,ho[1]-190,170)] if t>.9 else None)
def lerp3(a,b,u): return (lerp(a[0],b[0],u),lerp(a[1],b[1],u),1)
def cake(c,x,y,t):
    rr(c,x-190,y,380,26,8); fill(c,'#fff4e2'); c.rectangle(x-178,y+26,356,40); fill(c,'#f7dcc0')
    for q in(-150,150): line(c,[(x+q,y+60),(x+q,G)],14,'#8a5a44')
    for i in range(6): c.move_to(x-178+i*59.4,y+26); c.line_to(x-119+i*59.4,y+26); c.line_to(x-148+i*59.4,y+58); c.close_path(); fill(c,['#ff6b5e','#4ecdc4'][i%2])
    rr(c,x-84,y-74,168,74,12); fill(c,'#ff9eb5'); rr(c,x-58,y-130,116,62,12); fill(c,'#fff4e2')
    for i in range(6): ell(c,x-70+i*28,y-70,15,13)
    fill(c,'#ffffff')
    for i in range(4): ell(c,x-43+i*29,y-127,15,11)
    fill(c,'#ff9eb5')
    for i in range(3):
        cx=x-30+i*30; line(c,[(cx,y-134),(cx,y-166)],7,['#4ecdc4','#ffd166','#4ecdc4'][i]); ell(c,cx+1.5*sin(t*13+i),y-180,6,11); fill(c,'#fff0a8');
    return [(x-30+i*30,y-180) for i in range(3)]
def s6(c,t):
    s,f,n=cached('party',bg_party); put(c,s,0); put(c,f,-60-t*3)
    put(c,n,0)
    bulbs=[];
    for (x0,x1,sag,y0) in((70,960,120,130),(960,1850,120,130)):
        pts=[(lerp(x0,x1,i/40),(lerp(y0,70,i/40) if x0<100 else lerp(70,y0,i/40))+sag*4*(i/40)*(1-i/40)*.55) for i in range(41)]
        line(c,pts,4,'#2b2145'); bulbs+=[pts[i] for i in range(3,40,5)]
    fs=['#ff6b5e','#ffd166','#4ecdc4','#ff9ecb']
    lit=[]
    for i,(bx,by) in enumerate(bulbs):
        d=.5+abs(bx-960)/960*1.7; on=ss(t,d,d+.18); lit.append(on); ell(c,bx,by+16,11,15); fill(c,tuple(lerp(a,b,on) for a,b in zip(hx('#4a3d63'),hx('#fff1b8')))); rr(c,bx-6,by-2,12,10,3); fill(c,'#2b2145')
    X=960; ch=ss(t,5.9,6.3)
    J=lambda p:abs(sin((t-6)*5.6+p))*30*ch*(1-ss(t,9.6,10.4))
    fl=cake(c,470,G-150,t)
    # gift
    gx=ss(t,2.6,3.3); opn=back(t,4.2,4.6) if t>4.2 else 0; med=ss(t,5.35,5.8)
    up=lambda b,p,q=-1:lerp3(b,(q*70+8*sin(t*9+p),-86),ch)
    person(c,720,.98,1,GRAN,t,y=G-J(1)*.5,near=(46,22+8*sin(t*10),1),far=(48,20-8*sin(t*10),1),mouth='open',closed=ch>.5)
    person(c,1500,1.08,-1,MAN,t,y=G-J(2)*.6,near=up((14,104),1),far=up((20,100),2,1),mouth='open',look=(.3,0))
    kx=lerp(1290,1150,gx) if t<4 else lerp(1150,1250,ss(t,4,4.6)); kf=lambda t:lerp(1290,1150,ss(t,2.6,3.3)) if t<4 else lerp(1150,1250,ss(t,4,4.6))
    pas=ss(t,3.3,3.9)
    hol=pas<=0
    person(c,kx,.76,-1,GIRL,t,y=G-J(0)*1.4,amp=amp(kf,t),near=lerp3((58,48),up((10,100),0)[:2],pas),far=lerp3((62,46),up((16,98),3,1)[:2],pas),mouth='open',look=(.3,-.5))
    H1=(62,34); sm='o' if 3.3<t<4.4 else 'open'
    hh=lerp3((14,106),H1,ss(t,3.0,3.5)); h2=(hh[0]+10,hh[1]); hh=lerp3(hh[:2],(-70+8*sin(t*9),-86),ch); hh=lerp3(hh[:2],(14,104),ss(t,9.0,9.6)); h2=lerp3(h2,(74-8*sin(t*9),-86),ch); h2=lerp3(h2[:2],(22,102),ss(t,9.0,9.6))
    lid=t>4.2
    person(c,X,1.14,1,HERO,t,y=G-J(.6),near=hh,far=h2,mouth=sm if t<9.4 else 'smile',scarf=1,medal=med,look=(.4,lerp(.6,0,ss(t,5,5.6)) if t>3 else 0),closed=6.3<t<7.6 or t>9.9)
    a=hand_w(X,1.14,1,146,0,(H1[0]-4,H1[1]+10)); b=hand_w(kx,.76,-1,146,0,(50,66)); bx=lerp(b[0],a[0]+6,pas); by=lerp(b[1],a[1],pas)-14*sin(pi*pas)
    ga=1-ss(t,5.5,5.9)
    if ga>0:
        c.save(); c.translate(bx,by+6); c.scale(ga*lerp(.8,1,pas),ga*lerp(.8,1,pas)); rr(c,-46,-56,92,66,6); fill(c,'#4ecdc4'); c.rectangle(-9,-56,18,66); fill(c,'#fff4e2')
        c.save(); c.translate(-130*opn*.6,-120*opn*sin(min(1,opn)*pi*.62)); c.rotate(-1.1*opn);
        if t<5: rr(c,-52,-74,104,22,6); fill(c,'#38b2aa'); c.rectangle(-9,-74,18,22); fill(c,'#fff4e2'); ell(c,-15,-82,15,9); ell(c,15,-82,15,9); fill(c,'#ff6b5e')
        c.restore(); c.restore()
    dog(c,1660,G+8-J(1.5),1,-1,t,1); cat(c,1375,G+10,1,-1,'sit',t)
    # additive light
    for (bx_,by_),o in zip(bulbs,lit): glow(c,bx_,by_+16,120,'#ffb84a',.5*o*(.9+.1*sin(t*3+bx_)))
    for p in fl: glow(c,*p,60,'#ffb040',.6)
    if t>4.3 and med<1:
        m0=(bx,by-40); u=ss(t,4.4,4.95); v=ss(t,5.05,5.65); mx=lerp(m0[0],X+14,v); my=lerp(m0[1]-190*u,G-1.14*190,v)
        gg=ss(t,4.3,4.6); glow(c,mx,my,330*(1-.6*v),'#ffcf5a',.8*gg)
        c.save(); c.translate(mx,my); c.scale(1.15-.1*v,1.15-.1*v); q=t*3
        for k in range(12): an=k*pi/6+t*.7; line(c,[(cos(an)*58,sin(an)*58),(cos(an)*(82+8*sin(q+k)),sin(an)*(82+8*sin(q+k)))],5,'#fff0b0',gg*(1-v))
        ell(c,0,0,36*gg,36*gg); fill(c,'#f2a900'); ell(c,0,0,28*gg,28*gg); fill(c,'#ffd75e'); heart(c,0,1,14*gg); fill(c,'#e0415f'); c.restore()
    if med>0: glow(c,X+12,G-J(.6)-1.14*190,150,'#ffcf5a',.35*med)
    # sparks drop in and run along the string
    for i in range(3):
        u=ss(t,0,.5); w=ss(t,.45,2.3)
        sx=960+(i-1)*(260*(1-u)+0); sy=lerp(-140,80,u)
        if i!=1:
            ix=int(cl(w)*7.99); L=[p for p in bulbs if (p[0]<960)==(i==0)]; L.sort(key=lambda p:abs(p[0]-960)); q=w*7; j=min(6,int(q)); fr=q-j
            if w>0: sx=lerp(L[j][0],L[j+1][0],fr); sy=lerp(L[j][1],L[j+1][1],fr)+8; e=cl(q/ .8) if q<.8 else 1; sx=lerp(960,sx,e)
            spark(c,sx,sy,t+i,1-ss(t,2.3,2.7),24)
        else:
            v=ss(t,.8,2.4); spark(c,lerp(960,X+90,v)+70*sin(pi*v),lerp(80,G-520,v),t,1-ss(t,2.4,3.0),26)
    confetti(c,t-5.9,960,G-250); confetti(c,t-7.5,330,G-250)
    a=ss(t,7.4,8.2)
    if a>0:
        d=(1-back(t,7.4,8.3))*40; text(c,'Do good.',960,276+d,104,'#fff3cf',a);
        a=ss(t,8.3,9.1); text(c,'It finds its way back to you.',960,346,50,'#ffffff',a,False)
SC=[(s1,6.0),(s2,10.2),(s3,9.4),(s4,9.2),(s5,8.6),(s6,12.6)]
XF=.6; ST=[]; _t=0
for fn,d in SC: ST.append(_t); _t+=d-XF
TOTAL=_t+XF; NF=round(TOTAL*FPS)
_s=[cairo.ImageSurface(cairo.FORMAT_RGB24,W,H) for _ in range(2)]
def draw(fn,t,k):
    c=cairo.Context(_s[k]); BR[0]=fn in (s1,s2,s3); fn(c,t); _s[k].flush(); return np.frombuffer(_s[k].get_data(),np.uint8).reshape(H,W,4)
def frame(T):
    act=[(i,T-ST[i]) for i in range(len(SC)) if ST[i]<=T<ST[i]+SC[i][1]] or [(len(SC)-1,SC[-1][1])]
    a=draw(SC[act[0][0]][0],act[0][1],0)
    if len(act)>1:
        b=draw(SC[act[1][0]][0],act[1][1],1); u=ss(act[1][1],0,XF); a=cv2.addWeighted(a,1-u,b,u,0)
    r=cv2.cvtColor(a,cv2.COLOR_BGRA2RGB); k=ss(T,0,.5)*(1-ss(T,TOTAL-.8,TOTAL-.05))
    return cv2.convertScaleAbs(r,alpha=k) if k<1 else r
if __name__=='__main__':
    if sys.argv[1]=='info': print(ST,TOTAL,NF)
    elif sys.argv[1]=='still':
        for a in sys.argv[2:]:
            i,t=a.split(':'); T=ST[int(i)-1]+float(t); cv2.imwrite(f'st_{i}_{t}.jpg',cv2.cvtColor(frame(T),cv2.COLOR_RGB2BGR),[1,90])
    else:
        a,b,o=int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]
        p=subprocess.Popen(f'ffmpeg -y -loglevel error -f rawvideo -pix_fmt rgb24 -s {W}x{H} -r {FPS} -i - -vf scale=out_color_matrix=bt709:out_range=tv,format=yuv420p -c:v libx264 -preset veryfast -crf 17 -colorspace bt709 -color_primaries bt709 -color_trc bt709 -threads 1 tmp_{o}'.split(),stdin=subprocess.PIPE)
        for i in range(a,min(b,NF)): p.stdin.write(frame(i/FPS).tobytes())
        p.stdin.close()
        if p.wait()==0: os.replace('tmp_'+o,o)
        else: sys.exit(1)
