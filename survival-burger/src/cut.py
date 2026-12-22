import onnxruntime as ort,numpy as np,cv2,sys,os
o=ort.SessionOptions();o.intra_op_num_threads=3
s=ort.InferenceSession('models/isnet.onnx',o,providers=['CPUExecutionProvider'])
n=s.get_inputs()[0].name
os.makedirs('mk',exist_ok=True); T=[]
for k in sys.argv[1:]:
    p=f'st/{k}.png'; im=cv2.imread(p); h,w=im.shape[:2]
    x=cv2.resize(cv2.cvtColor(im,cv2.COLOR_BGR2RGB),(1024,1024),interpolation=cv2.INTER_AREA).astype('f4')
    x=x/x.max()-.5
    y=s.run(None,{n:x.transpose(2,0,1)[None]})[0][0,0]; y=(y-y.min())/(y.max()-y.min())
    m=cv2.resize(y,(w,h),interpolation=cv2.INTER_CUBIC).clip(0,1)
    cv2.imwrite(f'mk/{k}.png',(m*255).astype('u1'))
    v=im*m[...,None]+np.array([200,60,200])*(1-m[...,None]); a=cv2.resize(im,(230,410));b=cv2.resize(v.astype('u1'),(230,410)); T.append(np.vstack([a,b]))
cv2.imwrite('mk/sheet.jpg',np.hstack(T))
