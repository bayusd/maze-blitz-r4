import os,sys
T=bytes.maketrans(b'#\n.SE',b'00111')
REV=bytes.fromhex('008040c020a060e0109050d030b070f0088848c828a868e8189858d838b878f8048444c424a464e4149454d434b474f40c8c4ccc2cac6cec1c9c5cdc3cbc7cfc028242c222a262e2129252d232b272f20a8a4aca2aaa6aea1a9a5ada3aba7afa068646c626a666e6169656d636b676f60e8e4ece2eae6eee1e9e5ede3ebe7efe018141c121a161e1119151d131b171f1098949c929a969e9199959d939b979f9058545c525a565e5159555d535b575f50d8d4dcd2dad6ded1d9d5ddd3dbd7dfd038343c323a363e3139353d333b373f30b8b4bcb2bab6beb1b9b5bdb3bbb7bfb078747c727a767e7179757d737b777f70f8f4fcf2faf6fef1f9f5fdf3fbf7fff')
def revbits(op,L):
	n=(L+7)//8
	return int.from_bytes(op.to_bytes(n,'little')[::-1].translate(REV),'little')>>(n*8-L)
_P=None
_PS='''def portal(op,s,e,W):
	Jv=op&(op>>W|op<<W);Jh=op&(op>>1|op<<1);P=(Jv&Jh)|s|e
	tn=P.bit_count();opc=op.bit_count()
	if tn>900 or tn*8>=opc:return None
	nb=(op.bit_length()+7)//8;Pb=P.to_bytes(nb,'little');offs=[]
	for bi,bv in enumerate(Pb):
		while bv:
			l=bv&-bv;bv^=l;offs.append(bi*8+l.bit_length()-1)
	n=len(offs);si=offs.index(s.bit_length()-1);ei=offs.index(e.bit_length()-1)
	adj=[[] for _ in range(n)];opb=op.to_bytes(nb,'little');hm={}
	for i in range(n-1):
		o1=offs[i];o2=offs[i+1]
		if o1//W==o2//W:
			dd=o2-o1;m=hm.get(dd)
			if m is None:m=(1<<(dd+1))-1;hm[dd]=m
			if int.from_bytes(opb[o1>>3:(o2>>3)+1],'little')>>(o1&7)&m==m:
				adj[i].append((i+1,dd));adj[i+1].append((i,dd))
	VRb=[];vm=op;VRb.append(vm.to_bytes(nb,'little'))
	for k in range(1,7):
		vm=vm&(vm>>((1<<(k-1))*W));VRb.append(vm.to_bytes(nb,'little'))
	cols={}
	for i,o in enumerate(offs):cols.setdefault(o%W,[]).append(i)
	for ixs in cols.values():
		for a,b in zip(ixs,ixs[1:]):
			o1=offs[a];o2=offs[b];rows=(o2-o1)//W;ln=rows+1;cur=o1;ok=True;k=0
			while ln:
				if ln&1:
					vb=VRb[k]
					if not (vb[cur>>3]>>(cur&7))&1:ok=False;break
					cur+=(1<<k)*W
				ln>>=1;k+=1
			if ok:adj[a].append((b,rows));adj[b].append((a,rows))
	dist=[opc+1]*n;dist[si]=0;bk=[0]*128;bk[0]=1<<si;slots=1;d=0
	while slots:
		s0=d&127;m=slots>>s0
		if m:d+=(m&-m).bit_length()-1
		else:d+=128-s0+(slots&-slots).bit_length()-1
		sl=d&127;slots^=1<<sl;b=bk[sl];bk[sl]=0
		while b:
			l=b&-b;b^=l;i=l.bit_length()-1
			if dist[i]!=d:continue
			if i==ei:return d
			for j,w in adj[i]:
				nd=d+w
				if nd<dist[j]:dist[j]=nd;bk[nd&127]|=1<<j;slots|=1<<(nd&127)
	return -1'''
def portal(op,s,e,W):
	global _P
	if _P is None:
		ns={};exec(_PS,ns);_P=ns['portal']
	return _P(op,s,e,W)
def bfs(opu,sb,tb,W,p,pfwd,cap=0):
	f=1<<sb;af=opu&~f;d=0
	if cap:
		while d<cap:
			f=(f<<1|f>>1|f<<W|f>>W)&af;d+=1
			if (d&1)==p and f>>tb&1:return d
			if not f:return -1
			af^=f
			if f.bit_count()>12:return None
		return -2
	base=0;low=0;tpos=tb;lm=(1<<(9*W))-1;stall=0;bc=0;pd=pfwd is None
	while f:
		if base and f&lm:
			af=low|(af<<base);f<<=base;tpos+=base;base=0;low=0
		for _ in range(4):
			a=(f<<1|f>>1|f<<W|f>>W)&af;d+=1
			if p and a>>tpos&1:return d
			af^=a;f=(a<<1|a>>1|a<<W|a>>W)&af;d+=1
			if not p and f>>tpos&1:return d
			af^=f
			if not f:break
		if not f:break
		if pfwd is None:continue
		bc+=1
		if bc&1:continue
		if not pd and d>=48:
			b=f.bit_count()
			if b<=8:stall+=1
			else:stall=0
			if (stall>=6 and d>=96) or (b<=24 and d>=600):
				r=portal(pfwd[0],pfwd[1],pfwd[2],W)
				if r is not None:return r
				pd=True
		if f.bit_length()>=40*W:
			rows=((f&-f).bit_length()-1)//W
			if rows>=32:
				sh=(rows-12)*W
				if tpos-sh<12*W:sh=tpos-12*W
				if sh>0:
					low|=(af&((1<<sh)-1))<<base;af>>=sh;f>>=sh;tpos-=sh;base+=sh
	return -1
def solve(data):
	out=[];nl=data.find(b'\n');n=int(data[:nl]);pos=nl+1
	for _ in range(n):
		sp=data.find(b' ',pos);nl=data.find(b'\n',sp);R=int(data[pos:sp]);C=int(data[sp+1:nl]);pos=nl+1
		W=C+1;L=R*W;blk=data[pos:pos+L];pos+=L
		sp0=blk.find(b'S');ep0=blk.find(b'E');op=int(blk.translate(T)[::-1],2)
		p=(sp0//W+sp0%W+ep0//W+ep0%W)&1
		lo=sp0 if sp0<ep0 else ep0;hi=ep0 if sp0<ep0 else sp0
		if L>=3500:
			pfwd=(op,1<<lo,1<<hi)
			if lo<=L-1-hi:pr=bfs(revbits(op,L),L-1-hi,L-1-lo,W,p,None,24);mu=op;ms=lo;mt=hi
			else:opR=revbits(op,L);pr=bfs(op,lo,hi,W,p,None,24);mu=opR;ms=L-1-hi;mt=L-1-lo
			if pr is not None and pr>=0:out.append(str(pr));continue
			if pr==-1:out.append('-1');continue
			if pr==-2:
				r=portal(op,1<<lo,1<<hi,W)
				if r is not None:out.append(str(r));continue
			out.append(str(bfs(mu,ms,mt,W,p,pfwd)))
		elif L>=2000:
			pfwd=(op,1<<lo,1<<hi)
			if lo<=L-1-hi:out.append(str(bfs(op,lo,hi,W,p,pfwd)))
			else:out.append(str(bfs(revbits(op,L),L-1-hi,L-1-lo,W,p,pfwd)))
		else:out.append(str(bfs(op,lo,hi,W,p,None)))
	return ('\n'.join(out)+'\n').encode()
def _run():
	envin=os.environ.get('MAKEFUN_INPUT_DIR');envout=os.environ.get('MAKEFUN_OUTPUT_DIR')
	for cand in ([envin] if envin else [])+['/input']:
		try:names=os.listdir(cand)
		except Exception:continue
		if not names:continue
		nm=names[0];outdir=envout or '/output'
		try:os.makedirs(outdir,exist_ok=True)
		except Exception:pass
		with open(os.path.join(cand,nm),'rb') as fh,open(os.path.join(outdir,nm.rsplit('.',1)[0]+'.out'),'wb') as oh:oh.write(solve(fh.read()))
		return
	data=sys.stdin.buffer.read()
	if data:os.write(1,solve(data))
_run()
os._exit(0)
