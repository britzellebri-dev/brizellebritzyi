"""Pone la voz de Bri sobre un video ya montado.
Uso: python3 voz.py entregas/Barracuda_X_Textos_9x16.mp4 voz.m4a [segundo_de_inicio] -> ..._Voz_9x16.mp4
Limpia graves y ruido, nivela, y baja el sonido real solo mientras ella habla."""
import sys,subprocess
v,a=sys.argv[1:3]; t=int(float(sys.argv[3])*1000) if len(sys.argv)>3 else 0
f=(f"[1:a]aresample=48000,aformat=channel_layouts=stereo,highpass=f=85,afftdn=nr=10:nf=-45,acompressor=threshold=-20dB:ratio=3:attack=8:release=120,"
   f"loudnorm=I=-15:TP=-2,aresample=48000,adelay={t}|{t},apad,asplit[k][vz];"
   "[0:a][k]sidechaincompress=threshold=0.02:ratio=6:attack=40:release=450[b];[b][vz]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-14:TP=-1.5,aresample=48000,alimiter=limit=0.75:level=false[o]")
subprocess.run(["ffmpeg","-v","error","-y","-i",v,"-i",a,"-filter_complex",f,"-map","0:v","-map","[o]","-c:v","copy","-c:a","aac","-b:a","192k","-movflags","+faststart",v.replace("_Textos_","_Voz_").replace("_Limpia_","_Voz-limpia_")],check=True)
