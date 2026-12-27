"""Makes the frame between two rendered ones by following the motion of every pixel (optical flow), in both directions.
Only good where just the camera moves (the opening and the close); flying pieces need real renders."""
import cv2,numpy as np,sys,os,glob,shutil
def mid(a,b):
    d=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM);d.setFinestScale(0);d.setUseSpatialPropagation(True)
    ga,gb=(cv2.cvtColor(x,cv2.COLOR_BGR2GRAY) for x in(a,b));h,w=ga.shape;X,Y=np.meshgrid(np.arange(w,dtype=np.float32),np.arange(h,dtype=np.float32))
    f,r=d.calc(ga,gb,None),d.calc(gb,ga,None)
    def half(fl): # flow seen from the middle position: two fixed-point steps
        m=fl*.5
        for _ in range(3): m=.5*cv2.remap(fl,X-m[...,0],Y-m[...,1],cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
        return m
    mf,mr=half(f),half(r);W=lambda im,m:cv2.remap(im,X-m[...,0],Y-m[...,1],cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
    A,B=W(a,mf),W(b,mr)
    # trust each side where its forward and backward motion agree; elsewhere something was hidden or revealed
    def err(fl,back,m): 
        q=cv2.remap(back,X+fl[...,0],Y+fl[...,1],cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE);return W(np.minimum(np.linalg.norm(fl+q,axis=2),20).astype(np.float32),m)
    out=lambda m:255.*((X-m[...,0]<1)|(X-m[...,0]>w-2)|(Y-m[...,1]<1)|(Y-m[...,1]>h-2)).astype(np.float32) # never use pixels from outside the picture
    ea,eb=cv2.GaussianBlur(err(f,r,mf),(0,0),2),cv2.GaussianBlur(err(r,f,mr),(0,0),2);wa=np.exp(-ea-out(mf))+1e-6;wb=np.exp(-eb-out(mr))+1e-6;t=(wa/(wa+wb))[...,None]
    return np.clip(A*t+B*(1-t),0,255).astype(np.uint8)
if __name__=='__main__': # python3 inbetween.py <frames folder> <output folder>: copies every render, fills the missing ones
    src,out=sys.argv[1:];shutil.rmtree(out,ignore_errors=True);os.makedirs(out);F={int(f[-8:-4]):f for f in glob.glob(src+'/f????.png')};n=0
    for i in range(max(F)+1):
        o=f'{out}/f{i:04d}.png'
        if i in F: shutil.copy(F[i],o)
    K=sorted(F)
    def fill(a,b): # halve the gap until every number exists
        global n
        if b-a<2: return
        c=(a+b)//2;R=lambda k:cv2.imread(f'{out}/f{k:04d}.png');assert (b-a)%2==0,'gaps must be 1, 3 or 7 frames';cv2.imwrite(f'{out}/f{c:04d}.png',mid(R(a),R(b)));n+=1;fill(a,c);fill(c,b)
    for a,b in zip(K,K[1:]): fill(a,b)
    print(os.path.basename(src),len(F),'rendered,',n,'motion-interpolated')
