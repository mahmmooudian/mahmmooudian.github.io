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
        self.assertEqual(len(projects),9)
        self.assertEqual(len({p['slug'] for p in projects}),9)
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
    def test_identity_public_cv_and_live_space(self):
        home=(ROOT/'index.html').read_text(encoding='utf-8')
        self.assertIn('Amir Mohammad<br>Mahmoudian',home)
        self.assertIn('https://huggingface.co/spaces/Mahmmooudian/type2-uncertainty-lab',home)
        self.assertIn('id="project-search"',home)
        self.assertIn('class="sidebar"',home)
        self.assertIn('assets/documents/Amir_Mohammad_Mahmoudian_CV.pdf',home)
        self.assertTrue((ROOT/'assets/documents/Amir_Mohammad_Mahmoudian_CV.pdf').read_bytes().startswith(b'%PDF'))
        for path in [ROOT/'index.html',*(ROOT/'projects').glob('*.html')]:
            self.assertIn('Amir Mohammad Mahmoudian',path.read_text(encoding='utf-8'))
        self.assertIn('5,103',(ROOT/'projects/type2-uncertainty-lab.html').read_text(encoding='utf-8'))
    def test_search_index_and_sitemap(self):
        import xml.etree.ElementTree as ET
        home=(ROOT/'index.html').read_text(encoding='utf-8')
        ns={'s':'http://www.sitemaps.org/schemas/sitemap/0.9'}
        urls=[e.text for e in ET.parse(ROOT/'sitemap.xml').findall('.//s:loc',ns)]
        self.assertEqual(len(urls),10)
        self.assertIn('https://mahmmooudian.github.io/projects/type2-uncertainty-lab.html',urls)
        self.assertEqual(home.count('data-search='),9)
        self.assertIn('Sitemap:',(ROOT/'robots.txt').read_text())
    def test_internal_paths_and_heading(self):
        for path in [ROOT/'index.html',*(ROOT/'projects').glob('*.html')]:
            with self.subTest(page=path.name):
                page=Document(path.read_text(encoding='utf-8'))
                self.assertEqual(page.headings,1)
                self.assertEqual(len(page.ids),len(set(page.ids)))
                for link in page.links:
                    if link.startswith(('https:','http:','mailto:','data:')):continue
                    uri,_,fragment=link.partition('#')
                    uri=uri.partition('?')[0]
                    target=(path.parent/uri) if uri else path
                    self.assertTrue(target.is_file(),f"{path.name}: {link}")
                    if fragment and target.suffix=='.html':
                        self.assertIn(fragment,Document(target.read_text(encoding='utf-8')).ids)
if __name__=='__main__': unittest.main()
