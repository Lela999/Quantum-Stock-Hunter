from html.parser import HTMLParser
from pathlib import Path
from urllib.request import urlopen, Request
from concurrent.futures import ThreadPoolExecutor
class Parser(HTMLParser):
    def __init__(self): super().__init__(); self.ids=set(); self.links=[]
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if 'id' in a: self.ids.add(a['id'])
        if tag=='a' and a.get('href'): self.links.append(a['href'])
p=Parser(); p.feed(Path(__file__).with_name('index.html').read_text(encoding='utf-8'))
def check(url):
    try:
        with urlopen(Request(url,headers={'User-Agent':'Mozilla/5.0'}),timeout=8) as r: return f'{r.status} {url} -> {r.url}'
    except Exception as e: return f'UNVERIFIED {url}: {e}'
if __name__=='__main__':
    internal=[x for x in p.links if x.startswith('#')]; missing=[x for x in internal if x[1:] not in p.ids]; external=sorted(set(x for x in p.links if x.startswith('https://')))
    lines=[f'Internal links: {len(internal)}; missing: {missing}',f'External destinations: {len(external)}']
    with ThreadPoolExecutor(max_workers=12) as pool: lines.extend(pool.map(check,external))
    report='\n'.join(lines); print(report); Path(__file__).with_name('LINK_CHECK_RESULTS.txt').write_text(report,encoding='utf-8')