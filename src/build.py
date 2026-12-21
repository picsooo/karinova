import re,os,html,json,shutil,subprocess
W='/home/claude/work/';OUT='/home/claude/site/'
DOM='https://karinova.net'
L=open(W+'b640552d-Contenu_site_karinova.docx.txt').read().split('\n')
RNG={'fr':(13,216),'en':(245,433),'ar':(454,641)}
SLUG={'fr':['','a-propos','secteurs','solutions','notre-approche','contact'],
      'en':['','about-us','industries','solutions','our-approach','contact'],
      'ar':['','about','sectors','solutions','our-approach','contact']}
KEYS=['home','about','sectors','solutions','approach','contact']
e=html.escape

def tok(line):
    m=re.match(r'#(Heading (\d)|Title)# (.*)',line)
    if m: return ('h'+(m.group(2) or '1'),m.group(3).strip())
    return ('p',line.strip())

def pages(lang):
    a,b=RNG[lang];out=[];cur=None
    for ln in L[a:b]:
        if not ln.strip():continue
        t=tok(ln)
        if t[0]=='h1':
            cur=[];out.append(cur);continue
        if cur is not None:cur.append(t)
    return out[:6]

BTN=re.compile(r'^(Boutons?|Buttons?|الزر|الأزرار|زر)\b[^:]*:')
SEO={}
def seo():
    t=html.unescape(open(W+'1684d6ef-SEO_SITE_KARINOVA.docm.txt').read())
    T=re.findall(r'^(?:Titre SEO ?:|SEO Title:|عنوان SEO:)(.+)$',t,re.M)
    D=re.findall(r'^(?:Méta-description ?:|Meta Description:|الوصف التعريفي:)(.+)$',t,re.M)
    assert len(T)==18 and len(D)==18,(len(T),len(D))
    for p in range(6):
        for k,lg in enumerate(['fr','en','ar']):
            SEO[(lg,p)]=(T[p*3+k].strip(),D[p*3+k].strip())
seo()

UI={
'en':dict(tag='Your Commercial Partner in Algeria',nav=['Home','About','Industries','Solutions','Approach','Contact'],cta='Contact us',sol='Our solutions',
  slides=[('Algeria & Business Environment','Your commercial office','in Algeria','Your Commercial Partner in Algeria'),('International Business','Connecting International Companies','with Algeria',''),('Commercial Development','Winning New Customers','in the Algerian Market',''),('Manufacturing & Products','Connecting Manufacturers','with the Algerian Market',''),('Business Relationships','Building Lasting','Business Relationships','')],
  welcome='Welcome',brand2='KARINOVA<br>Business Solutions',four=['Business<br>Development','Local<br>Representation','Client Relationship<br>Management','Strategic<br>Partnerships'],
  ind_ey='Industries we serve',ind_h='Three key industries',sol_ey='Tailored commercial support',sol_h='Our Solutions',from_='Starting from',discuss='Discuss this solution',solution='Solution',
  ap_ey='Our approach',ap_h='The KARINOVA 5P Method',band=('Building bridges','Driving growth'),ct_ey='Contact',more='Learn more',discover='Discover our solutions',
  tel='Telephone',mail='Email',addr='Address',city='Algiers, Algeria',rights='© KARINOVA Business Solutions — All rights reserved.',pp='Privacy Policy',ln='Legal Notice',sel='Select',
  ok='Thank you. Your enquiry has been sent.',ko='Your enquiry could not be sent. Please write to contact@karinova.net.',ready='Ready to grow your business in Algeria?'),
'fr':dict(tag='Votre partenaire commercial en Algérie',nav=['Accueil','À propos','Nos secteurs','Nos solutions','Notre approche','Contact'],cta='Contactez-nous',sol='Nos solutions',
  slides=[('Algérie & environnement des affaires','Votre bureau commercial','en Algérie','Votre partenaire commercial en Algérie'),('Commerce international','Relier les entreprises internationales','à l’Algérie',''),('Développement commercial','Conquérir de nouveaux clients','sur le marché algérien',''),('Fabrication & produits','Relier les fabricants','au marché algérien',''),('Relations d’affaires','Bâtir des relations d’affaires','durables','')],
  welcome='Bienvenue',brand2='KARINOVA<br>Business Solutions',four=['Développement<br>commercial','Représentation<br>locale','Gestion de la<br>relation client','Partenariats<br>stratégiques'],
  ind_ey='Nos secteurs d’intervention',ind_h='Trois grands secteurs',sol_ey='Un accompagnement commercial adapté',sol_h='Nos Solutions',from_='À partir de',discuss='Échanger sur cette solution',solution='Solution',
  ap_ey='Notre approche',ap_h='La Méthode KARINOVA — 5P',band=('Bâtir des ponts','Stimuler la croissance'),ct_ey='Contact',more='En savoir plus',discover='Découvrir nos solutions',
  tel='Téléphone',mail='E-mail',addr='Adresse',city='Alger, Algérie',rights='© KARINOVA Business Solutions — Tous droits réservés.',pp='Politique de confidentialité',ln='Mentions légales',sel='Sélectionner',
  ok='Merci. Votre demande a bien été envoyée.',ko='Votre demande n’a pas pu être envoyée. Merci d’écrire à contact@karinova.net.',ready='Prêt à développer votre activité en Algérie ?'),
'ar':dict(tag='شريككم التجاري في الجزائر',nav=['الرئيسية','من نحن','قطاعاتنا','حلولنا','منهجيتنا','اتصل بنا'],cta='اتصلوا بنا',sol='حلولنا',
  slides=[('الجزائر وبيئة الأعمال','مكتبكم التجاري','في الجزائر','شريككم التجاري في الجزائر'),('الأعمال الدولية','نربط الشركات الدولية','بالجزائر',''),('التطوير التجاري','استقطاب عملاء جدد','في السوق الجزائرية',''),('التصنيع والمنتجات','نربط المصنّعين','بالسوق الجزائرية',''),('العلاقات التجارية','بناء علاقات تجارية','مستدامة','')],
  welcome='مرحباً بكم',brand2='KARINOVA<br>Business Solutions',four=['تطوير<br>الأعمال','التمثيل<br>المحلي','إدارة علاقات<br>العملاء','شراكات<br>استراتيجية'],
  ind_ey='قطاعاتنا',ind_h='ثلاثة قطاعات رئيسية',sol_ey='مرافقة تجارية تناسب أهدافكم',sol_h='حلولنا',from_='ابتداءً من',discuss='ناقشوا هذا العرض معنا',solution='الحل',
  ap_ey='منهجيتنا',ap_h='منهجية كارينوفا 5P',band=('نبني الجسور','وندعم النمو'),ct_ey='اتصل بنا',more='اقرأ المزيد',discover='اكتشفوا حلولنا',
  tel='الهاتف',mail='البريد الإلكتروني',addr='العنوان',city='الجزائر العاصمة، الجزائر',rights='© KARINOVA Business Solutions — جميع الحقوق محفوظة.',pp='سياسة الخصوصية',ln='إشعار قانوني',sel='اختر',
  ok='شكراً لكم. تم إرسال طلبكم.',ko='تعذّر إرسال طلبكم. يرجى مراسلتنا على contact@karinova.net.',ready='هل أنتم مستعدون لتطوير أعمالكم في الجزائر؟'),
}
PHONE='+213 556 68 45 72';MAIL='contact@karinova.net'

def url(lg,p,full=False):
    s=SLUG[lg][p];u='/%s/%s'%(lg,s+'/' if s else '')
    return (DOM if full else '')+u

def head(lg,p):
    t,d=SEO[(lg,p)]
    alt=''.join('<link rel="alternate" hreflang="%s" href="%s">'%(x,url(x,p,True)) for x in ['fr','en','ar'])+'<link rel="alternate" hreflang="x-default" href="%s">'%url('en',p,True)
    fonts='family=Great+Vibes&family=Cormorant+Garamond:ital,wght@0,400;0,500;0,600;0,700;1,500;1,600&family=Inter:wght@300;400;500;600'
    if lg=='ar': fonts='family=Amiri:ital,wght@0,400;0,700;1,700&family=Tajawal:wght@400;500;700&family=Cormorant+Garamond:wght@400;600'
    return f'''<!DOCTYPE html>
<html lang="{lg}" dir="{'rtl' if lg=='ar' else 'ltr'}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(t)}</title>
<meta name="description" content="{e(d)}">
<link rel="canonical" href="{url(lg,p,True)}">
{alt}
<meta property="og:type" content="website"><meta property="og:site_name" content="KARINOVA Business Solutions"><meta property="og:title" content="{e(t)}"><meta property="og:description" content="{e(d)}"><meta property="og:url" content="{url(lg,p,True)}"><meta property="og:image" content="{DOM}/assets/s1.jpg"><meta property="og:locale" content="{ {'fr':'fr_FR','en':'en_GB','ar':'ar_DZ'}[lg] }">
<meta name="theme-color" content="#0A2C14">
<link rel="icon" href="/assets/mark.png">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?{fonts}&display=swap" rel="stylesheet">
<link rel="stylesheet" href="/assets/site.css?v=13">
</head>
<body class="{'home' if p==0 else 'inner'}">
'''

def header(lg,p):
    u=UI[lg]
    nav=''.join('<a%s href="%s">%s</a>'%(' class="on"' if i==p else '',url(lg,i),e(u['nav'][i])) for i in range(5))
    lgs=''.join('<a%s href="%s" hreflang="%s">%s</a>'%(' class="on"' if x==lg else '',url(x,p),x,x.upper()) for x in ['fr','en','ar'])
    return f'''<div class="top"><div class="wrap"><span>{e(u['tag'])}<i> &nbsp;·&nbsp; <b dir="ltr">{PHONE}</b></i></span><span class="lg">{lgs}</span></div></div>
<header class="hd"><div class="wrap">
<a class="brand" href="{url(lg,0)}"><span class="mk"><img src="/assets/mark.png" alt="KARINOVA Business Solutions" width="40" height="37"></span><span><b>KARINOVA</b><small>BUSINESS SOLUTIONS</small></span></a>
<nav class="nav">{nav}<a class="cta" href="{url(lg,5)}">{e(u['cta'])}</a></nav>
<button class="burger" aria-label="Menu"><i></i><i></i></button>
</div></header>
'''

def footer(lg):
    u=UI[lg]
    nav=''.join('<a href="%s">%s</a>'%(url(lg,i),e(u['nav'][i])) for i in range(6))
    return f'''<footer><div class="wrap">
<div class="fb"><b>KARINOVA</b><small>BUSINESS SOLUTIONS</small></div>
<div class="sg">{e(u['tag'])}</div>
<nav>{nav}</nav>
<div class="fc"><a href="mailto:{MAIL}">{MAIL}</a><span dir="ltr">{PHONE}</span><span>{e(u['city'])}</span></div>
<div class="cp"><span>{e(u['rights'])}</span></div>
</div></footer>
<script src="/assets/app.js?v=13" defer></script>
</body></html>'''

def orn(): return '<div class="orn rv d1"><i></i></div>'

def strip_num(s): return re.sub(r'^\d+\.\s*','',s)

def kv(s):
    m=re.match(r'^([^:：.]{2,70}?)\s*[:：]\s+(\S.+)$',s)
    return m.groups() if m else None

def render_blocks(items):
    """generic renderer -> html"""
    out=[];i=0;n=len(items)
    def flush_run(kind,run):
        if kind=='kv': out.append('<div class="kv rv">'+''.join('<div><b>%s</b><span>%s</span></div>'%(e(a),e(b)) for a,b in run)+'</div>')
        if kind=='li': out.append('<ul class="ck rv">'+''.join('<li>%s</li>'%e(x) for x in run)+'</ul>')
    while i<n:
        t,s=items[i]
        if t=='p' and BTN.match(s): i+=1;continue
        if t=='h3':
            m=re.match(r'^(\d)\.\s+([A-Z]{4,})\s[—–-]\s(.+)$',s)
            if m: out.append('<div class="stp rv"><i>0%s</i><h3 dir="ltr">%s</h3><p class="sd">%s</p></div>'%(m.group(1),e(m.group(2)),e(m.group(3))))
            else: out.append('<h3 class="rv">%s</h3>'%e(s))
            i+=1;continue
        if t=='p':
            if '€' in s or 'يورو' in s:
                nxt=items[i+1][1] if i+1<n and items[i+1][0]=='p' else ''
                price=s
                m=kv(s)
                if m and ('Prix' in m[0] or 'السعر' in m[0] or 'Price' in m[0]): price=m[1]
                mn=''
                if re.search(r'(minim|الدنيا)',nxt,re.I): mn=nxt;i+=1
                elif re.search(r'\.\s+.*minim',price,re.I):
                    a,b=price.split('. ',1);price=a+'.';mn=b
                out.append('<div class="price rv"><b>%s</b>%s</div>'%(e(price.rstrip('.')),('<small>%s</small>'%e(mn)) if mn else ''));i+=1;continue
            if (s.endswith(':') or s.endswith(' :')) and len(s)<60:
                out.append('<h4 class="rv">%s</h4>'%e(s.rstrip(' :')));i+=1;continue
            if kv(s):
                run=[]
                while i<n and items[i][0]=='p' and kv(items[i][1]) and '€' not in items[i][1] and 'يورو' not in items[i][1] and not BTN.match(items[i][1]):
                    run.append(kv(items[i][1]));i+=1
                if len(run)>=2: flush_run('kv',run)
                else: out.append('<p class="rv">%s</p>'%e(run[0][0]+' : '+run[0][1] if False else items[i-1][1]))
                continue
            # short list run
            def short(x): return x[0]=='p' and len(x[1])<125 and not kv(x[1]) and not BTN.match(x[1]) and '€' not in x[1] and 'يورو' not in x[1] and not x[1].endswith(':') and not x[1].endswith('?') and not x[1].endswith('؟')
            j=i;run=[]
            while j<n and short(items[j]): run.append(items[j][1]);j+=1
            need=3 if (out and out[-1].startswith('<h4')) else (4 if (out and out[-1].startswith('<h3')) else 99)
            if len(run)>=need:
                flush_run('li',run);i=j;continue
            out.append('<p class="rv">%s</p>'%e(s));i+=1;continue
        i+=1
    return '\n'.join(out)

def split_sections(items):
    secs=[];cur={'h':None,'items':[]}
    for t in items:
        if t[0]=='h2':
            if cur['h'] or cur['items']: secs.append(cur)
            cur={'h':t[1],'items':[]}
        else: cur['items'].append(t)
    if cur['h'] or cur['items']: secs.append(cur)
    return secs

PHI={1:1,2:4,3:3,4:5,5:2}
def cta_band(lg):
    u=UI[lg]
    return f'<section class="cta2"><div class="wrap"><div class="script rv">{e(u["ready"])}</div><div class="bts rv d1"><a class="b f" href="{url(lg,5)}">{e(u["cta"])}</a><a class="b g" href="{url(lg,3)}">{e(u["discover"])}</a></div></div></section>'

def inner(lg,p,items):
    u=UI[lg];title=u['nav'][p]
    cl=[];skip=False
    for t in items:
        if t[0]=='p' and BTN.match(t[1]): skip=t[1].rstrip().endswith(':');continue
        if skip and t[0]=='p' and len(t[1])<45: continue
        skip=False;cl.append(t)
    items=cl
    # drop a leading h2 that only repeats the page name; first plain line = lead
    lead=''
    if items and items[0][0]=='h2' and p!=5:
        if p in (1,2,3,4): title=items[0][1].capitalize() if lg!='ar' else items[0][1]
        items=items[1:]
    if items and items[0][0]=='p': lead=items[0][1];items=items[1:]
    if lg!='ar' and title.isupper(): title=title.capitalize()
    title=u['nav'][p] if p in (2,3,4) else title
    if p==1: title={'fr':'À propos de KARINOVA','en':'About KARINOVA','ar':'من نحن'}[lg]
    h=head(lg,p)+header(lg,p)
    h+=f'<main><div class="ph ph{PHI[p]}"><div class="wrap"><div class="ey">{e(u["tag"])}</div><h1>{e(title)}</h1>{"<p>"+e(lead)+"</p>" if lead else ""}</div></div>\n<div class="pg">'
    secs=split_sections(items);k=0
    for s in secs:
        k+=1
        sid=' id="s%d"'%k
        h+=f'<section{sid}><div class="wrap col">'
        if s['h']: h+='<h2 class="rv">%s</h2>%s'%(e(strip_num(s['h'])),orn())
        h+=render_blocks(s['items'])
        if p==3 and s['h'] and 'Solution' in s['h']: h+=f'<p class="rv"><a class="b f" href="{url(lg,5)}">{e(u["discuss"])}</a></p>'
        h+='</div></section>\n'
    h+='</div>'+cta_band(lg)+'</main>\n'+footer(lg)
    return h

def contact(lg,items):
    u=UI[lg]
    ps=[s for t,s in items if t=='p'];h2=[s for t,s in items if t=='h2'];h3=[s for t,s in items if t=='h3']
    lead=ps[0]
    # locate form fields: after the 5th p (lead + 4 contact lines) comes the 'fields' label
    idx=[i for i,s in enumerate(ps) if s.endswith(':') or s.endswith(' :')][0]
    f=ps[idx+1:idx+20];rest=ps[idx+20:]
    vals=[]
    for s in rest:
        if s.endswith(':') or s.endswith(' :'): continue
        m=re.match(r'^[^:]{3,45}:\s+(.+)$',s)
        vals.append(m.group(1) if m and len(vals)!=1 or (m and lg=='en') else s)
    ph,consent,submit=vals[0],vals[1],vals[2]
    def inp(label,name,typ='text',req=None):
        r=label.endswith('*');lab=label.rstrip('*')
        return f'<label>{e(lab)}{" *" if r else ""}<input type="{typ}" name="{name}"{" required" if r else ""}></label>'
    def sel(label,name,opts):
        return f'<label>{e(label.rstrip("*"))} *<select name="{name}" required><option value="">{e(u["sel"])}</option>'+''.join('<option>%s</option>'%e(o) for o in opts)+'</select></label>'
    form=f'''<form id="cform" class="rv d1" autocomplete="on" novalidate data-ok="{e(u['ok'])}" data-ko="{e(u['ko'])}">
<input type="text" name="hp_field" class="hp" tabindex="-1" autocomplete="off" aria-hidden="true"><input type="hidden" name="lang" value="{lg}">
<div class="two">{inp(f[0],'company')}{inp(f[1],'website')}</div>
<div class="two">{inp(f[2],'name')}{inp(f[3],'job')}</div>
<div class="two">{inp(f[4],'email','email')}{inp(f[5],'phone','tel')}</div>
<div class="two">{sel(f[6],'industry',f[7:11])}{sel(f[11],'enquiry',f[12:18])}</div>
<label>{e(f[18].rstrip('*'))} *<textarea name="message" rows="4" required placeholder="{e(ph)}"></textarea></label>
<label class="cs"><input type="checkbox" name="consent" required><span>{e(consent)}</span></label>
<button class="b f" type="submit">{e(submit)}</button>
<p class="ok" role="status"></p>
</form>'''
    h=head(lg,5)+header(lg,5)
    h+=f'''<main><div class="ph ph2"><div class="wrap"><div class="ey">{e(u['ct_ey'])}</div><h1>{e(h2[0].rstrip('.'))}</h1><p>{e(lead)}</p></div></div>
<section class="ct"><div class="wrap"><div>
<h2 class="rv">{e(h3[0])}</h2>{orn()}
<div class="inf rv d2"><div><span>{e(u['tel'])}</span><a dir="ltr" href="tel:{PHONE.replace(' ','')}">{PHONE}</a></div><div><span>{e(u['mail'])}</span><a href="mailto:{MAIL}">{MAIL}</a></div><div><span>{e(u['addr'])}</span>{e(u['city'])}</div></div>
</div>
<div><h2 class="rv">{e(h3[1])}</h2>{orn()}{form}</div>
</div></section></main>
'''+footer(lg)
    return h

ICONS=['<path d="M8 40V28M18 40V22M28 40V26M38 40V16M8 18l10-7 10 5 12-9M34 7h6v6"/>','<path d="M4 16l8-3 9 3 6-3 9 3 8-3v16l-6 2-9 8a3 3 0 0 1-4 0l-9-8-12-3zM21 16l-6 7a3 3 0 0 0 4 4l5-4 9 8"/>','<circle cx="24" cy="15" r="6"/><circle cx="9.5" cy="19" r="4.5"/><circle cx="38.5" cy="19" r="4.5"/><path d="M13 40v-5a11 11 0 0 1 22 0v5M3 38v-4a7 7 0 0 1 8-6.5M45 38v-4a7 7 0 0 0-8-6.5"/>','<path d="M14 8h20l9 11-19 22L5 19zM5 19h38M19 8l-4 11 9 22 9-22-4-11"/>']

def home(lg,P,variant=False):
    u=UI[lg]
    hp=[s for t,s in P[0] if not BTN.match(s)]
    paras=hp[2:5]
    # sectors
    sec=[];its=P[2]
    for i,(t,s) in enumerate(its):
        if t in('h2','h3') and re.match(r'^\d',s): sec.append((strip_num(s),its[i+1][1]))
    sec_intro=[s for t,s in its if t=='p'][1]
    # solutions
    sol=[];its=P[3]
    for i,(t,s) in enumerate(its):
        if t=='h2' and 'Solution' in s:
            name=s.replace('KARINOVA','').replace('Solution','').strip()
            j=i+1
            while its[j][0]!='p': j+=1
            tagl=its[j][1]
            price=next(x for tt,x in its[i:] if '€' in x or 'يورو' in x)
            num=re.search(r'\d[\d\s  ,.]*\d|\d+',price).group(0).replace(' ',' ').replace(' ',' ').strip(' .')
            k=[x for tt,x in its[i:]].index(price);after=[x for tt,x in its[i:]][k+1] if not re.search(r'minim',price.split(num)[-1],re.I) else price.split('. ',1)[1]
            mn=after
            m=kv(mn)
            sol.append((name,tagl,num,mn))
    sol_intro=[s for t,s in P[3] if t=='p'][1]
    # 5P
    five=[];its=P[4]
    for t,s in its:
        if t=='h3' and re.match(r'^\d\.\s+[A-Z]+',s):
            a,b=re.split(r'\s[—–-]\s',strip_num(s),maxsplit=1);five.append((a,b))
    ap_intro=next(s for i,(t,s) in enumerate(its) if t=='p' and i>0 and its[i-1][0]=='h2')
    ct=[s for t,s in P[5] if t=='h2'][0].rstrip('.');ct_lead=[s for t,s in P[5] if t=='p'][0]
    sl=''.join('<div class="sld s%d%s"></div>'%(i+1,' on' if i==0 else '') for i in range(5))
    tx=''
    for i,(a,b,c,d) in enumerate(u['slides']):
        H='h1' if i==0 else 'h2'
        tx+=f'<div class="stx{" on" if i==0 else ""}"><{H} class="ht">{e(b)}<em>{e(c)}</em></{H}></div>'
    def price_fmt(n): return {'en':'€'+n,'fr':n+' €','ar':n+' €'}[lg]
    HERO=f'''<div class="hero">{sl}<div class="panel">{tx}<div class="bts"><a class="b f" href="{url(lg,5)}">{e(u['cta'])}</a><a class="b o" href="{url(lg,3)}">{e(u['sol'])}</a></div></div>
<button class="arw pv" aria-label="Previous">&#8249;</button><button class="arw nx" aria-label="Next">&#8250;</button>
<div class="dots">{''.join('<button aria-label="Slide %d"%s></button>'%(i+1,' class="on"' if i==0 else '') for i in range(5))}</div></div>'''
    if variant: return HERO
    HERO=HERO.replace('<div class="hero">','<div class="hero fl">')
    h=head(lg,0)+header(lg,0)
    h+=f'''<main>
{HERO}
<section class="c" id="about"><div class="wrap">
<div class="ey rv">{e(u['welcome'])}</div><h2 class="rv d1" dir="ltr">{u['brand2']}</h2>{orn()}
{''.join('<p class="t rv d2">%s</p>'%e(x) for x in paras)}
<p class="rv d2 mt"><a class="b g" href="{url(lg,1)}">{e(u['more'])}</a></p>
<div class="four">{''.join('<div class="rv d%d"><svg viewBox="0 0 48 48" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round">%s</svg><b>%s</b></div>'%(i,ICONS[i],u['four'][i]) for i in range(4))}</div>
</div></section>
<section class="ind c" id="sectors"><div class="wrap">
<div class="ey rv">{e(u['ind_ey'])}</div><h2 class="script rv d1">{e(u['ind_h'])}</h2>{orn()}
<p class="t rv d2">{e(sec_intro.rstrip(' :'))}</p>
<div class="g3">{''.join('<a class="ic rv d%d" href="%s"><div class="rn">%s</div><h3>%s</h3><span></span><p>%s</p></a>'%(i,url(lg,2),['I','II','III'][i],e(a),e(b)) for i,(a,b) in enumerate(sec))}</div>
</div></section>
<section class="sol c" id="solutions"><div class="wrap">
<div class="ey rv">{e(u['sol_ey'])}</div><h2 class="script rv d1">{e(u['sol_h'])}</h2>{orn()}
<p class="t rv d2">{e(sol_intro)}</p>
<div class="pl">{''.join('<article class="pc rv d%d"><small>%s 0%d</small><h3 dir="ltr">%s</h3><p>%s</p><div class="pr"><em>%s</em><span dir="ltr">%s</span></div><div class="mn">%s</div><a class="b" href="%s#s%d">%s</a></article>'%(i,e(u['solution']),i+1,e(a),e(b),e(u['from_']),price_fmt(c),e(d.rstrip('.')),url(lg,3),i+2,e(u['discuss'])) for i,(a,b,c,d) in enumerate(sol))}</div>
</div></section>
<section class="c" id="approach"><div class="wrap">
<div class="ey rv">{e(u['ap_ey'])}</div><h2 class="rv d1">{e(u['ap_h'])}</h2>{orn()}
<p class="t rv d2">{e(ap_intro)}</p>
<div class="five">{''.join('<div class="fv rv d%d"><i>0%d</i><b dir="ltr">%s</b><p>%s</p></div>'%(i,i+1,e(a),e(b)) for i,(a,b) in enumerate(five))}</div>
<p class="rv mt"><a class="b g" href="{url(lg,4)}">{e(u['more'])}</a></p>
</div></section>
<div class="band"><div class="bp rv"><div class="script">{e(u['band'][0])}</div><p>{e(u['band'][1])}</p></div></div>
<section class="c hct"><div class="wrap">
<div class="ey rv">{e(u['ct_ey'])}</div><h2 class="rv d1">{e(ct)}</h2>{orn()}
<p class="t rv d2">{e(ct_lead)}</p>
<div class="inf rv d2"><div><span>{e(u['tel'])}</span><a dir="ltr" href="tel:{PHONE.replace(' ','')}">{PHONE}</a></div><div><span>{e(u['mail'])}</span><a href="mailto:{MAIL}">{MAIL}</a></div><div><span>{e(u['addr'])}</span>{e(u['city'])}</div></div>
<p class="rv mt"><a class="b f" href="{url(lg,5)}">{e(u['cta'])}</a></p>
</div></section>
</main>
'''+footer(lg)
    return h

EXTRA=open(W+'extra.css').read()
if os.path.exists(OUT): shutil.rmtree(OUT)
os.makedirs(OUT+'assets')
CSS=open(W+'base.css').read().replace('url(assets/','url(/assets/')+EXTRA
MAP={'#138465':'#17634A','#0E6F54':'#12533C','#0A5C45':'#0F4833','#128062':'#155C42','#0C6249':'#12533C','#094A38':'#0C3D2C','#0A4F3C':'#0E4531','#083F30':'#0A3527','rgba(8,70,52':'rgba(18,83,60','rgba(7,56,42':'rgba(18,83,60'}
for k,v in MAP.items(): CSS=re.sub(re.escape(k),v,CSS,flags=re.I)
MAP2={'#17634A':'#103D1F','#155C42':'#103D1F','#125A41':'#103D1F','#12533C':'#0A2C14','#0E4732':'#0A2C14','#0F4833':'#07200E','#0B3D2B':'#07200E','#0E4531':'#07200E','#0C3D2C':'#061A0B','#0A3324':'#061A0B','#0A3527':'#061A0B','rgba(18,83,60':'rgba(10,44,20'}
for k,v in MAP2.items(): CSS=re.sub(re.escape(k),v,CSS,flags=re.I)
open(OUT+'assets/site.css','w').write(CSS)
urls=[]
for lg in ['fr','en','ar']:
    P=pages(lg);assert len(P)==6,(lg,len(P))
    for p in range(6):
        if p==0: h=home(lg,P)
        elif p==5: h=contact(lg,P[5])
        else: h=inner(lg,p,P[p])
        d=OUT+url(lg,p).strip('/')+'/';os.makedirs(d,exist_ok=True)
        open(d+'index.html','w').write(h);urls.append(url(lg,p,True))
open(OUT+'index.html','w').write('<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>KARINOVA Business Solutions</title><meta http-equiv="refresh" content="0;url=/en/"><link rel="canonical" href="%s/en/"><script>location.replace("/en/")</script></head><body><a href="/en/">KARINOVA Business Solutions</a></body></html>'%DOM)
open(OUT+'sitemap.xml','w').write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+''.join('<url><loc>%s</loc></url>\n'%x for x in urls)+'</urlset>\n')
open(OUT+'robots.txt','w').write('User-agent: *\nAllow: /\nSitemap: %s/sitemap.xml\n'%DOM)
open(OUT+'.htaccess','w').write('''DirectoryIndex index.html
RewriteEngine On
RewriteCond %{HTTPS} off
RewriteRule ^ https://%{HTTP_HOST}%{REQUEST_URI} [L,R=301]
RewriteRule ^$ /en/ [L,R=302]
RewriteRule ^(v2|v2-or|v1)\\.html$ /en/ [L,R=302]
<IfModule mod_headers.c>
<FilesMatch "\\.(html|php)$">
Header set Cache-Control "no-cache, no-store, must-revalidate"
Header set X-Accel-Expires "0"
</FilesMatch>
</IfModule>
<IfModule mod_expires.c>
ExpiresActive On
ExpiresByType image/jpeg "access plus 30 days"
ExpiresByType image/png "access plus 30 days"
ExpiresByType text/css "access plus 7 days"
ExpiresByType application/javascript "access plus 7 days"
</IfModule>
''')
shutil.copy(W+'send.php',OUT+'send.php')
# page motifs retiree (modele 4 retenu)
os.makedirs(OUT+'motifs',exist_ok=True);shutil.copy(W+'motifs2.out.html',OUT+'motifs/index.html');shutil.copytree(W+'motifs2_assets',OUT+'assets/motifs')

for f in ['mark.png','pat.png','pat4.jpg','path.png']+['s%d.jpg'%i for i in range(1,6)]+['s%dm.jpg'%i for i in range(1,6)]:
    shutil.copy('/home/claude/karinova/assets/'+f,OUT+'assets/'+f)
shutil.copy(W+'app.site.js',OUT+'assets/app.js')
print('built',len(urls))
