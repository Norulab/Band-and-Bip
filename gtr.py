"""Generate and validate 480px GTR 3 Pro previews with local development IDs."""
from artwork import scene,themes,sets,number
from band10 import names
from pathlib import Path
from PIL import Image,ImageDraw
from datetime import datetime,timedelta
from zipfile import ZipFile
from io import BytesIO
from hashlib import sha256,md5
from struct import unpack_from
import json,shutil,subprocess,sys
root=Path(__file__).parent.resolve()
out=root/'gtr'
out.mkdir(exist_ok=True)
bridge="""const {build,BuildMode}=require(process.argv[1]);
build(process.argv[2],BuildMode.PROD,{prune:true,ip:false},['gtr-3-pro'],process.argv[3])
.catch(error=>{console.error(error);process.exit(1)});"""
def prepare(i):
    p=out/sets[i]
    shutil.copytree(root/'gtr-src',p,dirs_exist_ok=True)
    data=json.loads((p/'template.json').read_text())
    data['app'].update(appId=9574901+i,appName=names[i]+' Atelier')
    for l in data['i18n'].values():l['appName']=data['app']['appName']
    (p/'app.json').write_text(json.dumps(data,indent=2))
    dest=p/'assets/gtr-3-pro/images'
    dest.mkdir(parents=True,exist_ok=True)
    shutil.copyfile(root/'licence-chiffres.txt',dest.parent/'licence-chiffres.txt')
    bg,fg,accent=themes[i]
    art=scene(i,True)
    art.save(dest/'art.png')
    idle=Image.new('RGB',(480,480))
    ImageDraw.Draw(idle).arc((112,133,368,328),32,148,fill=accent,width=2)
    idle.save(dest/'ambient.png')
    for kind,w,h,sep in [('time',62,76,36),('calendar',20,23,14),('ambient_time',41,52,20)]:
        path=dest/kind
        path.mkdir(exist_ok=True)
        for n in range(10):
            im=Image.new('RGB',(w,h),bg if kind!='ambient_time' else 'black')
            g=number(i,n,w,h,kind)
            im.paste(g,(0,0),g)
            im.save(path/(str(n)+'.png'))
        im=Image.new('RGB',(sep,h),bg if kind!='ambient_time' else 'black')
        d=ImageDraw.Draw(im)
        if kind=='calendar':
            d.rectangle((3,10,10,12),fill=accent)
            im.save(path/'dash.png')
        else:
            r=sep//6
            for y in (h//3,h*2//3):
                d.ellipse((sep//2-r,y-r,sep//2+r,y+r),fill=accent if kind=='time' else '#94dfdd')
            im.save(path/'colon.png')
    render({str(f.relative_to(dest)):Image.open(f).convert('RGB') for f in dest.rglob('*.png')},datetime(2026,12,20,10,8),False).save(dest/'preview.png')
    return p,data
def render(assets,t,low):
    image=assets['ambient.png' if low else 'art.png'].copy()
    for name,x,y,text,sep in ([('ambient_time',148,212,t.strftime('%H:%M'),'colon')] if low else [('time',98,198,t.strftime('%H:%M'),'colon'),('calendar',193,292,t.strftime('%m-%d'),'dash')]):
        for n in text:
            tile=assets[name+'/'+(n if n.isdigit() else sep)+'.png']
            assert all((u-240)**2+(v-240)**2<238**2 for u in (x,x+tile.width) for v in (y,y+tile.height))
            image.paste(tile,(x,y))
            x+=tile.width
        assert x==480-(148 if low else 98 if name=='time' else 193)
    return image
def build(i,sdk):
    p,data=prepare(i)
    subprocess.run(['node','-e',bridge,str(sdk/'@zeppos/zeus-cli/private-modules/zeppos-app-utils/dist/modules/build.js'),str(p),str(data['app']['appId'])],check=True)
    zab=max((p/'dist').glob('*.zab'),key=lambda f:f.stat().st_mtime)
    with ZipFile(zab) as bundle:
        assert bundle.testzip() is None
        row,=json.loads(bundle.read('manifest.json'))['zpks']
        b=bundle.read(row['name'])
        assert md5(b).hexdigest()==row['md5']
    filename='norulab-'+sets[i]+'-gtr3pro.zip'
    with ZipFile(BytesIO(b)) as package:
        assert package.testzip() is None and set(package.namelist())=={'device.zip','app-side.zip'}
        device=package.read('device.zip')
    with ZipFile(BytesIO(device)) as z:
        assert z.testzip() is None
        cfg=json.loads(z.read('app.json'))
        assert cfg['app']['appId']==data['app']['appId'] and cfg['platforms']==data['targets']['gtr-3-pro']['platforms']
        assert cfg['permissions']==[] and z.read('assets/licence-chiffres.txt')==(root/'licence-chiffres.txt').read_bytes()
        assert z.read('app.bin') and z.read('watchface/index.bin')
        assert not any(n.endswith('.js') for n in z.namelist())
        decoded={}
        for f in (p/'assets/gtr-3-pro/images').rglob('*.png'):
            key=str(f.relative_to(p/'assets/gtr-3-pro/images'))
            raw=z.read('assets/images/'+key)
            assert raw[2]==2 and raw[16:18]==bytes([16,32]),(key,raw[:30])
            stride,height=unpack_from('<HH',raw,12)
            width,=unpack_from('<H',raw,22)
            im=Image.frombytes('RGB',(width,height),raw[18+raw[0]:],'raw','BGR;16',2*stride)
            src=Image.open(f).convert('RGB')
            from PIL import ImageChops,ImageStat
            if key=='preview.png':
                from PIL import ImageStat
                assert im.size==(324,324)
                assert max(ImageStat.Stat(ImageChops.difference(im,src.resize(im.size))).mean)<10
                continue
            assert src.size==im.size
            diff=ImageChops.difference(im,src)
            assert max(hi for lo,hi in diff.getextrema())<=24 and max(ImageStat.Stat(diff).mean)<=7,key
            decoded[key]=im
    (out/filename).write_bytes(b)
    return decoded,dict(file=filename,bytes=len(b),sha256=sha256(b).hexdigest(),localId=cfg['app']['appId'],assets=len(decoded))
if __name__=='__main__':
    report={}
    sheet=Image.new('RGB',(2500,1020),'#1c2433')
    disk=Image.new('L',(480,480))
    ImageDraw.Draw(disk).ellipse((0,0,479,479),fill=255)
    for i in range(5):
        decoded,entry=build(i,Path(sys.argv[1]).resolve())
        print(entry,flush=True)
        for low in (False,True):
            preview=render(decoded,datetime(2026,12,20,10,8),low)
            sheet.paste(preview,(10+i*500,10+500*int(low)),disk)
            t=datetime(2028,1,1)
            for unit,count in [('minutes',1440),('days',366)]:
                if low and unit=='days':continue
                seen=set()
                peak=0
                for j in range(count):
                    im=render(decoded,t+timedelta(**{unit:j}),low)
                    region=im.crop((148,212,332,264) if low else (98,198,382,315))
                    seen.add(sha256(region.tobytes()).digest())
                    if low:
                        peak=max(peak,region.width*region.height-region.convert('L').histogram()[0])
                assert len(seen)==count
                if low:
                    entry['peakLitPixels']=peak+480*480-decoded['ambient.png'].convert('L').histogram()[0]
                    assert entry['peakLitPixels']<17000
        report[sets[i]]=entry
    sheet.save(root/'gtr.png')
    (root/'gtr.json').write_text(json.dumps(report,indent=2))
