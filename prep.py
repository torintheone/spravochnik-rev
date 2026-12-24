# input/*.html -> assets/: шрифт из файла вместо Google Fonts, light-dark() -> явные светлая/тёмная палитры
import json,re,sys,shutil,pathlib
R=pathlib.Path(__file__).parent; F=pathlib.Path(sys.argv[1]); O=R/'build/assets'
shutil.rmtree(O,ignore_errors=True); O.mkdir(parents=True)
HEAD="<script>try{var t=parent.document.documentElement.dataset.theme;if(t)document.documentElement.dataset.theme=t}catch(e){}\nif(!parent.Android)addEventListener('click',function(e){var a=e.target.closest&&e.target.closest('a[href^=http]');if(a){a.target='_blank';a.rel='noopener'}},true)</script>"
for p in sorted((R/'input').glob('*.html')):
    s=p.read_text('utf-8')
    s,n=re.subn(r'<link rel="stylesheet" href="https://fonts\.googleapis[^>]*>','<link rel="stylesheet" href="fonts.css">'+HEAD,s); assert n==1,p
    pat=r'(--[\w-]+):light-dark\((#\w+),(#\w+)\)'
    dark=';'.join(f'{a}:{c}' for a,b,c in re.findall(pat,s)); s=re.sub(pat,r'\1:\2',s)
    assert 'light-dark(' not in s and dark
    k=':root[data-theme=dark]{color-scheme:dark}'; assert s.count(k)==1
    s=s.replace(k,':root[data-theme=dark]{color-scheme:dark;'+dark+'}')
    # телефон: таблица «Ноги» влезает в 360 px
    if p.stem=='vsuzi': s=s.replace('</style></head>','@media(max-width:400px){th,td{font-size:12.5px;padding-inline:3px!important}}</style></head>',1)
    (O/p.name).write_text(s,'utf-8'); print(p.name,dark.count('#'),'цветов')
shutil.copy(R/'web/index.html',O)
css=''
for sub in('cyrillic','latin'):
    for w in(400,500,600,700):
        n=f'ibm-plex-sans-{sub}-{w}-normal.woff2'; shutil.copy(F/'files'/n,O/n)
        r=json.loads((F/'unicode.json').read_text())[sub]
        css+=f'@font-face{{font-family:"IBM Plex Sans";font-weight:{w};font-display:swap;src:url({n}) format("woff2");unicode-range:{r}}}\n'
(O/'fonts.css').write_text(css); shutil.copy(F/'LICENSE',O/'IBM-Plex-Sans-LICENSE.txt')
