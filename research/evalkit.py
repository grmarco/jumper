"""Arnés de evaluación reproducible para Jumper.

Replica exactamente el protocolo del notebook `evaluation_rantanplan_jumper_ieee_access.ipynb`
(IEEE Access) pero sin pandas ni dependencias pesadas, para poder iterar rápido.
"""
import json
import math
import re
import csv
import os
import sys
import time
import importlib.util

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CORPORA = os.path.join(ROOT, 'analisis-errores', 'corpora')
CARVAJAL = os.path.join(ROOT, 'analisis-errores', 'carvajal.csv')


def clean_text(string):
    output = string.strip()
    for a, b in (("“", ''), ("”", ''), ("//", ""), ("«", ''), ("»", '')):
        output = output.replace(a, b)
    output = re.sub(r'(?is)\s+', ' ', output)
    output = re.sub(r"(\w)-(\w)", r"\1\2", output)
    return output


def num2sym(metric, length):
    if "/" in metric:
        h1, h2 = metric.split("/")
        return num2sym(h1, math.floor(length / 2)) + num2sym(h2, math.ceil(length / 2))
    symbols = int(length) * ["-"]
    for i in metric.split("-"):
        symbols[int(i) - 1] = "+"
    return "".join(symbols)


def to_vector(acento):
    return [i + 1 for i, c in enumerate(acento) if c == '+']


def load_adso100():
    with open(os.path.join(CORPORA, 'adso100.json'), encoding='utf-8') as f:
        data = json.load(f)
    return [(clean_text(d['line_text']), to_vector(d['metrical_pattern'])) for d in data]


def load_adso():
    with open(os.path.join(CORPORA, 'adso.json'), encoding='utf-8') as f:
        data = json.load(f)
    return [(clean_text(d['line_text']), to_vector(d['metrical_pattern']))
            for d in data if d.get('manually_checked') is True]


def load_carvajal():
    out = []
    with open(CARVAJAL, newline='', encoding='utf-8') as f:
        for row in csv.DictReader(f):
            sym = num2sym(row['Metric'].strip(), float(row['Length']))
            out.append((row['Verses'], to_vector(sym)))
    return out


CORPUS_LOADERS = {'adso100': load_adso100, 'adso': load_adso, 'carvajal': load_carvajal}


def load_jumper(path):
    spec = importlib.util.spec_from_file_location('jumper_variant_%d' % abs(hash(path)), path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def evaluate(jumper_mod, corpus, verbose=False):
    """Devuelve (accuracy, filas). filas = (verso, gold, pred_acentos, pred_silabas, etiquetado)"""
    lines = [t for t, _ in corpus]
    golds = [g for _, g in corpus]
    t0 = time.time()
    out = jumper_mod.escandir_lista_versos(lines)
    dt = time.time() - t0
    rows = []
    ok = 0
    for (verso, gold), res in zip(corpus, out):
        _v, etiquetado, silabas, acentos = res[0], res[1], res[2], res[3]
        good = acentos == gold
        ok += good
        rows.append((verso, gold, acentos, silabas, etiquetado, good))
    return ok / len(corpus), rows, dt


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, 'NewJumper', 'jumper.py')
    which = sys.argv[2:] or ['adso100', 'adso', 'carvajal']
    jm = load_jumper(path)
    print(f"# variante: {path}")
    for name in which:
        corpus = CORPUS_LOADERS[name]()
        acc, rows, dt = evaluate(jm, corpus)
        print(f"{name:10s} n={len(corpus):6d}  acc={acc:.4f}  ({dt:.2f}s)")


if __name__ == '__main__':
    main()
