from random import Random
gen=Random(28444)
def bit(n):return max(1,n.bit_length())
def enc(N,n,M,j,d,m,l):
    z=4*M+2*j+d
    k=(n-m)*2**N+l
    return 2*z if not k else 2*((k-1)*2**(N+2)+z)+1
def dec(N,n,x):
    if not x%2:
        z=x//2
        k=0
        if z>=2**(N+2):return None
    else:
        k,z=divmod(x//2,2**(N+2))
        k+=1
    sm,l=divmod(k,2**N)
    m=n-sm
    if m<0:return None
    M,jd=divmod(z,4)
    j,d=divmod(jd,2)
    return M,j,d,m,l
def check(N,n,args):
    x=enc(N,n,*args)
    M,j,d,m,l=args
    assert bit(x)<=2*N+3+bit(n+1)
    assert dec(N,n,x)==args
    assert (x%2==0)==(m==n and l==0)
    if not l and m==n and j==1 and d==0:
        assert x>=4
        assert bin(x)[2:]==bin(x//2)[2:]+'0'
    return x
count=0
for N in range(1,7):
    for n in range(9):
        seen=set()
        lim=2*N+3+bit(n+1)
        for M in range(2**N):
            for j in (0,1):
                for d in (0,1):
                    for l in range(2**N):
                        for m in range(n+1):
                            x=check(N,n,(M,j,d,m,l))
                            assert x not in seen
                            seen.add(x)
        assert len(seen)==(n+1)*2**(2*N+2)
        for i in range(max(seen)+8):
            assert (dec(N,n,i) is not None)==(i in seen)
        count+=len(seen)
print('Small encoded configurations tested:',count)
for n in [1,10,130]:
    assert [check(2,n,(3,1,0,m,l)) for m,l in ((n,0),(n,1),(n-1,0))]==[28,29,125]
print('N=2 table:',28,29,125)
for i in range(5000):
    N=gen.randrange(1,2000)
    n=gen.randrange(2**gen.randrange(300))
    check(N,n,(gen.randrange(2**N),gen.randrange(2),gen.randrange(2),gen.randrange(n+1),gen.randrange(2**N)))
print('5000 additional random configurations valid')
def c(s):return s+'0'+'1'*len(s)
def raw(n):return bin(n)[2:]
def pack(e,a,n):return (raw(n) if n else '')+'1'+c(raw(e))+c(raw(a))
def back(s):
    w=len(s)-len(s.rstrip('1'))
    assert w and s[-w-1]=='0'
    return s[:-(2*w+1)],int(s[-(2*w+1):-(w+1)],2)
def unpack(s):
    s,a=back(s)
    s,e=back(s)
    assert s[-1]=='1'
    return e,a,int(s[:-1] or '0',2)
for i in range(5000):
    args=tuple(gen.randrange(2**gen.randrange(60)) for j in range(3))
    e,a,n=args
    s=pack(*args)
    assert s[0]=='1' and unpack(s)==args
    f=n
    for bit_ in pack(e,a,0):
        f=2*f+int(bit_)
    assert f==int(s,2)
print('5000 suffix examples valid with explicit suffix code')
