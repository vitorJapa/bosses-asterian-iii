"""Envia ao GitHub so os dados de site/ (nunca codigo). uso: python enviar.py"""
import subprocess as s,os,json
os.chdir(os.path.dirname(os.path.abspath(__file__)))
F=['site/'+x+'.json' for x in ('projecao','mundos','meta','eventos')]
g=lambda *a:s.run(['git',*a],check=True,capture_output=True,text=True,encoding='utf8').stdout.strip()
assert g('branch','--show-current')=='main','fora da branch main'
for f in F: json.load(open(f,encoding='utf8'))
g('add','--',*F)
if s.run(['git','diff','--cached','--quiet']).returncode:
    g('commit','-m','Atualiza os dados até '+json.load(open('site/meta.json',encoding='utf8'))['rt'],'--',*F)
g('pull','--rebase','--autostash','origin','main'); g('push','origin','main')
print('OK. Enviado:',g('log','-1','--format=%h %s'))
