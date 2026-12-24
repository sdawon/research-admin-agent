import unittest

from tools.convert_guidelines import GuidelineParser, read_html, split_blocks


class LawAnnexTests(unittest.TestCase):
    def test_icon_toggle_is_not_a_duplicate_attachment(self):
        parser = GuidelineParser('https://www.law.go.kr/LSW/lsInfoR.do?lsiSeq=1')
        parser.feed('''<a onclick="bylInfoDiv('1');"><img alt="별표"></a>
            <a onclick="bylInfoDiv('1');">[별표 1] 사용용도</a>
            <a href="flDownload.do?flSeq=10"><img alt="HWP파일 다운로드"></a>
            <a href="flDownload.do?flSeq=11"><img alt="PDF파일 다운로드"></a>
            <a onclick="bylInfoDiv('2');"><img alt="별표"></a>
            <a onclick="bylInfoDiv('2');">[별지 제1호서식] 계획서</a>
            <a href="flDownload.do?flSeq=12"><img alt="PDF파일 다운로드"></a>''')
        self.assertEqual(len(parser.attachments), 2)
        self.assertEqual(parser.attachments[0]['title'], '[별표 1] 사용용도')
        self.assertTrue(parser.attachments[0]['hwp_url'].endswith('flSeq=10'))
        self.assertTrue(parser.attachments[0]['pdf_url'].endswith('flSeq=11'))
        self.assertTrue(parser.attachments[1]['pdf_url'].endswith('flSeq=12'))

    def test_small_rule_keeps_deleted_articles_and_supplements(self):
        html = '''<input id="lsNm" value="테스트 시행규칙">
            <input id="lsiSeq" value="123">
            <div>[시행 2026. 8. 20.] [과학기술정보통신부령 제173호, 2026. 8. 20.]</div>
            <p class="pty1_p4"><input name="joNoList" id="Y000100">제1조(목적) 내용</p>
            <p class="pty1_p4"><input name="joNoList" id="Y000200">제2조(서식) 내용</p>
            <p class="pty1_p4"><input name="joNoList" id="Y000300">제3조 삭제</p>
            <p class="pty3">부칙 &lt;제173호&gt;</p>
            <p class="pty3_dep1">공포한 날부터 시행한다.</p>'''.encode('utf-8')
        source = {'title': '테스트 시행규칙', 'body_url': 'https://www.law.go.kr/LSW/lsInfoR.do?lsiSeq=123'}
        parser, effective, _ = read_html(source, html)
        articles, supplements, _ = split_blocks(parser.blocks)
        self.assertEqual(effective, '2026-08-20')
        self.assertEqual(parser.article_controls, len(articles))
        self.assertEqual(articles[-1]['id'], '제3조')
        self.assertIn('삭제', articles[-1]['paragraphs'][0])
        self.assertEqual(len(supplements), 1)
        self.assertIn('공포한 날부터', supplements[0]['paragraphs'][0])


if __name__ == '__main__':
    unittest.main()
