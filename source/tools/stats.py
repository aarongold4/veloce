from geo import *;import collections
for k in('tlv','ama'):
    n=h=l=0;big=[]
    for e in load(k):
        t=e.get('tags',{})
        if 'building' in t:
            n+=1;h+='height' in t;l+='building:levels' in t
            if t.get('name') and ('height' in t or 'building:levels' in t):big.append((t.get('name:en',t['name'])[:30],t.get('height'),t.get('building:levels')))
    print(k,n,h,l,big[:60])
print(collections.Counter((e['tags'].get('leisure'),e['tags'].get('natural'),e['tags'].get('landuse')) for e in load('tlv') if e['type']=='way' and 'tags' in e and 'highway' not in e['tags'] and 'building' not in e['tags']).most_common(25))
