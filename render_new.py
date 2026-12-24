import json,sys,os
from render_all import card,fit,MONTHS,SEASONS
items=json.load(open(sys.argv[1],encoding='utf-8'))
outdir='cards'; os.makedirs(outdir,exist_ok=True); n=0
for item in items:
    if item.get('type')=='month':
        m=item['month']; kind,label=SEASONS[(m-1)//3]
        card(kind,'جوجو · فال ماهانه','فال '+MONTHS[m-1],'ماه '+MONTHS[m-1]+' · '+label,item['text'],'پیام ماه: این فال مخصوص توست و برایت تکرار نمی‌شود ✨','فال ماهانه جوجو · هر بار یک فال تازه',f"{outdir}/monthpool_{item['id']}_pic2.jpg",30)
    elif item['kind']=='h':
        cs=json.loads(item['body'])[:5]
        body='\n'.join(h for c in cs for h in c)
        card('h','جوجو · فال تصویری','فال حافظ',item['title'],body,'تعبیر فال: '+fit(item['extra'],460),'منبع: گنجور · دیوان حافظ',f"{outdir}/{item['pkey']}_pic2.jpg",30)
    elif item['kind']=='q':
        a=json.loads(item['body'])
        card('q','جوجو · پیام قرآنی','پیام قرآن',item['title'],a['ar']+'\n'+fit(a['fa'],350),'پیام آیه: '+fit(item['extra'],420),'ترجمه فارسی مکارم شیرازی · پیام تأملی است، نه حکم قطعی',f"{outdir}/quran_{a['s']}_{a['a']}_pic2.jpg",32)
    else:
        card('a','جوجو · فال اسلامی','فال انبیا',item['title'],item['body'],'پیام فال: '+item['extra'],'فال انبیا · متن سنتی',f"{outdir}/anbia-pool_{item['id']}_pic2.jpg",30)
    n+=1
print('rendered new',n)
