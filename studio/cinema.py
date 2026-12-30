"""Vertical fields of view in scene units. Framing independent from lens travel."""
LIGHT={'base':(1,0),'dusk':(.94,-.37),'gold':(1.09,.46),'moon':(.87,-.52),'lantern':(1.13,.60)}
FRAMING=['classic','wide','two','medium','close','follow','reaction','insert']
def compose(mode,people,aspect,zoom,lift,pan,detail=None):
    # tuples of actor center, height factor. Reaction focuses on listener.
    if mode=='insert':
        x,z,r=detail
        return x,z,max(1.42*r,1.25*r/aspect)/min(1.12,zoom)
    group=mode in ('wide','two')
    subjects=people if group else [people[1 if mode=='reaction' and len(people)>1 else 0]]
    lo=min(x-.81*s for x,s in subjects);hi=max(x+.81*s for x,s in subjects)
    size=max(s for _,s in subjects)
    close=mode in ('reaction','close')
    height={'wide':4.65,'two':3.82,'medium':3.1,'close':2.17,'reaction':2.32,'follow':3.48}[mode]
    field=max(size*height/zoom,(hi-lo+.14+2*abs(pan))/aspect,size*(2.12 if close else 2.64))
    return (lo+hi)/2+pan,size*(1.69 if close else 1.42 if mode=='medium' else 1.23)+.65*lift,field+.6*lift
