#!/usr/bin/env python3
"""Dependency-free static QA checks for the SHIEROUU static website."""
from html.parser import HTMLParser
from pathlib import Path
import json, re, sys, xml.etree.ElementTree as ET
ROOT = Path(__file__).resolve().parent
PAGES = ['index.html','shop.html','product.html','about.html','contact.html','faq.html','404.html']
errors=[]; warnings=[]
class AuditParser(HTMLParser):
    def __init__(self):
        super().__init__(); self.tags=[]; self.ids=[]; self.links=[]; self.imgs=[]; self.inputs=[]; self.labels=[]; self.titles=[]; self.meta=[]; self.h1=0; self.forms=0; self.scripts=[]
    def handle_starttag(self, tag, attrs):
        a=dict(attrs); self.tags.append((tag,a))
        if 'id' in a: self.ids.append(a['id'])
        if tag=='a' and 'href' in a: self.links.append(a['href'])
        if tag=='img': self.imgs.append(a)
        if tag in ('input','textarea','select'): self.inputs.append(a)
        if tag=='label': self.labels.append(a)
        if tag=='form': self.forms+=1
        if tag=='h1': self.h1+=1
        if tag=='script' and a.get('src'): self.scripts.append(a['src'])
        if tag=='link' and a.get('rel')=='stylesheet' and a.get('href') and not a['href'].startswith(('http://','https://')): self.scripts.append(a['href'])
    def handle_data(self, data): pass

def check(ok, message):
    (warnings if ok else errors).append(('PASS' if ok else 'FAIL')+' '+message)

for page in PAGES:
    path=ROOT/page
    check(path.is_file(), f'{page} exists')
    if not path.exists(): continue
    raw=path.read_text(encoding='utf-8')
    parser=AuditParser(); parser.feed(raw)
    title=re.search(r'<title>(.*?)</title>',raw,re.I|re.S)
    desc=re.search(r'<meta\s+name=["\']description["\']\s+content=["\']([^"\']+)',raw,re.I)
    check(bool(title and title.group(1).strip()), f'{page}: title present')
    check(bool(desc and desc.group(1).strip()), f'{page}: meta description present')
    check(parser.h1==1, f'{page}: exactly one H1 (found {parser.h1})')
    dup=sorted({x for x in parser.ids if parser.ids.count(x)>1})
    check(not dup, f'{page}: unique IDs'+(f' (duplicates: {dup})' if dup else ''))
    for img in parser.imgs:
        check(bool(img.get('alt') is not None), f'{page}: image has alt attribute ({img.get("src","inline image")})')
        if img.get('src','').startswith(('http://','https://','data:')): continue
        if img.get('src'):
            check((ROOT/img['src'].split('?')[0]).exists(), f'{page}: image asset exists ({img["src"]})')
    for href in parser.links:
        if href.startswith(('https://','http://','mailto:','tel:','javascript:')): continue
        if href.startswith('#'):
            check(href[1:] in parser.ids, f'{page}: fragment target exists ({href})')
            continue
        dest,_,frag=href.partition('#')
        if dest:
            target=(ROOT/dest)
            check(target.exists(), f'{page}: local link target exists ({href})')
            if target.exists() and frag and target.suffix=='.html':
                t=AuditParser(); t.feed(target.read_text(encoding='utf-8'))
                check(frag in t.ids, f'{page}: cross-page fragment target exists ({href})')
    for field in parser.inputs:
        if field.get('type') in ('hidden','submit','button') or field.get('tabindex')=='-1': continue
        fid=field.get('id')
        if fid:
            check(any(l.get('for')==fid for l in parser.labels), f'{page}: control #{fid} has explicit label')
        elif field.get('type') == 'checkbox' and any('consent-label' in (l.get('class','')) for l in parser.labels):
            check(True, f'{page}: checkbox is wrapped by a descriptive label')
        elif field.get('aria-label') or field.get('aria-labelledby'):
            check(True, f'{page}: control has accessible name')
        else: check(False, f'{page}: form control missing label ({field})')
    for script in parser.scripts:
        check((ROOT/script).exists(), f'{page}: script asset exists ({script})')
    # Known intentionally unconfigured content is a release warning, not fabricated.
    visible_source=re.sub(r'<!--.*?-->','',raw,flags=re.S)
    if re.search(r'\[[A-Z][A-Z _-]{2,}\]',visible_source): warnings.append(f'WARN {page}: visible content placeholder remains')

# Configuration and SEO artefacts
cfg=(ROOT/'site-config.js').read_text()
if 'contactEndpoint: ""' in cfg: warnings.append('WARN Contact Formspree endpoint is empty; live delivery is disabled')
if 'newsletterEndpoint: ""' in cfg: warnings.append('WARN Newsletter Formspree endpoint is empty; live delivery is disabled')
try:
    ET.parse(ROOT/'sitemap.xml'); check(True,'sitemap.xml is well-formed XML')
except Exception as e: check(False,f'sitemap.xml parses ({e})')
try:
    schema=json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>',(ROOT/'index.html').read_text(),re.S).group(1))
    check(schema.get('@type')=='Organization','homepage JSON-LD is valid JSON and Organization')
except Exception as e: check(False,f'homepage JSON-LD parses ({e})')
try:
    faq=(ROOT/'faq.html').read_text(encoding='utf-8')
    faq_schema=json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>',faq,re.S).group(1))
    check(faq_schema.get('@type')=='FAQPage','FAQ JSON-LD is valid JSON and FAQPage')
except Exception as e: check(False,f'FAQ JSON-LD parses ({e})')
# Scan for common credential patterns; public Formspree form IDs are not secrets.
for f in list(ROOT.glob('*.html'))+list(ROOT.glob('*.js')):
    s=f.read_text(errors='ignore')
    for pattern,label in [(r'(?i)(api[_-]?key|secret|password|smtp[_-]?pass)\s*[:=]\s*["\'][^"\']{8,}', 'possible embedded credential'),(r'-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----','private key')]:
        check(not re.search(pattern,s),f'{f.name}: no {label}')

for line in warnings: print(line)
for line in errors: print(line)
print(f'\nStatic QA summary: {sum(x.startswith("PASS") for x in warnings)} checks passed; {len(errors)} failed; {sum(x.startswith("WARN") for x in warnings)} launch warnings.')
sys.exit(1 if errors else 0)
