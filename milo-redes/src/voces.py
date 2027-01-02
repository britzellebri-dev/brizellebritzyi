"""Genera vo/<id>.wav + vo/words.json con edge-tts. Si existe vo/bri/<id>.wav (voz grabada), la mezcla usa esa."""
import asyncio,json,os,subprocess,edge_tts
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'); O=R+'/vo'; os.makedirs(O,exist_ok=True)
L=json.load(open(R+'/lines.json')); W={}
async def one(l):
    c=edge_tts.Communicate(l['text'],l['voice'],rate=l['rate'],pitch=l['pitch'],boundary='WordBoundary'); b=b''; w=[]
    async for x in c.stream():
        if x['type']=='audio': b+=x['data']
        elif x['type']=='WordBoundary': w.append([x['text'],x['offset']/1e7,(x['offset']+x['duration'])/1e7])
    p=f"{O}/{l['id']}"; open(p+'.mp3','wb').write(b); subprocess.run(['ffmpeg','-y','-loglevel','error','-i',p+'.mp3','-ar','48000','-ac','1',p+'.wav'],check=True); os.remove(p+'.mp3'); W[l['id']]=w
async def main(): await asyncio.gather(*[one(l) for l in L])
asyncio.run(main()); json.dump(W,open(O+'/words.json','w'),ensure_ascii=False,indent=0)
for l in L: print(l['id'],round(W[l['id']][0][1],2),round(W[l['id']][-1][2],2),l['text'])
