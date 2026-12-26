"""Strata の engine.log から、起動ごとに論文 1 件分(8 割以上が同じ形)の速度の中央値を出す"""
import re,sys,statistics as st
runs=[]
for l in open(sys.argv[1],encoding='utf-8',errors='replace'):
    m=re.match(r'\[strata\] (\S+ \S+) engine started',l)
    if m: runs.append([m[1],[],[],[0,0]]); continue
    m=re.search(r'prompt \d+ tokens = \d+ reused \+ (\d+) read in (\d+) ms \(([\d.]+) tok/s\), (\d+) generated in (\d+) ms',l)
    if m and runs:
        a,b,g,h=int(m[1]),int(m[2]),int(m[4]),int(m[5])
        if a>=900: runs[-1][1].append(1000*a/b)
        if g>=100: runs[-1][2].append(1000*g/h)
        runs[-1][3][0]+=b; runs[-1][3][1]+=h
for t,a,g,s in runs:
    if len(a)>=20: print(t,f'n={len(a)} 読み込み {st.median(a):.0f} tok/s  生成 {st.median(g):.1f} tok/s (幅 {min(g):.1f}-{max(g):.1f})  合計 読み{s[0]/1000:.0f}s 生成{s[1]/1000:.0f}s')
