"""Continuous, deterministic motion curves; additive to the emotion rig."""
from math import sin,cos,pi
ACTIONS=['emotion','idle','walk','run','jump','nod','shake_head','reach','wave','celebrate']
def smooth(t):
    t=max(0,min(1,t));return t*t*(3-2*t)
def position(person,u):
    return person['x']+(person.get('to_x',person['x'])-person['x'])*smooth(u)
def sample(action,t,u,speed=1):
    # Outputs: vertical displacement, chest/head angle, opposite limb swing, reach/cheer.
    phase=t*speed*2*pi
    d=dict(lift=0.,chest=0.,head=0.,swing=0.,reach=0.)
    if action in ('walk','run'):
        quick=action=='run';w=phase*(2.2 if quick else 1.3)
        d.update(lift=(.085 if quick else .036)*abs(sin(w)),chest=(8 if quick else 3)*sin(w),swing=(39 if quick else 23)*sin(w))
    elif action=='jump':
        a=max(0,sin(pi*u));d.update(lift=.73*a**1.5,chest=-7*sin(2*pi*u),reach=48*a,swing=14*sin(2*pi*u))
    elif action=='nod':d['head']=9*sin(pi*smooth(min(t*speed/.55,1)))**2
    elif action=='shake_head':d['head']=10*sin(2*pi*smooth(min(t*speed/.66,1)))
    elif action=='reach':d['reach']=75*sin(pi*u)
    elif action=='wave':d['reach']=48+21*sin(phase*2)
    elif action=='celebrate':d.update(lift=.14*abs(sin(phase*1.8)),reach=77+10*sin(phase*1.8),head=7*sin(phase))
    return d

def chain(person,t,u,length):
    seq=person.get('actions') or [person.get('action','emotion')]
    i=min(len(seq)-1,int(u*len(seq)))
    act=seq[i];phase=u*len(seq)-i
    clock=t if len(seq)==1 else phase*length/len(seq)
    return act,sample(act,clock,phase,person.get('action_speed',1))

def arm_ik(x,z,side=1):
    """In-plane two-link solver, target relative to shoulder in rig coordinates."""
    from math import acos,atan2,degrees,hypot
    l,r=.263,.225
    d=min(l+r-1e-6,max(abs(l-r)+1e-6,hypot(x,z)))
    elbow=side*acos((d*d-l*l-r*r)/(2*l*r))
    shoulder=atan2(x,-z)-atan2(r*sin(elbow),l+r*cos(elbow))
    return -degrees(shoulder),-degrees(elbow)
