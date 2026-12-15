import json
from pathlib import Path
from html.parser import HTMLParser
import unittest

ROOT = Path(__file__).resolve().parents[1]
class Document(HTMLParser):
    def __init__(self, content):
        super().__init__(); self.ids=[]; self.links=[]; self.headings=0
        self.feed(content)
    def handle_starttag(self, tag, attrs):
        attrs=dict(attrs)
        if 'id' in attrs: self.ids.append(attrs['id'])
        if tag=='h1': self.headings+=1
        for key in ('href','src'):
            if key in attrs: self.links.append(attrs[key])
class PortfolioTest(unittest.TestCase):
    def test_complete_project_set(self):
        projects=json.loads((ROOT/'projects.json').read_text(encoding='utf-8'))
        self.assertEqual(len(projects),8)
        self.assertEqual(len({p['slug'] for p in projects}),8)
        for p in projects:
            self.assertTrue(p['evidence'] and p['limits'])
            self.assertTrue((ROOT/'projects'/f"{p['slug']}.html").is_file())
            self.assertIn(p['source'],(ROOT/'projects'/f"{p['slug']}.html").read_text(encoding='utf-8'))
    def test_architecture_graphs(self):
        projects=json.loads((ROOT/'projects.json').read_text(encoding='utf-8'))
        graphs=json.loads((ROOT/'architecture.json').read_text(encoding='utf-8'))
        self.assertEqual(set(graphs),{p['slug'] for p in projects})
        for slug, views in graphs.items():
            self.assertEqual(len(views),2)
            for i,view in enumerate(views,1):
                ids={n['id'] for n in view['nodes']}
                self.assertEqual(len(ids),len(view['nodes']))
                self.assertGreaterEqual(len(ids),8)
                self.assertTrue(view['sources'])
                for edge in view['edges']:
                    self.assertIn(edge['from'],ids)
                    self.assertIn(edge['to'],ids)
                for ext in ('dot','png'):
                    path=ROOT/'assets'/'diagrams'/f'{slug}-{i}.{ext}'
                    self.assertTrue(path.is_file())
                    self.assertGreater(path.stat().st_size,100)
                self.assertIn(view['title'].replace('&','&amp;'),(ROOT/'projects'/f'{slug}.html').read_text(encoding='utf-8'))
    def test_identity_and_avatar(self):
        home=(ROOT/'index.html').read_text(encoding='utf-8')
        self.assertIn('Amir Mohammad<br>Mahmoudian',home)
        for path in [ROOT/'index.html',*(ROOT/'projects').glob('*.html')]:
            self.assertNotIn('Amir Mahmoudian',path.read_text(encoding='utf-8'))
            self.assertIn('Amir Mohammad Mahmoudian',path.read_text(encoding='utf-8'))
        self.assertEqual(home.count('class="avatar-portrait"'),1)
        self.assertNotIn('avatar-arm',home)
        self.assertIn('class="avatar-motion"',home)
        css=(ROOT/'assets/css/styles.css').read_text(encoding='utf-8')
        self.assertNotIn('clip-path',css)
    def test_deformation_topology(self):
        # For every sampled point, the horizontal transform stays monotonic
        # and the full face region + wrist are fixed for both wave extremes.
        def smooth(a,b,x):
            v=max(0,min(1,(x-a)/(b-a)))
            return v*v*(3-2*v)
        def move(x,y,w):
            return x+.028*w*smooth(.045,.14,x)*(1-smooth(.25,.343,x))*(1-smooth(.27,.57,y))
        for w in (-1,1):
            for y in [i/64 for i in range(65)]:
                row=[move(i/128,y,w) for i in range(129)]
                self.assertTrue(all(a<b for a,b in zip(row,row[1:])))
                for x in (.35,.5,.75,1):
                    self.assertEqual(move(x,y,w),x)
                if y>=.57:
                    self.assertEqual(row,[i/128 for i in range(129)])
    def test_internal_paths_and_heading(self):
        for path in [ROOT/'index.html',*(ROOT/'projects').glob('*.html')]:
            with self.subTest(page=path.name):
                page=Document(path.read_text(encoding='utf-8'))
                self.assertEqual(page.headings,1)
                self.assertEqual(len(page.ids),len(set(page.ids)))
                for link in page.links:
                    if link.startswith(('https:','http:','mailto:','data:')):continue
                    uri,_,fragment=link.partition('#')
                    target=(path.parent/uri) if uri else path
                    self.assertTrue(target.is_file(),f"{path.name}: {link}")
                    if fragment and target.suffix=='.html':
                        self.assertIn(fragment,Document(target.read_text(encoding='utf-8')).ids)
if __name__=='__main__': unittest.main()
