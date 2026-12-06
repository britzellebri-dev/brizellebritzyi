"""Voice: edge-tts (es-DO-RamonaNeural) per line -> vo/<id>.wav (48 kHz mono, silences trimmed) + word times from
edge-tts WordBoundary events. Writes lines.json with absolute start times on the film's timeline (GAP after each line)."""
import json, asyncio, subprocess, edge_tts
SCR = '/tmp/claude-0/s/821358344727/scratchpad'
GAP = {'v01':1.0,'v02':.35,'v03':.3,'v04':.3,'v05':.3,'v06':.55,'v07':.3,'v08':.3,'v09':.6,'v10':.8,'v11':.9,'v12':.7,'v13':0}
Ls = json.load(open('lines.json'))
async def synth(L):
    c = edge_tts.Communicate(L['text'], 'es-DO-RamonaNeural', rate=L['rate'], boundary='WordBoundary')
    audio, wb = b'', []
    async for ch in c.stream():
        if ch['type'] == 'audio': audio += ch['data']
        elif ch['type'] == 'WordBoundary': wb.append((ch['offset'] / 1e7, (ch['offset'] + ch['duration']) / 1e7, ch['text']))
    open(f'{SCR}/x.mp3', 'wb').write(audio); return wb
t = .25
for L in Ls:
    wb = asyncio.run(synth(L))
    af = 'silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse,apad=pad_dur=0.05'
    subprocess.run(['ffmpeg','-v','error','-y','-i',f'{SCR}/x.mp3','-af',af,'-ar','48000','-ac','1',f"vo/{L['id']}.wav"], check=True)
    L['dur'] = round(float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f"vo/{L['id']}.wav"])), 3)
    lead = wb[0][0] - .02
    L['start'] = round(t, 3)
    L['words'] = [{'w': w, 's': round(t + a - lead, 3), 'e': round(t + b - lead, 3)} for a, b, w in wb]
    print(L['id'], L['start'], L['dur'], len(wb), 'words')
    t += L['dur'] + GAP[L['id']]
json.dump(Ls, open('lines.json', 'w'), ensure_ascii=False, indent=1)
open('film/timeline.js', 'w').write('window.TL = ' + json.dumps({L['id']: {'start': L['start'], 'dur': L['dur'], 'words': L['words']} for L in Ls}, ensure_ascii=False) + f';\nwindow.DUR = {round(t + 2.4, 2)};\n')
print('END', round(t, 2))
