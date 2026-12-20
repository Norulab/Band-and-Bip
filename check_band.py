from pathlib import Path
from PIL import Image,ImageDraw
from datetime import datetime,timedelta
from hashlib import sha256
import json
from band10 import sets
base=Path(__file__).parent
gallery=Image.new('RGB',(1160,1110),'#1c2832')
report={}
for index,slug in enumerate(sets):
    p=base/'band10'/slug
    src=json.loads((p/'layout.json').read_text())
    manifest=json.loads((p/'manifest.json').read_text())
    filename=manifest['output']+'.face'
    b=(p/'dist'/filename).read_bytes()
    assert b==(p/'dist'/(manifest['output']+'.bin')).read_bytes()
    folder=p/'unpacked'
    data=json.loads((folder/'layout.json').read_text())
    assert json.loads((folder/'manifest.json').read_text())['id']==manifest['id']
    report[slug]=dict(file=filename,bytes=len(b),sha256=sha256(b).hexdigest(),id=manifest['id'])
    for k,mode in enumerate(('normal','aod')):
        widgets=data[mode]['widgets']
        assert len(widgets)==(2 if k else 5)
        bg=Image.new('RGB',(212,520),'#000')
        if not k:
            bg=Image.open(folder/widgets[0]['asset']).convert('RGB')
            assert bg.size==(212,520)
        assets={}
        for w,original in zip(widgets,src[mode]['widgets']):
            if w['type']=='image':continue
            for key in ('x','y','source','digits','leadingZero','align','spacing'):
                assert w[key]==original[key]
            imgs=[Image.open(folder/f).convert('RGBA') for f in data['assets']['digitSets'][w['digitSet']]['digits']]
            assert len({im.tobytes() for im in imgs})==10
            assets[w['source']]=(imgs,w['x'],w['y'])
        def render(t):
            frame=bg.copy()
            for prop,(imgs,x,y) in assets.items():
                n=getattr(t,prop)
                for j,v in enumerate(divmod(n,10)):
                    im=imgs[v]
                    frame.paste(im,(x+(j-1)*im.width,y),im)
            return frame
        t=datetime(2028,1,1)
        samples={sha256(render(t+timedelta(minutes=i)).tobytes()).digest() for i in range(1440)}
        assert len(samples)==1440
        if not k:
            assert len({sha256(render(t+timedelta(days=i)).tobytes()).digest() for i in range(366)})==366
        preview=render(datetime(2026,12,20,10,8))
        mask=Image.new('L',preview.size,0)
        ImageDraw.Draw(mask).rounded_rectangle((0,0,211,519),radius=106,fill=255)
        gallery.paste(preview,(10+232*index,18+552*k),mask)
    print(slug,len(b),flush=True)
gallery.save(base/'band10.png')
(base/'band10.json').write_text(json.dumps(report,indent=2))
