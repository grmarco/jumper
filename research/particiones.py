# -*- coding: utf-8 -*-
"""Particiones desarrollo/prueba por AUTOR (ADSO) y por OBRA (Carvajal).

Nunca por verso: los versos de un mismo soneto comparten estilo y decisiones
métricas, y repartirlos entre desarrollo y prueba filtra información.
"""
import sys, os, json, csv, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import evalkit

AQUI = os.path.dirname(os.path.abspath(__file__))


def _reparte(corpus, grupos):
    nombres = sorted(set(grupos))
    dev = {g for i, g in enumerate(nombres) if i % 2 == 0}
    d = [c for c, g in zip(corpus, grupos) if g in dev]
    t = [c for c, g in zip(corpus, grupos) if g not in dev]
    return d, t


def adso():
    datos = [x for x in json.load(open(os.path.join(evalkit.CORPORA, 'adso.json')))
             if x.get('manually_checked') is True]
    corpus = evalkit.load_adso()
    return _reparte(corpus, [x.get('author', '?') for x in datos])


def carvajal():
    filas = list(csv.DictReader(open(os.path.join(evalkit.ROOT, 'analisis-errores', 'carvajal.csv'))))
    corpus = evalkit.load_carvajal()
    return _reparte(corpus, [f"{r['Ensemble']}|{r['Opus']}" for r in filas])


def agrupadas():
    ad, at = adso()
    cd, ct = carvajal()
    return ad + cd, at + ct


if __name__ == '__main__':
    ad, at = adso(); cd, ct = carvajal()
    print(f"ADSO      dev {len(ad):6d} / test {len(at):6d}")
    print(f"Carvajal  dev {len(cd):6d} / test {len(ct):6d}")
    print(f"AGRUPADO  dev {len(ad)+len(cd):6d} / test {len(at)+len(ct):6d}")
