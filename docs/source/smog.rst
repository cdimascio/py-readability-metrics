SMOG
===========


About
^^^^^

The SMOG Readability Formula (Simple Measure of Gobbledygook) is a popular method to use on health literacy materials. [reference]_

Usage
^^^^^

.. code-block:: python

    r = Readability(text)

    s = r.smog()

    print(s.score)
    print(s.grade_level)


The default sample requires 30 sentences. Use ``r.smog(all_sentences=True)``
to score the entire document, or ``r.smog(ignore_length=True)`` to use the
entire document only when fewer than 30 sentences are available. Both options
warn for short texts.

References
----------

.. [reference] `readabilityformulas.com <http://www.readabilityformulas.com/smog-readability-formula.php>`_
    