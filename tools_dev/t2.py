exec(open('tools_dev/sample.py').read().split("a=fr(45)")[0])
for n in range(120,160,2):
    t=fr(n); print('title', n, round(n/30,2), t[82:122,75:284].max())
