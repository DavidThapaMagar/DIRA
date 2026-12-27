import cv2,numpy as np
def warp(im,m,X,Y): return cv2.remap(im,X-m[...,0],Y-m[...,1],cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
class Pair:
    def __init__(s,a,b):
        d=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM);d.setFinestScale(0);d.setUseSpatialPropagation(True);g=lambda x:cv2.cvtColor(x,6)
        s.a,s.b=a,b;h,w=a.shape[:2];s.X,s.Y=np.meshgrid(np.arange(w,dtype='f'),np.arange(h,dtype='f'));s.f,s.r=d.calc(g(a),g(b),None),d.calc(g(b),g(a),None)
    def at(s,t,ref=None):
        X,Y=s.X,s.Y;h,w=X.shape
        def part(fl,back,k):
            m=fl*k
            for _ in range(3): m=k*cv2.remap(fl,X-m[...,0],Y-m[...,1],cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
            q=cv2.remap(back,X+fl[...,0],Y+fl[...,1],cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE);e=warp(np.minimum(np.linalg.norm(fl+q,axis=2),20).astype('f'),m,X,Y)
            u,v=X-m[...,0],Y-m[...,1];return m,cv2.GaussianBlur(e,(0,0),2)+255.*((u<1)|(u>w-2)|(v<1)|(v>h-2))
        ma,ea=part(s.f,s.r,t);mb,eb=part(s.r,s.f,1-t);A,B=warp(s.a,ma,X,Y).astype('f'),warp(s.b,mb,X,Y).astype('f')
        wa=(1-t)*np.exp(-ea)+1e-6;wb=t*np.exp(-eb)+1e-6;W=A*(wa/(wa+wb))[...,None]+B*(wb/(wa+wb))[...,None]
        if ref is None: return np.clip(W,0,255).astype('u1')
        # the quick render of this exact moment is the referee: wherever the moved pixels disagree with it, something really moved, so use the render
        R=cv2.resize(ref,(w,h),interpolation=cv2.INTER_LANCZOS4).astype('f');R=cv2.addWeighted(R,1.5,cv2.GaussianBlur(R,(0,0),1.6),-.5,0);q=lambda x:cv2.resize(cv2.GaussianBlur(x,(0,0),2.2),(w//2,h//2),interpolation=3)
        D=np.abs(q(W)-q(R)).max(2);k=np.clip((D-9)/10,0,1);k=cv2.dilate(k,np.ones((5,5)));k=cv2.resize(cv2.GaussianBlur(k,(0,0),1.5),(w,h))[...,None]
        s.used=float(k.mean());return np.clip(W*(1-k)+R*k,0,255).astype('u1')
