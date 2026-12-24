# Веб-версия в docs/ для GitHub Pages. Запуск: python3 build_web.py <папка @fontsource/ibm-plex-sans>
import hashlib,json,pathlib,shutil,subprocess,sys
R=pathlib.Path(__file__).parent; D=R/'docs'
subprocess.run([sys.executable,str(R/'prep.py'),sys.argv[1]],check=True)
shutil.rmtree(D,ignore_errors=True); shutil.copytree(R/'build/assets',D)
for p in (R/'web/icons').glob('*.png'): shutil.copy(p,D)
shutil.copy(R/'web/manifest.webmanifest',D); (D/'.nojekyll').touch()
p=D/'index.html'; s=p.read_text('utf-8')
s=s.replace('<link rel="stylesheet" href="fonts.css">','''<link rel="stylesheet" href="fonts.css">
<link rel="manifest" href="manifest.webmanifest"><link rel="icon" href="icon-192.png"><link rel="apple-touch-icon" href="apple-touch-icon.png">
<meta name="description" content="Показания, осложнения и ВСУЗИ: справочник эндоваскулярного хирурга"><meta name="apple-mobile-web-app-title" content="РЭВ">''',1)
s=s.replace("applyTheme();show(A?","if('serviceWorker' in navigator)navigator.serviceWorker.register('sw.js').catch(()=>{});\napplyTheme();show(A?",1)
assert 'manifest.webmanifest' in s and 'serviceWorker' in s
p.write_text(s,'utf-8')
fs=sorted(f.name for f in D.iterdir() if not f.name.startswith('.'))
v=hashlib.sha256(b''.join(n.encode()+(D/n).read_bytes() for n in fs)+(R/'web/sw.js').read_bytes()).hexdigest()[:10]
(D/'sw.js').write_text((R/'web/sw.js').read_text('utf-8').replace('rev-VERSION','rev-'+v).replace('/*FILES*/[]',json.dumps(['./']+fs)),'utf-8')
print('docs:',len(fs),'файлов, кэш rev-'+v)
