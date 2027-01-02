"""titulo.ass (solo título) y subtitulos.ass (título + subtítulos por frases cortas)"""
import json,os; import planos_t as T
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'); W=json.load(open(R+'/vo/words.json')); L={l['id']:l for l in json.load(open(R+'/lines.json'))}
ts=lambda t:f'{int(t//3600)}:{int(t%3600//60):02d}:{t%60:05.2f}'
H='''[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Narr,Poppins SemiBold,58,&H00FFFFFF,&H00FFFFFF,&H00261A12,&H78000000,0,0,0,0,100,100,0,0,1,5,2,2,90,90,400,1
Style: Milo,Poppins SemiBold,62,&H007FE3FF,&H00FFFFFF,&H00261A12,&H78000000,0,0,0,0,100,100,0,0,1,5,2,2,90,90,400,1
Style: Otros,Poppins SemiBold,58,&H00F4D9A8,&H00FFFFFF,&H00261A12,&H78000000,0,0,0,0,100,100,0,0,1,5,2,2,90,90,400,1
Style: T1,Poppins SemiBold,210,&H00FFFFFF,&H00FFFFFF,&H004A7F2F,&H64000000,0,0,0,0,100,100,6,0,1,9,4,8,40,40,150,1
Style: T2,Poppins SemiBold,54,&H00FFFFFF,&H00FFFFFF,&H00261A12,&H64000000,0,0,0,0,100,100,0,0,1,5,2,8,40,40,400,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
'''
t=[f"Dialogue: 1,{ts(.35)},{ts(4.3)},T1,,0,0,0,,{{\\fad(0,300)\\fscx40\\fscy40\\t(0,260,0.6,\\fscx106\\fscy106)\\t(260,400,\\fscx100\\fscy100)}}MILO",
   f"Dialogue: 1,{ts(.85)},{ts(4.3)},T2,,0,0,0,,{{\\fad(350,300)}}El día que desaparecieron\\Nlas redes sociales"]
s=[]
for i,(p,st) in T.VOZ.items():
    w=W[i]; tk=L[i]['text'].split(); tk=tk if len(tk)==len(w) else [x[0] for x in w]; o=T.INI[p]+st; g=[[]]; 
    for k,x in zip(tk,w):
        g[-1].append((k,x)); n=sum(len(a)+1 for a,_ in g[-1])
        if k[-1] in '.?!…:' or n>24 or (k[-1]==',' and n>14): g.append([])
    g=[q for q in g if q]
    if len(g)>1 and len(g[-1])==1 and len(g[-1][0][0])<9: z=g.pop(); g[-1]+=z
    sty='Narr' if L[i]['who']=='narr' else 'Milo' if L[i]['who']=='milo' else 'Otros'
    for a,q in enumerate(g):
        e=g[a+1][0][1][1] if a+1<len(g) else q[-1][1][2]+.35; s.append(f"Dialogue: 0,{ts(o+q[0][1][1]-.04)},{ts(o+e-.04)},{sty},,0,0,0,,{{\\fscx88\\fscy88\\t(0,90,\\fscx100\\fscy100)}}{' '.join(k for k,_ in q)}")
open(R+'/titulo.ass','w').write(H+'\n'.join(t)+'\n'); open(R+'/subtitulos.ass','w').write(H+'\n'.join(t+s)+'\n'); print('\n'.join(x.split('}')[-1] for x in s))
