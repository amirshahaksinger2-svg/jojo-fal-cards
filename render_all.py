import json,os,sys,math,gzip,base64,glob
from PIL import Image,ImageDraw,ImageFont
W,H=768,1248
FB=os.environ.get('FONT_BOLD','guide/Vazirmatn-Bold.ttf')
FR=os.environ.get('FONT_REG','guide/Vazirmatn-Regular.ttf')
COLORS={'h':((123,63,168),(61,26,94)),'q':((23,122,91),(7,61,46)),'a':((39,84,143),(16,42,77)),
'mspring':((46,139,110),(18,63,51)),'msummer':((199,123,30),(94,56,8)),'mautumn':((168,84,42),(77,36,16)),'mwinter':((58,110,168),(22,40,63))}
MONTHS=['فروردین','اردیبهشت','خرداد','تیر','مرداد','شهریور','مهر','آبان','آذر','دی','بهمن','اسفند']
SEASONS=[('mspring','بهار'),('msummer','تابستان'),('mautumn','پاییز'),('mwinter','زمستان')]
_cache={}
def bg(kind):
    if kind in _cache: return _cache[kind].copy()
    top,bottom=COLORS[kind]; im=Image.new('RGB',(W,H),bottom); px=im.load()
    for y in range(H):
        for x in range(0,W,4):
            f=max(0,1-math.hypot(x-W/2,y)/(H*0.72))
            c=tuple(int(b+(t-b)*f) for t,b in zip(top,bottom))
            for dx in range(4): px[x+dx,y]=c
    _cache[kind]=im; return im.copy()
def wrap(d,text,font,maxw):
    lines=[]
    for para in str(text).split('\n'):
        words=para.split(); cur=''
        for w in words:
            t=(cur+' '+w).strip()
            if d.textlength(t,font=font)<=maxw: cur=t
            else:
                if cur: lines.append(cur)
                cur=w
        if cur: lines.append(cur)
    return lines
def center(d,y,text,font,fill,lh=None,maxw=650):
    for line in wrap(d,text,font,maxw):
        w=d.textlength(line,font=font)
        d.text(((W-w)/2,y),line,font=font,fill=fill,direction='rtl'); y+=lh or int(font.size*1.7)
    return y
def fit(t,n): return t if len(t)<=n else t[:n].rsplit(' ',1)[0]+'…'
def card(kind,kicker,title,sub,body,meaning,src,out,body_size=32):
    im=bg(kind); d=ImageDraw.Draw(im,'RGBA')
    d.rectangle([2,2,W-3,H-3],outline=(201,162,75),width=5)
    d.rounded_rectangle([14,14,W-15,H-15],radius=20,outline=(201,162,75,165),width=2)
    y=center(d,48,kicker,ImageFont.truetype(FR,23),(242,212,146))
    y=center(d,y+4,title,ImageFont.truetype(FB,47),(255,255,255))
    y=center(d,y+2,sub,ImageFont.truetype(FR,24),(255,255,255))
    font=ImageFont.truetype(FB,body_size)
    lines=wrap(d,body,font,650); lh=int(body_size*1.85)
    if len(lines)*lh>500: lh=int(500/len(lines))
    y0=max(285,(800-len(lines)*lh)//2+110)
    for line in lines:
        w=d.textlength(line,font=font)
        d.text(((W-w)/2,y0),line,font=font,fill=(255,255,255),direction='rtl'); y0+=lh
    d.rounded_rectangle([W/2-56,810,W/2+56,814],radius=2,fill=(201,162,75))
    d.rounded_rectangle([54,840,W-54,1132],radius=18,fill=(255,255,255,33),outline=(255,255,255,51),width=2)
    yy=862; mf=ImageFont.truetype(FR,23)
    mlines=wrap(d,meaning,mf,600)
    while len(mlines)>6:
        meaning=meaning.rsplit(' ',1)[0].rstrip('،؛')+'…'
        mlines=wrap(d,meaning,mf,600)
    for line in mlines:
        w=d.textlength(line,font=mf)
        d.text((W-84-w,yy),line,font=mf,fill=(255,255,255),direction='rtl'); yy+=42
    center(d,1155,src,ImageFont.truetype(FR,21),(255,255,255))
    im.resize((640,1040)).save(out,quality=62,optimize=True) if im.size!=(640,1040) else im.save(out,quality=62,optimize=True)
def main():
    b=''.join(open(f).read() for f in sorted(glob.glob(sys.argv[1])))
    data=json.loads(gzip.decompress(base64.b64decode(b)))
    outdir=sys.argv[2]; os.makedirs(outdir,exist_ok=True); n=0
    for item in data['pool']:
        k=item['kind']
        if k=='h':
            cs=json.loads(item['body'])[:5]
            body='\n'.join(h for c in cs for h in c)
            card('h','جوجو · فال تصویری','فال حافظ',item['title'],body,'تعبیر فال: '+fit(item['extra'],460),'منبع: گنجور · دیوان حافظ',f"{outdir}/{item['pkey']}_pic2.jpg",30)
        elif k=='q':
            a=json.loads(item['body'])
            card('q','جوجو · پیام قرآنی','پیام قرآن',item['title'],a['ar']+'\n'+fit(a['fa'],350),'پیام آیه: '+fit(item['extra'],420),'ترجمه فارسی مکارم شیرازی · پیام تأملی است، نه حکم قطعی',f"{outdir}/quran_{a['s']}_{a['a']}_pic2.jpg",32)
        else:
            card('a','جوجو · فال اسلامی','فال انبیا',item['title'],item['body'],'پیام فال: '+item['extra'],'فال انبیا · متن سنتی',f"{outdir}/anbia-pool_{item['id']}_pic2.jpg",30)
        n+=1
    for item in data['month']:
        m=item['month']; kind,label=SEASONS[(m-1)//3]
        card(kind,'جوجو · فال ماهانه','فال '+MONTHS[m-1],'ماه '+MONTHS[m-1]+' · '+label,item['text'],'پیام ماه: این فال مخصوص توست و برایت تکرار نمی‌شود ✨','فال ماهانه جوجو · هر بار یک فال تازه',f"{outdir}/monthpool_{item['id']}_pic2.jpg",30)
        n+=1
    print('rendered',n)
if __name__=='__main__': main()
