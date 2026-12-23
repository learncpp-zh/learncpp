"""从本地课稿重建章节，检查补充课与原课的衔接，不改写工作区的网页。"""

import importlib.util
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from bs4 import BeautifulSoup

SPEC = importlib.util.spec_from_file_location('build_html', Path(__file__).with_name('03_build_html.py'))
builder = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(builder)


class SupplementTest(unittest.TestCase):
    first_number = '18.1'
    chapter_lengths = [(18, 15), (19, 9)]
    previous, following = '17.x', '20.1'

    @classmethod
    def setUpClass(cls):
        temp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(temp.cleanup)
        base = Path(temp.name)
        (base / 'assets').mkdir()
        (base / 'cleaned_html').mkdir()
        manifest = json.loads(builder.MANIFEST_PATH.read_text(encoding='utf-8'))
        chapters = manifest['toc_chapters']
        # 测试范围之外只保留相邻两课，检查跨章双向翻页。
        first = next(i for i, ch in enumerate(chapters) if ch['lessons'][0]['number'] == cls.first_number)
        after = first + len(cls.chapter_lengths)
        manifest['toc_chapters'] = chapters[first - 1:after + 1]
        manifest['toc_chapters'][0]['lessons'] = chapters[first - 1]['lessons'][-1:]
        manifest['toc_chapters'][-1]['lessons'] = chapters[after]['lessons'][:1]
        cls.lessons = [l for ch in manifest['toc_chapters'] for l in ch['lessons']]
        for lesson in cls.lessons:
            if not lesson.get('supplement'):
                name = lesson['filename']
                (base / 'cleaned_html' / name).write_bytes((builder.CLEAN_DIR / name).read_bytes())
        (base / 'manifest.json').write_text(json.dumps(manifest), encoding='utf-8')
        with patch.multiple(builder, BASE_DIR=base, CLEAN_DIR=base / 'cleaned_html',
                            OUT_DIR=base / 'tutorials', INDEX_PATH=base / 'index.html',
                            MANIFEST_PATH=base / 'manifest.json'):
            builder.main()
        cls.pages = {l['filename']: BeautifulSoup((base / 'tutorials' / l['filename']).read_text(encoding='utf-8'), 'lxml')
                     for l in cls.lessons}
        cls.home = BeautifulSoup((base / 'index.html').read_text(encoding='utf-8'), 'lxml')
        cls.output = base / 'tutorials'

        def data(name):
            text = (base / 'assets' / name).read_text(encoding='utf-8')
            return json.loads(text.split(' = ', 1)[1].strip().removesuffix(';'))

        cls.toc = [l for ch in data('toc_data.js') for l in ch['lessons']]
        cls.search = {row['f']: row for row in data('search_index.js')}

    def test_chapter_order_and_navigation(self):
        numbers = [f'{ch}.{n}' for ch, last in self.chapter_lengths for n in [*range(1, last + 1), 'x']]
        self.assertEqual([l['num'] for l in self.toc], [self.previous, *numbers, self.following])
        self.assertEqual([a['href'] for a in self.home.select('.toc-item a')],
                         ['tutorials/' + l['file'] for l in self.toc])
        for before, after in zip(self.toc, self.toc[1:]):
            for src, dest, direction in [(before, after, 'next'), (after, before, 'prev')]:
                with self.subTest(lesson=src['num'], direction=direction):
                    button = self.pages[src['file']].select_one('.nav-button-' + direction)
                    self.assertEqual(button.find_parent('a')['href'], dest['file'])
                    self.assertEqual(button.select_one('.nav-button-lesson-number').text, dest['num'])

    def test_search_outline_links_and_solutions(self):
        for lesson in self.lessons:
            if not lesson.get('supplement'):
                continue
            name = lesson['filename']
            with self.subTest(lesson=lesson['number']):
                page = self.pages[name]
                row = self.search[name]
                self.assertEqual(row['t'], page.h1.text)
                self.assertIn('中文补充课', page.header.text)
                # 有些课程把练习放在讲解中，只有章末总结必须包含独立测验。
                quizzes = page.select('.quiz')
                if lesson['number'].endswith('.x'):
                    self.assertTrue(quizzes)
                self.assertEqual('测验时间' in row['c'], bool(quizzes))
                # 正文也可能出现“下一页”（例如打印机示例），只排除翻页组件。
                content = page.select_one('.entry-content')
                body = ' '.join(t for t in content.find_all(string=True)
                                if not t.find_parent(class_='prevnext'))
                self.assertEqual(row['c'], ' '.join(body.split()))
                self.assertEqual([h['id'] for h in row['h']], [p['id'] for p in page.select('.cpp-section')])
                self.assertTrue(page.select('pre.language-cpp > code.language-cpp'))
                self.assertFalse(page.select('pre code *'), '代码块中不应包含未转义的 HTML 标签')
                links = page.select('.solution_link_show')
                self.assertEqual(len(links), len(page.select('.quiz .solution_link_show')))
                self.assertEqual(len(page.select('.wpsolution')), len(links))
                self.assertEqual(len({a['onclick'] for a in links}), len(links))
                for quiz in quizzes:
                    self.assertTrue(quiz.select('.solution_link_show'))
                    for link in quiz.select('.solution_link_show'):
                        target = link['onclick'].split("'")[1]
                        self.assertEqual(len(page.find_all(id=target)), 1)
                        self.assertTrue(quiz.find(id=target).get_text(strip=True))
                for link in page.select('.entry-content a[href$=".html"]'):
                    self.assertTrue((builder.OUT_DIR / link['href']).is_file() or link['href'] in self.pages,
                                    link['href'])


class MergedLessonTest(SupplementTest):
    first_number = '19.1'
    chapter_lengths = [(19, 9)]
    previous, following = '18.x', '20.1'

    def test_parts_preserved(self):
        merged = [l for l in self.lessons if l.get('parts')]
        self.assertEqual([p for l in merged for p in l['parts']],
                         [f'supplement-19-{i}.html' for i in range(6, 14)])
        for lesson in merged:
            name = lesson['filename']
            page = self.pages[name]
            ids = [e['id'] for e in page.select('[id]')]
            self.assertEqual(len(ids), len(set(ids)))
            parts = []
            for source in lesson['parts']:
                part = BeautifulSoup((builder.SUPPLEMENT_DIR / source).read_text(encoding='utf-8'), 'lxml')
                parts.append(part)
                if source != name:
                    self.assertNotIn(source, self.search)
                    redirect = BeautifulSoup((self.output / source).read_text(encoding='utf-8'), 'lxml')
                    dest, _, anchor = redirect.a['href'].partition('#')
                    self.assertEqual(dest, name)
                    if anchor:
                        self.assertTrue(page.find(id=anchor))
            for selector in ('pre', '.quiz', '.wpsolution', '.cpp-section'):
                self.assertEqual([e.text for e in page.select(selector)],
                                 [e.text for part in parts for e in part.select(selector)])


class ThreadChapterTest(SupplementTest):
    first_number = '29.1'
    chapter_lengths = [(29, 18)]
    previous, following = '28.7', 'A.1'

    def test_thread_lesson_content(self):
        for lesson in self.lessons[1:-1]:
            with self.subTest(lesson=lesson['number']):
                self.assertTrue(lesson['supplement'])
                name = lesson['filename']
                page = self.pages[name]
                self.assertEqual(page.h1.text, f"{lesson['number']} — {lesson['title']}")
                self.assertTrue(page.select('.quiz .solution_link_show'))
                headings = self.search[name]['h']
                self.assertTrue(headings)
                for heading in headings:
                    self.assertEqual(len(page.find_all(id=heading['id'])), 1)
                for link in page.select('.entry-content a[href*="#"]'):
                    target, anchor = link['href'].split('#', 1)
                    if not target or target in self.pages:
                        self.assertIsNotNone(self.pages[target or name].find(id=anchor), link['href'])
