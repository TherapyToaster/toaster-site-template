import re,glob,os,sys,json,hashlib
out='/workspace/site-optimize/backup/blocks'
idx=[]
for f in sorted(glob.glob('/workspace/site-audit/html/*.html')):
  page=os.path.basename(f)[:-5].lstrip('_')
  if page in('home',):continue
  h=open(f,encoding='utf-8').read()
  ms=[(m.start(),m.group(0)) for m in re.finditer(r'<div[^>]*class="[^"]*sqs-block-code[^"]*"[^>]*>',h)]
  for k,(s,t) in enumerate(ms):
    bid=re.search(r'id="block-([^"]+)"',t).group(1)
    c=h.find('sqs-code-container',s); c=h.find('>',c)+1
    # code container ends at the "</div>\n\n<style class=\"transform-vars\">" for FE blocks
    e=h.find('<style class="transform-vars">',c)
    e2=ms[k+1][0] if k+1<len(ms) else len(h)
    e=min(e,e2) if e>0 else e2
    inner=h[c:e]
    # strip the trailing close div squarespace adds
    inner=re.sub(r'\s*</div>\s*$','',inner)
    sec=h.rfind('data-section-id="',0,s); sid=h[sec+17:sec+41]
    os.makedirs(f'{out}/{page}',exist_ok=True)
    open(f'{out}/{page}/{bid}.html','w').write(inner)
    idx.append((page,bid,sid,len(inner),re.sub(r'\s+',' ',inner.strip()[:90])))
for r in idx: print(*r,sep=' | ')
