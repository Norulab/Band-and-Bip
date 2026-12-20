"""Artwork and numerals for the Mi Smart Band 4 and GTR 3 Pro."""
from PIL import Image,ImageDraw
from band10 import glyph,sets,background
import math
themes=[
 ('#091621','#ffeecc','#ff8065'),
 ('#ffe6b9','#331528','#992012'),
 ('#ede6d7','#12272c','#ad2609'),
 ('#092445','#e4fbff','#89f1fa'),
 ('#150826','#fff4de','#ffacf0')]
def scene(i,round_screen):
    bg,fg,accent=themes[i]
    w,h=(480,480) if round_screen else (120,240)
    y=188 if round_screen else 110
    im=Image.new('RGB',(w,h),bg)
    pen=ImageDraw.Draw(im)
    if i==0:
        l=64 if round_screen else 5
        a=96 if round_screen else 34
        b=115 if round_screen else 78
        pen.rounded_rectangle((w//2-a//2,b-a//2,w//2+a//2,b+a//2),radius=a//6,fill=fg)
        pen.rounded_rectangle((w//2-a//3,b-a//3,w//2+a//3,b),radius=a//16,fill=bg)
        for side in (-1,1):
            x=w//2+side*a//4
            pen.ellipse((x-a//16,b+a//6-a//16,x+a//16,b+a//6+a//16),fill=accent)
            pen.line((x,b+a//2,x+side*a//4,b+a*2//3),fill=fg,width=max(1,w//100))
        pen.rounded_rectangle((l,y+3,w-l,290 if round_screen else 157),radius=max(4,w//40),outline='#a5c5ce',width=max(1,w//190))
        for x in [l,w-l]:pen.rectangle((x-w//42,y+int(.1*w),x+w//42,y+int(.1*w)+7),fill=accent)
        for k in range(-5,6):
            x=w//2+k*w//16
            pen.line((x,h-59,x,h-38),fill=accent,width=max(2,w//120))
    if i==1:
        l=65 if round_screen else 11
        pen.line((l,88 if round_screen else 23,l,h-97 if round_screen else 107),fill=accent,width=4 if round_screen else 2)
        for j in range(10):
            z=(108 if round_screen else 25)+j*(7 if round_screen else 8)
            pen.line((l+12,z,l+int(w*(.32-.02*j)),z),fill=fg,width=3 if round_screen else 1)
        a=w//9
        pen.ellipse((w*2//3-a,y//2-a,w*2//3+a,y//2+a),fill=accent)
        pen.line((w//4,h-43,w*3//4,h-43),fill=accent,width=max(1,w//175))
    if i==2:
        size=w//10
        for row in range(10 if round_screen else 20):
            yc=row*size+size//2
            if (180<yc<332 if round_screen else 103<yc<190):continue
            for col in range(10):
                xc=col*size+size//2
                t=size*.37
                pen.ellipse((xc-t,yc-t,xc+t,yc+t),fill=accent if (col+row)%6==0 else fg)
    if i==3:
        if round_screen:
            im.paste(background(3).crop((0,144,212,258)).resize((w,184)),(0,0))
            im.paste(background(3).crop((0,276,212,453)).resize((w,166)),(0,h-166))
        else:
            im.paste(background(3).crop((0,126,212,262)).resize((w,107)),(0,0))
            im.paste(background(3).crop((0,310,212,456)).resize((w,54)),(0,h-54))
    if i==4:
        top=180 if round_screen else 106
        im.paste(background(4).crop((0,230,212,390)).resize((w,top)),(0,0))
        end=326 if round_screen else 190
        im.paste(background(4).crop((0,390,212,520)).resize((w,h-end)),(0,end))
    return im

def number(i,n,w,h,kind):
    bg,fg,accent=themes[i]
    tone=fg if kind=='time' else accent if kind=='calendar' else '#94dfdd'
    return glyph(n,w,h,tone,kind=='ambient_time',kind=='time' and i==2,kind=='time' and i==1)
