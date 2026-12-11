def portal(op,s,e,W):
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
	return -1
