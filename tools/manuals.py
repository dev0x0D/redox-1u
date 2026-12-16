"""Render both languages from one set of drawing instructions."""
import ast, json, re, shutil, subprocess, sys, tempfile, tokenize
from pathlib import Path

tools = Path(__file__).resolve().parent
catalog = json.loads((tools/'en.json').read_text())

def translate(path):
    with tokenize.open(path) as src:
        tokens = list(tokenize.generate_tokens(src.readline))
    for i, token in enumerate(tokens):
        if token.type == tokenize.STRING and re.search('[А-Яа-яЁё]', token.string):
            text = ast.literal_eval(token.string)
            tokens[i] = token._replace(string=repr(catalog[text]))
    return tokenize.untokenize(tokens).replace('docs/ru/', 'docs/en/').replace('-RU.pdf', '-EN.pdf')

for lang in ('ru','en'):
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        stage = root/'tools'
        shutil.copytree(tools, stage)
        dest = root/'docs'/lang
        dest.mkdir(parents=True)
        if lang == 'en':
            for name in ('guide.py','case_pages.py','loom/book.py'):
                (stage/name).write_text(translate(tools/name))
            design = stage/'design.py'
            design.write_text(design.read_text().replace('Пробел','Space'))
        for name in ('guide.py','loom/book.py'):
            subprocess.run([sys.executable, stage/name],check=True)
        for pdf in dest.glob('*.pdf'):
            subprocess.run(['qpdf','--check',pdf],check=True,stdout=subprocess.DEVNULL)
            target = tools.parent/'docs'/lang
            target.mkdir(parents=True,exist_ok=True)
            shutil.copyfile(pdf,target/pdf.name)
