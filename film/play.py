"""Builds the "Play the build" videos: HD frames + quick guide frames -> every in-between frame -> H.264.
  python3 play.py landscape|portrait"""
import cv2,sys,os,subprocess
from tween import Pair
HERE=os.path.dirname(os.path.abspath(__file__));k=sys.argv[1];P=k=='portrait'
w,h,fps,first,last=(648,1152,19.2,22,86) if P else (1920,1080,24,34,126);n=97 if P else 145   # construction runs from first to last; outside it only the camera moves
hd=lambda i:cv2.imread(f'{HERE}/frames_full/{k}/f{i:04d}.png');out=f'{HERE}/../web/public/film/play-{"m" if P else "d"}.mp4'
ff=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{w}x{h}','-r',str(fps),'-i','-','-vf','unsharp=5:5:0.4:5:5:0,eq=contrast=1.035:saturation=1.05,format=yuv420p','-c:v','libx264','-preset','veryfast','-b:v',(R:=(4 if P else 7)) and f'{R}M','-maxrate',f'{R*1.6}M','-bufsize',f'{R*2}M','-g','24','-movflags','+faststart',out],stdin=subprocess.PIPE)
put=lambda im:ff.stdin.write(cv2.cvtColor(im,cv2.COLOR_BGR2RGB).tobytes());b=hd(0);u=0
for i in range(n-1):
    a,b=b,hd(i+1);put(a);q=Pair(a,b)
    for j in(1,2,3):
        g=f'{HERE}/frames_play/{k}/f{4*i+j:04d}.png';r=cv2.imread(g) if first<=i<last else None
        if first<=i<last and r is None: print('missing',g)
        put(q.at(j/4,r));u+=r is not None
put(b);ff.stdin.close();ff.wait();print(k,4*(n-1)+1,'frames,',u,'guided;',round(os.path.getsize(out)/1e6,1),'MB')
