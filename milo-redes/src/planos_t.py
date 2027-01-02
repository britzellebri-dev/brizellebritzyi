"""Tiempos leídos de planos.py sin cargar Blender."""
import re,os,numpy as np
s=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'planos.py')).read()
DUR=[float(x) for x in re.findall(r'class P\d+\(Plano\):\s*\n\s*dur=([\d.]+)',s)]; INI=np.r_[0,np.cumsum([round(d*24)/24 for d in DUR])]
VOZ=eval(re.search(r'^VOZ=(dict\(.*\))$',s,re.M).group(1))
