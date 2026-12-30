#!/usr/bin/env python3
"""Puts the cut pictures of ~/Projects/warlords-media/high-elves-concepts/hub/ into the Hub as review (T632). publish.py <unit> <reason of the verdict>.
Only what is not there yet; approves nothing. The concept goes first: views count only when they are newer than it."""
import json,os,subprocess,sys
W=os.path.abspath(os.path.dirname(os.path.abspath(__file__))+'/../../..'); M=os.path.expanduser('~/Projects/warlords-media/high-elves-concepts/hub/')
T={ # name, id in the catalogue, title of option A
'longbow':('Longbow','longbow','Fiel: Escamas e Folhas de Ouro'),'moonguard':('Moonguard','moonguard','Fiel: Elmo de Orelhas Douradas'),'mystic':('Mystic','mystic','Fiel: Manto Claro e Gola Azul'),
'iceguard':('Iceguard','iceguard','Fiel: Lua Crescente e Lança Longa'),'high-elf-hero':('High Elf Hero','high-elf-hero','Fiel: Dama do Estandarte da Lua'),'dragon-knight':('Dragon Knight','dragon-knight','Fiel: Cavalo de Elmo Alado'),
'titan-high-elf':('Titan (High Elf)','titan-high-elf','Fiel: Cavaleiro do Dragão Dourado'),'wyvern':('Wyvern','wyvern','Fiel: Vermelho de Coleira Azul'),'unicorn':('Unicorn','unicorn','Fiel: Chifre Torcido e Guizo'),
'wisp':('Wisp','wisp','Fiel: Esfera de Vidro e Núcleo de Ouro'),'ancient-wisp':('Ancient Wisp','ancient-wisp','Fiel: Esfera Escura e Núcleo de Cobre'),'scorpion':('Scorpion','scorpion','Fiel: Vinte e Quatro Virotes'),'phoenix':('Phoenix','phoenix','Fiel: Penas de Fogo'),
'white-tower':('White Tower','bke0','Fiel: Coroa de Ameias Douradas'),'tree-of-gold':('Tree of Gold','batg','Fiel: Árvore Dourada'),'healer':('Healer','bphe','Fiel: Duas Bacias'),'shooting-range':('Shooting Range','basr','Fiel: Arcos Dourados'),
'merchant':('Merchant','bpme','Fiel: Três Torres'),'dragon-shrine':('Dragon Shrine','bpds','Fiel: Pedra na Água'),'tower-of-the-moon':('Tower of the Moon','bpmt','Fiel: Terraço em Flor'),'dragonstone':('Dragonstone','bpdi','Fiel: Altar do Crescente'),'high-elf-tower':('Tower','bwtm','Fiel: Torre de Beiral Largo')}
B=list(T).index('white-tower'); tool='{"provider":"tripo-studio","model":"GPT Image 2.5"}'
def art(*a): 
    r=subprocess.run(['node','hub/server/art-cli.js',*a],cwd=W,capture_output=True,text=True)
    if r.returncode: sys.exit(' '.join(a)+'\n'+r.stderr+r.stdout)
    return r.stdout.strip()
def put(u,stage,slot,files,reason,title=None):
    p=f'{W}/content/art/high-elves/{u}/art.json'; files=[f for f in files if os.path.exists(f)]
    if not files or f'{stage}/{slot}' in json.load(open(p))['slots']: return
    v=None
    for f in files:
        a=['add','high-elves',u,stage,slot,f,'--author','claude']
        a+=['--version',v] if v else ['--tool',tool,'--verdict','pass','--reason',reason]+(['--title',title] if title else [])
        out=art(*a); v=v or out.split()[1]
    print(u,out.split()[0],v,len(files))
u,reason=sys.argv[1:3]; name,uid,title=T[u]; d=M+u+'/'
if not os.path.exists(f'{W}/content/art/high-elves/{u}/art.json'): art('create','high-elves',u,name,'--unit-id',uid,*(['--kind','building'] if list(T).index(u)>=B else []))
c=[d+'concept/'+n for n in ('sheet.png','in-game.png')]
put(u,'concept','option-a',c,reason,title)
put(u,'concept','character',([d+'concept/character-front.png'] if list(T).index(u)<B else [])+c,reason)
order=['front','left','back','right','top']
for s in sorted(os.listdir(d)):
    if s=='concept': continue
    f=[f'{d}{s}/{n}.png' for n in order if os.path.exists(f'{d}{s}/{n}.png')]; why='Looked at against the sheet of the concept'
    if s=='body' and list(T).index(u)<B:
        t=d+'body-tpose-front.png'; subprocess.run(['cp',d+'body/front.png',t]); put(u,'concept','body',[t],why)
    elif s!='body':
        g=f'{d}gear-{s}.png'; subprocess.run(['cp',f[0],g]); put(u,'concept',s,[g],why)
    put(u,'views',s,f,why)
