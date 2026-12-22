# py-readability-metrics

[![MIT license](https://img.shields.io/badge/License-MIT-green.svg)](https://lbesson.mit-license.org/) ![Python](https://img.shields.io/badge/python-3.8%2B-blue.svg)
.. image:: https://img.shields.io/badge/wheel-yes-ff00c9.svg
    :target: https://pypi.org/project/py-readability-metrics/
    :alt: wheel

Score the _readability_ of text using popular readability metrics including: [Flesch Kincaid Grade Level](#flesch-kincaid-grade-level), [Flesch Reading Ease](#flesch-reading-ease), [Gunning Fog Index](#gunning-fog), [Dale Chall Readability](#dale-chall-readability), [Automated Readability Index (ARI)](#automated-readability-index-ari), [Coleman Liau Index](#coleman-liau-index), [Lisnear Write](#linsear-write), and [SMOG](#smog)

<p align="center">
 <img src="https://raw.githubusercontent.com/cdimascio/py-readability-metrics/master/assets/py-readability-metrics.png" width="500"></>
</p>

## Install

Version 1.5.0 requires Python 3.8 or newer. Download `punkt_tab` even if you already have `punkt`.

.. code-block:: shell

    pip install py-readability-metrics
    python -m nltk.downloader punkt_tab

## Usage

Use at least 100 words for most metrics. To score shorter texts with a warning, use `Readability(text, min_words=1)`. SMOG checks sentence count separately.

.. code-block:: python

    from readability import Readability

    r = Readability(text)

    r.flesch_kincaid()
    r.flesch()
    r.gunning_fog()
    r.coleman_liau()
    r.dale_chall()
    r.ari()
    r.linsear_write()
    r.smog()
    r.spache()

## Readability Metrics

.. toctree::
    :maxdepth: 2
    :caption: Contents:

    flesch
    flesch_kincaid
    dale_chall
    ari
    coleman_liau
    gunning_fog
    smog
    spache
    linsear_write

# Indices and tables

- :ref:`genindex`
- :ref:`modindex`
- :ref:`search`
