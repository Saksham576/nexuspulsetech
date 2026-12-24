import sys,glob; from PIL import Image,ImageDraw
n=sys.argv[1]; c=int(sys.argv[2]); fs=sys.argv[3:]; ps=[f'/tmp/c/out/{n}/{int(f):04d}.jpg' for f in fs] if fs else sorted(glob.glob(f'/tmp/c/out/{n}/*.jpg'))
im=[Image.open(p) for p in ps]; w=1900//c; h=int(w*im[0].height/im[0].width); S=Image.new('RGB',(w*c,h*((len(im)+c-1)//c)))
for i,(p,a) in enumerate(zip(ps,im)): S.paste(a.resize((w,h)),(i%c*w,i//c*h)); ImageDraw.Draw(S).text((i%c*w+5,i//c*h+4),p[-8:-4],fill='white')
S.save(f'/tmp/c/out/s_{n}.jpg',quality=88)
