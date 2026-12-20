"""Generate native o66 source projects. Run with Python 3 and Pillow."""
from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
import math,json
root=Path(__file__).parent
sets=['quai-08','en-marge','magnetique','banquise','ligne-de-fuite']
names=['Quai 08','En marge','Magnetique','Banquise','Ligne de fuite']
def glyph(n,w,h,ink,outline=False,grid=False,serif=False):
    if grid:
        pic=Image.new('RGBA',(w*3,h*3))
        pen=ImageDraw.Draw(pic)
        rows=['75557','26227','71747','71717','55711','74717','74757','71111','75757','75717'][n]
        for j in range(5):
            for i in range(3):
                a,b=(i+.5)*w,j*h*.6+h*.3
                r=.42*min(w,h*.6)
                lit=int(rows[j])&(4>>i)
                pen.ellipse((a-r,b-r,a+r,b+r),fill=ink if lit else '#d3cabb')
        return pic.resize((w,h),Image.Resampling.LANCZOS)
    font=ImageFont.truetype(str(root/('DejaVuSerif.ttf' if serif else 'DejaVuSans-Bold.ttf')),260)
    left,top,right,bottom=font.getbbox(str(n))
    pic=Image.new('RGBA',(right-left+16,bottom-top+16))
    ImageDraw.Draw(pic).text((8-left,8-top),str(n),font=font,fill=(0,0,0,0) if outline else ink,stroke_width=4 if outline else 0,stroke_fill=ink)
    return pic.resize((w,h),Image.Resampling.LANCZOS)
def background(i):
    bg=Image.new('RGB',(212,520),['#07121b','#ffe6b9','#ede6d7','#9ce5f4','#140a29'][i])
    d=ImageDraw.Draw(bg)
    if i==0:
        for y in [103,226]:
            d.rounded_rectangle((14,y,198,y+116),11,fill='#293a47',outline='#435969',width=2)
            d.line((17,y+57,195,y+57),fill='#050c10',width=3)
            for x in [16,185]:d.rectangle((x,y+51,x+10,y+65),fill='#fe563a')
        for x in range(38,180,17):d.line((x,83,x,91),fill='#fff0c1',width=2)
    if i==1:
        d.line((46,78,46,412),fill='#c33d29',width=3)
        for j in range(17):d.line((15,131+j*14,32 if j%4==0 else 26,131+j*14),fill='#8c3424',width=2)
    if i==2:
        for y in list(range(5,96,19))+list(range(424,514,19)):
            for x in range(7,208,20):d.ellipse((x,y,x+8,y+8),fill='#c4b8aa')
        for x in [9,161]:d.line((x,260,x+42,260),fill='#1d3941',width=2)
    if i==3:
        for y in range(520):
            a,b,u=((21,117,166),(195,241,245),y/250) if y<250 else ((14,124,187),(5,23,67),(y-250)/270)
            d.line((0,y,212,y),fill=tuple(round(a[k]*(1-u)+b[k]*u) for k in range(3)))
        d.ellipse((143,179,199,235),fill='#ffda91')
        d.polygon([(0,244),(55,209),(83,229),(127,168),(153,214),(170,196),(212,236),(212,253),(0,253)],fill='#efffff')
        d.polygon([(76,244),(127,168),(113,223)],fill='#55c8e5')
        d.polygon([(127,168),(154,215),(134,226)],fill='#89deee')
        d.polygon([(0,242),(125,242),(93,347),(62,289),(37,295)],fill='#39b0da')
        d.polygon([(17,241),(125,242),(62,289)],fill='#76d6eb')
        d.polygon([(93,347),(62,289),(125,242)],fill='#1479ba')
        d.polygon([(0,249),(212,243),(212,258),(0,260)],fill='#e5fbff')
        d.line((121,274,192,266),fill='#a5faff',width=2)
        d.polygon([(10,329),(26,357),(49,358),(56,326),(67,360),(84,365),(96,382),(79,385),(43,368),(27,363),(10,371),(16,357)],fill='#07192c')
        d.polygon([(34,365),(87,382),(77,384)],fill='#d3f5ff')
        d.ellipse((76,369,82,373),fill='white')
    if i==4:
        for y in range(300):
            d.line((0,y,212,y),fill=(18+y//3,5+y//16,49+y//6))
        d.ellipse((53,242,159,348),fill='#ff5481')
        for j in range(7):d.line((45,264+j*9,169,264+j*9),fill='#6b1257',width=j+1)
        for x in [0,212]:
            sign=1 if x==0 else -1
            d.polygon([(x,247),(x+40*sign,274),(x+86*sign,306),(x,317)],fill='#270e42')
        d.rectangle((0,308,212,520),fill='#100622')
        for j in range(-8,9):d.line((106+j*5,308,106+j*61,520),fill='#2874ba')
        for j in range(9):d.line((0,309+j*j*3,212,309+j*j*3),fill='#782eae')
        d.polygon([(31,355),(60,340),(72,322),(140,322),(152,340),(181,355),(172,388),(42,388)],fill='#140d20',outline='#d83dba')
        d.polygon([(65,340),(76,325),(136,325),(147,340)],fill='#203589',outline='#75e6fa')
        for x in [42,126]:d.rectangle((x,354,x+44,362),fill='#ff384f');d.line((x,358,x+44,358),fill='#ffe993',width=2)
        d.line((48,379,164,379),fill='#8d41bb',width=2)
    return bg
def build(i):
    slug=sets[i]
    p=root/'band10'/slug
    (p/'assets').mkdir(parents=True,exist_ok=True)
    layout={'formatVersion':1,'canvas':{'width':212,'height':520,'clip':'pill'},'assets':{'digitSets':{}},'normal':{'background':'#000000','widgets':[{'id':'art','type':'image','asset':'assets/art.png','x':0,'y':0,'z':1,'allowOverlap':True}]},'aod':{'enabled':True,'background':'#000000','widgets':[]}}
    spec=[
        [(106,121,68,80,'#f9efd6'),(106,244,68,80,'#f9efd6'),(106,390,'#ffb798')],
        [(123,120,67,103,'#331528'),(123,234,67,103,'#331528'),(123,379,'#a93220')],
        [(106,104,75,126,'#12272c'),(106,289,75,126,'#bb2e0e'),(106,260,'#12272c')],
        [(79,100,60,78,'#0a2642'),(148,306,52,80,'#ffffff'),(106,416,'#cff7ff')],
        [(106,77,64,76,'#ffdbbd'),(106,160,64,76,'#6bfaf2'),(106,417,'#fcafcc')]
    ][i]
    cx,cy,color=spec[-1]
    bg=background(i)
    ImageDraw.Draw(bg).rectangle((cx-3,cy-1,cx+3,cy+1),fill=color)
    bg.save(p/'assets/art.png')
    for j,(key,source,(x,y,w,h,ink)) in enumerate(zip(['hrs','mins','day','month','dimh','dimm'],['hour','minute','day','month','hour','minute'],spec[:2]+[(cx-24,cy-11,16,22,color),(cx+24,cy-11,16,22,color),(106,169,44,74,'#b3daca'),(106,266,44,74,'#b3daca')])):
        aod=j>=4
        (p/'assets'/key).mkdir(exist_ok=True)
        for n in range(10):
            glyph(n,w,h,ink,aod,i==2 and j<2,i==1 and j<2).save(p/'assets'/key/(str(n)+'.png'))
        minus=Image.new('RGBA',(w,h))
        ImageDraw.Draw(minus).rectangle((w//4,h//2,w*3//4,h//2+1),fill=ink)
        minus.save(p/'assets'/key/'minus.png')
        layout['assets']['digitSets'][key]={'digits':[f'assets/{key}/{k}.png' for k in range(10)],'minus':f'assets/{key}/minus.png'}
        layout['aod' if aod else 'normal']['widgets'].append({'id':key,'type':'number','source':source,'digitSet':key,'digits':2,'align':'center','spacing':0,'leadingZero':True,'x':x,'y':y,'z':j+2})
    manifest={'formatVersion':1,'id':str(842651731+i),'name':names[i],'author':'Norulab','version':'0.1.0','description':'Stacked 24-hour time, day, month and an outline clock in ambient mode.','license':'MIT. Numerals use the included DejaVu font license.','device':'xiaomi-smart-band-10','preview':'generated','output':'norulab-'+slug+'-band10','compiler':{'target':'native','imageCompression':True}}
    for name,obj in [('layout',layout),('manifest',manifest)]:
        (p/(name+'.json')).write_text(json.dumps(obj,indent=2))
if __name__=='__main__':
    for i in range(5):build(i)
