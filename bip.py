"""Generate and round-trip HMDIAL watch faces for the 176 x 176 Amazfit Bip and Bip Lite."""
from PIL import Image,ImageDraw
from band10 import glyph,sets
from pathlib import Path
from datetime import datetime,timedelta
from hashlib import sha256
from struct import pack,unpack_from
import json
root=Path(__file__).parent
out=root/'bip'
out.mkdir(exist_ok=True)
K,B,C,R,W=(0,0,0),(0,0,255),(0,255,255),(255,0,0),(255,255,255)
def integer(n):
    return bytes([n]) if n<128 else bytes([128+n%128])+integer(n>>7)
def field(n,v):
    return integer(n*8+2)+integer(len(v))+v if isinstance(v,bytes) else integer(n*8)+integer(v)
def group(*items):return b''.join(field(j+1,v) for j,v in enumerate(items))
def header():
    def pair(x):return group(x,126,x+21,140,18,0,11,10)
    def clock(x):return group(group(x,80,1,10),group(x+27,80,1,10))
    bg=field(1,group(0,0,0))
    digits=group(clock(29),clock(94))
    date=field(1,field(1,field(1,pair(92))+field(3,pair(62)))+field(3,1)+field(4,1))
    body=bg+digits+date
    params=group(group(len(body),21),group(0,len(bg)),group(len(bg),len(digits)))+field(5,group(len(bg)+len(digits),len(date)))
    return b'HMDIAL\0'+bytes([255])*25+pack('<II',345,len(params))+params+body
def encode(im,bg):
    w,h=im.size
    colors=[K,B,C,R,W] if bg else sorted(set(im.get_flattened_data()))
    assert bg or len(colors)==2
    bits=4 if bg else 1
    stride=(w*bits+7)//8
    buf=bytearray(stride*h)
    for n,c in enumerate(im.get_flattened_data()):
        y,x=divmod(n,w)
        buf[y*stride+x*bits//8]|=colors.index(c)<<(8-bits-(x*bits)%8)
    return pack('<2s7H',b'BM',100,w,h,stride,bits,len(colors),0)+b''.join(bytes(c)+b'\0' for c in colors)+buf
def decode(blob):
    assert blob[:162]==header()
    offsets=unpack_from('<21I',blob,162)+(len(blob)-246,)
    images=[]
    for a,b in zip(offsets,offsets[1:]):
        block=blob[a+246:b+246]
        tag,flag,w,h,stride,bits,n,key=unpack_from('<2s7H',block)
        assert tag==b'BM' and flag==100 and key==0 and bits in (1,4)
        assert len(block)==16+4*n+h*stride
        palette=[tuple(block[16+i*4:19+i*4]) for i in range(n)]
        pixels=block[16+4*n:]
        im=Image.new('RGB',(w,h))
        for y in range(h):
            for x in range(w):
                val=pixels[y*stride+x*bits//8]
                idx=(val>>(8-bits-(x*bits)%8))&((1<<bits)-1)
                im.putpixel((x,y),palette[idx])
        images.append(im)
    return images
def scenes(i):
    bg=[K,W,W,C,K][i]; fg=[W,K,K,K,W][i]; ink=[W,B,R,B,C][i]
    im=Image.new('RGB',(176,176),bg)
    d=ImageDraw.Draw(im)
    if i==0:
        d.rectangle((0,0,175,63),fill=W)
        for x in range(10,171,13):d.rectangle((x,8,x+4,18),fill=K)
        d.rounded_rectangle((63,27,112,54),3,fill=R)
        d.rectangle((74,32,101,46),fill=W)
        d.rectangle((83,41,92,50),fill=R)
        d.line((67,58,77,50),fill=K,width=2)
        d.line((108,58,98,50),fill=K,width=2)
        for x in [9,92]:d.rounded_rectangle((x,70,x+74,120),6,outline=C,width=2)
        for x in [10,159]:d.rectangle((x,94,x+7,99),fill=R)
        d.rectangle((0,149,175,175),fill=W)
        for x in range(9,168,16):d.rectangle((x,154,x+9,160),fill=K)
    elif i==1:
        d.line((19,10,19,166),fill=R,width=3)
        for y in range(18,162,9):d.line((4,y,11,y),fill=K)
        for j in range(6):d.rectangle((32,16+j*8,106-j*8,19+j*8),fill=K)
        d.ellipse((111,14,156,59),fill=B)
        d.line((31,152,152,152),fill=R,width=2)
    elif i==2:
        for y in [6,21,36,51,153,167]:
            for x in range(9,176,14):
                d.ellipse((x-5,y-5,x+5,y+5),fill=R if (x+y)%5==0 else K)
        d.line((12,66,163,66),fill=R,width=3)
    elif i==3:
        d.ellipse((112,7,152,47),fill=R)
        d.polygon([(0,62),(42,23),(59,42),(87,12),(140,56),(175,22),(175,70),(0,70)],fill=W)
        d.polygon([(87,12),(79,49),(58,54)],fill=B)
        d.rectangle((0,119,175,175),fill=B)
        d.polygon([(0,120),(51,120),(39,152),(22,137)],fill=W)
        d.polygon([(51,159),(77,154),(96,139),(101,153),(131,162),(116,170),(70,164),(47,171)],fill=K)
        d.ellipse((108,157,113,161),fill=W)
    else:
        d.ellipse((56,4,120,68),fill=R)
        for y in range(32,70,6):d.line((50,y,126,y),fill=K,width=2)
        d.polygon([(0,20),(70,57),(108,57),(175,17),(175,74),(0,74)],fill=B)
        d.polygon([(40,69),(58,49),(118,49),(136,69)],fill=K,outline=C)
        d.rectangle((45,63,131,73),fill=K,outline=C)
        for x in [51,100]:d.rectangle((x,66,x+23,69),fill=R)
        for x in range(0,176,16):d.line((88,143,x,175),fill=C)
        for y in [151,162,174]:d.line((0,y,175,y),fill=B)
    datebg=B if i==3 else bg
    for y in [90,100]:d.ellipse((86,y,90,y+4),fill=ink)
    d.rectangle((86,133,90,134),fill=W if i==3 else ink)
    result=[im]
    for w,h,color,bgcolor in [(27,33,fg,bg),(11,15,W if i==3 else ink,datebg)]:
        for n in range(10):
            mask=glyph(n,w,h,'#ffffff',False,i==2 and w>20,i==1).getchannel('A')
            if i==2 and w>20:
                mask=Image.new('L',(w,h));pen=ImageDraw.Draw(mask)
                for j,q in enumerate(['75557','26227','71747','71717','55711','74717','74757','71111','75757','75717'][n]):
                    for k in range(3):
                        if int(q)&(4>>k):pen.ellipse((k*8+3,j*6+2,k*8+8,j*6+7),fill=255)
            result.append(Image.composite(Image.new('RGB',(w,h),color),Image.new('RGB',(w,h),bgcolor),mask.point(lambda x:255 if x>100 else 0)))
    return result
def render(imgs,t):
    canvas=imgs[0].copy()
    for val,index,xs,y in [(t.strftime('%H%M'),1,[29,56,94,121],80),(t.strftime('%d%m'),11,[62,73,92,103],126)]:
        for n,x in zip(val,xs):canvas.paste(imgs[index+int(n)],(x,y))
    return canvas
if __name__=='__main__':
    report={}
    sheet=Image.new('RGB',(960,208),'#182432')
    for i,slug in enumerate(sets):
        images=scenes(i)
        data=b'';offsets=[]
        for j,im in enumerate(images):
            offsets.append(len(data))
            data+=encode(im,j==0)
        blob=header()+pack('<21I',*offsets)+data
        imgs=decode(blob)
        assert all(x.tobytes()==y.tobytes() for x,y in zip(images,imgs))
        t=datetime(2028,1,1)
        for unit,count in [('minutes',1440),('days',366)]:
            assert len({sha256(render(imgs,t+timedelta(**{unit:j})).tobytes()).digest() for j in range(count)})==count
        name='norulab-'+slug+'-bip.bin'
        (out/name).write_bytes(blob)
        report[slug]=dict(file=name,bytes=len(blob),sha256=sha256(blob).hexdigest())
        sheet.paste(render(imgs,datetime(2026,12,20,10,8)),(8+192*i,16))
    sheet.save(root/'bip.png')
    (root/'bip.json').write_text(json.dumps(report,indent=2))
