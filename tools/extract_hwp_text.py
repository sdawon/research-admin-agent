"""Extract HWP 5 paragraphs and table rows as UTF-8 without omitting cells."""
import argparse
from io import BytesIO
from pathlib import Path
from xml.etree import ElementTree


def text_of(node):
    if node.tag == 'Text':
        return node.text or ''
    if node.tag == 'TableBody':
        rows = []
        for row in node.findall('TableRow'):
            cells = [' / '.join(text_of(cell).strip().splitlines()).strip() for cell in row.findall('TableCell')]
            filled = [cell for cell in cells if cell]
            if filled:
                rows.append(filled[0] if len(filled) == 1 else ' | '.join(cells))
        return '\n' + '\n'.join(rows) + '\n'
    if node.tag == 'ControlChar':
        return '\t' if node.get('name') == 'TAB' else ''
    text = ''.join(text_of(child) for child in node)
    if node.tag == 'GShapeObjectControl' and not text.strip():
        return '\n[원문 그림]\n'
    if node.tag == 'Paragraph':
        return text + '\n'
    return text


def extract(path):
    from hwp5.xmlmodel import Hwp5File

    xml = BytesIO()
    Hwp5File(str(path)).xmlevents().dump(xml)
    body = ElementTree.fromstring(xml.getvalue()).find('BodyText')
    if body is None:
        raise ValueError(f'본문을 찾을 수 없습니다: {path.name}')
    return '\n'.join(line.strip() for line in text_of(body).splitlines() if line.strip()) + '\n'


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('files', nargs='+', type=Path)
    for path in parser.parse_args().files:
        path.with_suffix('.hwp.txt').write_text(extract(path), encoding='utf-8')
