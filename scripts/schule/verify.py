"""Audit all school units and the print editions referenced by their front matter."""
from collections import Counter
from hashlib import sha256
from pathlib import Path
import json
import re
import cairosvg
import pymupdf
import yaml

from ausgabe import ART, CREDIT, STEPS, load


def read(stem):
    _, front, text = Path('content',stem,'index.md').read_text().split('---\n',2)
    return yaml.load(front, Loader=yaml.CSafeLoader), text


def main():
    drawing = {item['id']:item for item in json.loads((ART/'plates.json').read_text())}
    locks = json.loads(Path('thumbnails.lock.json').read_text())
    assert len(locks)==1200
    source_rows = {(r[0],r[1],r[4]):r for r in load()}
    assert len(source_rows)==180
    seen = {key:set() for key in ['scene','title','task','question','assessment','file']}
    groups = Counter()
    pages = 0
    for (track,grade,i),row in source_rows.items():
        branch = f'track_{track}_kl{grade:02d}'
        groups[branch]+=1
        stems = [p for p in Path('content',branch,'units').glob(f'unit{i:02d}_*') if not p.name.endswith('_exam')]
        assert len(stems)==1,(branch,i)
        stem = stems[0].relative_to('content').as_posix()
        unit,body = read(stem)
        assert f'/{stem}/' in Path('content',branch,'_index.md').read_text()
        assert unit['steps']==STEPS and unit['unit_nr']==i and unit['klassenstufe']==grade
        assert unit['exam']['page']==stem+'_exam' and unit['exam']['points']==10
        exam,test=read(stem+'_exam')
        assert unit['page_type']=='unit' and exam['page_type']=='exam'
        assert exam['assessment_review']=='pending'
        assert unit['cartoon']==exam['cartoon']==row[5]
        item=drawing[row[5]]
        assert item['title']['de'] in body
        plate=(ART/item['path']).read_bytes()
        assert sha256(plate).hexdigest()==item['sha256']
        assert b'creativecommons.org/licenses/by-sa/4.0/' in plate
        with pymupdf.open(stream=cairosvg.svg2pdf(bytestring=plate),filetype='pdf') as rendered:
            expected=rendered[0].read_contents()
        question,model=row[-1]
        assert question in body and model in body and model not in body.split('role="key"')[0]
        assert row[13] in test and row[13] not in body
        assert len(re.findall(r'(?m)^### Aufgabe \d+',body))>=6
        assert 'role="key"' in test and 'role="key"' in body
        for key,value in [('scene',row[7]),('title',row[6]),('task',row[15]),('question',question),('assessment',test)]:
            assert value not in seen[key],(stem,key)
            seen[key].add(value)
        for role in ['presentation','worksheet','worksheet_teacher','assessment','assessment_teacher']:
            desc=(exam if role.startswith('assessment') else unit)[role]
            path=Path('static',desc['file'].removeprefix('/daf/'))
            assert desc['file'].startswith('/daf/') and desc['file'] not in seen['file']
            seen['file'].add(desc['file'])
            thumb=Path('static',desc['thumbnail'].removeprefix('/daf/'))
            assert thumb==path.with_suffix('.png')
            info=locks[path.as_posix()]
            assert sha256(path.read_bytes()).hexdigest()==info['pdf_sha256']
            assert sha256(thumb.read_bytes()).hexdigest()==info['png_sha256']
            assert int.from_bytes(thumb.read_bytes()[16:20],'big')==1000
            with pymupdf.open(path) as doc:
                assert doc.metadata['author']==CREDIT and len(doc)>=3
                embedded = [doc.xref_stream(xref) for xref,name,_,_ in doc[0].get_xobjects() if name=='fullpage']
                assert embedded==[expected], (path,'plate mismatch')
                assert doc[0].get_text().count('CC BY-SA 4.0')==2,(path,'credit')
                text=' '.join(' '.join(p.get_text().split()) for p in doc)
                assert ('Lösungen /' in text)==role.endswith('_teacher'),(path,'key')
                if role in ('presentation','worksheet','worksheet_teacher'):
                    assert question in text,(path,'question')
                    assert (model in text)==role.endswith('_teacher'),(path,'answer')
                pages += len(doc)
    assert len(groups)==15 and set(groups.values())=={12}
    assert len(seen['file'])==900
    print(f'{len(groups)} school courses, {len(source_rows)} distinct units and assessments, '
          f'{len(seen["file"])} checked PDFs and previews, {pages} pages.')


if __name__=='__main__':
    main()
