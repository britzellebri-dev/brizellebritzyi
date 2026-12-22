s=open('prep.py').read();a=s.index("for k in ['bun0'");exec(s[:a])
im,m=R('lid');save('lidc',im,m)
im,m=R('f4.95');save('full',im,m)
o=cv2.imread('obj/full.png',-1);b,g,r=[o[...,i].astype(int) for i in range(3)]
z=np.zeros(o.shape[:2],bool);z[1300:1480,100:400]=1
n=((g>165)&(g-r>55)&(g-b>55)&z).astype('u1');n=cv2.dilate(cv2.morphologyEx(n,cv2.MORPH_OPEN,np.ones((11,11))),np.ones((21,21)))
o[...,3]=np.minimum(o[...,3],255-cv2.GaussianBlur(n*255,(0,0),3));cv2.imwrite('obj/full.png',o)
im,m=R('moj');save('moj',im,m)
o=cv2.imread('obj/moj.png',-1);h,w=o.shape[:2];o[:int(h*.243),int(w*.70):,3]=0;cv2.imwrite('obj/moj.png',o)
o=cv2.imread('obj/lidc.png',-1);o[1100:,:312,3]=0;cv2.imwrite('obj/lidc.png',o)
