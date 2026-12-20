"""Encode Mi Smart Band 4 HMDIAL images and check them with a separate Java reader."""
from artwork import scene,themes,sets,number
from bip import field,group
from pathlib import Path
from PIL import Image,ImageDraw
from struct import pack
from datetime import datetime,timedelta
from hashlib import sha256
import subprocess,sys,json
root=Path(__file__).parent
out=root/'band4'
out.mkdir(exist_ok=True)
def header():
    def pair(x):return group(x,165,x+23,180,18,0,11,10)
    def clock(x):return group(group(x,119,1,10),group(x+22,119,1,10))
    bg=field(1,group(0,0,0))
    digits=group(clock(11),clock(65))
    date=field(1,field(1,field(1,pair(64))+field(3,pair(32)))+field(3,1)+field(4,1))
    body=bg+digits+date
    params=group(group(len(body),21),group(0,len(bg)),group(len(bg),len(digits)))+field(5,group(len(bg)+len(digits),len(date)))
    return b'HMDIAL\0'+bytes([255])*9+bytes.fromhex('2400d00300003d78')+bytes([255])*8+pack('<II',345,len(params))+params+body
def encode(im):
    w,h=im.size
    colors=sorted(set(im.get_flattened_data()))
    indexes={c:i for i,c in enumerate(colors)}
    return pack('<2s7H',b'BM',100,w,h,w,8,len(colors),0)+b''.join(bytes(c)+b'\0' for c in colors)+bytes(indexes[c] for c in im.get_flattened_data())
def images(i):
    bg,fg,accent=themes[i]
    im=scene(i,False)
    pen=ImageDraw.Draw(im)
    for y in [128,141]:pen.ellipse((58,y,61,y+3),fill=fg)
    pen.line((57,173,62,173),fill=accent,width=2)
    raw=[im]
    for w,h,kind in [(22,32,'time'),(12,16,'calendar')]:
        for n in range(10):
            tile=Image.new('RGB',(w,h),bg)
            char=number(i,n,w,h,kind)
            tile.paste(char,(0,0),char)
            raw.append(tile)
    return [a.quantize(64,dither=Image.Dither.NONE).convert('RGB') for a in raw]
def frame(imgs,t):
    canvas=imgs[0].copy()
    for val,index,xs,y in [(t.strftime('%H%M'),1,[11,33,65,87],119),(t.strftime('%d%m'),11,[32,44,64,76],165)]:
        for n,x in zip(val,xs):canvas.paste(imgs[index+int(n)],(x,y))
    return canvas
if __name__=='__main__':
    report={}
    sheet=Image.new('RGB',(700,260),'#1c2433')
    for i,slug in enumerate(sets):
        imgs=images(i)
        data=b'';offsets=[]
        for im in imgs:
            offsets.append(len(data))
            data+=encode(im)
        blob=header()+pack('<21I',*offsets)+data
        filename='norulab-'+slug+'-band4.bin'
        (out/filename).write_bytes(blob)
        dest=out/slug
        subprocess.run(['java','-Djava.awt.headless=true','-cp',sys.argv[1],'RelireMiBand4',str(out/filename),str(dest)],check=True)
        extracted=[Image.open(dest/('%04d.png'%j)).convert('RGBA') for j in range(21)]
        for a,b in zip(imgs,extracted):assert a.convert('RGBA').tobytes()==b.tobytes()
        t=datetime(2028,1,1)
        for unit,count in [('minutes',1440),('days',366)]:
            assert len({sha256(frame(extracted,t+timedelta(**{unit:j})).tobytes()).digest() for j in range(count)})==count
        report[slug]=dict(file=filename,bytes=len(blob),sha256=sha256(blob).hexdigest())
        sheet.paste(frame(extracted,datetime(2026,12,20,10,8)),(10+140*i,10))
    sheet.save(root/'band4.png')
    (root/'band4.json').write_text(json.dumps(report,indent=2))
