import warnings

from .exceptions import ReadabilityException
from .text import Analyzer
from .scorers import ARI, ColemanLiau, DaleChall, Flesch, \
    FleschKincaid, GunningFog, LinsearWrite, Smog, Spache, Lix

class Readability:
    def __init__(self, text, min_words=100):
        self._analyzer = Analyzer()
        self._statistics = self._analyzer.analyze(text)
        self._min_words = min_words
        if not self._statistics.num_words and self._min_words <= 0:
            raise ReadabilityException('At least one word is required.')
        if self._min_words < 100 and self._statistics.num_words < 100:
            warnings.warn(
                "Documents with fewer than 100 words may affect the accuracy of readability tests"
            )

    def ari(self):
        """Calculate Automated Readability Index (ARI)."""
        return ARI(self._statistics, self._min_words).score()

    def coleman_liau(self):
        """Calculate Coleman Liau Index."""
        return ColemanLiau(self._statistics, self._min_words).score()

    def dale_chall(self):
        """Calculate Dale Chall."""
        return DaleChall(self._statistics, self._min_words).score()

    def flesch(self):
        """Calculate Flesch Reading Ease score."""
        return Flesch(self._statistics, self._min_words).score()

    def flesch_kincaid(self):
        """Calculate Flesch-Kincaid Grade Level."""
        return FleschKincaid(self._statistics, self._min_words).score()

    def gunning_fog(self):
        """Calculate Gunning Fog score."""
        return GunningFog(self._statistics, self._min_words).score()

    def linsear_write(self):
        """Calculate Linsear Write."""
        return LinsearWrite(self._statistics, self._min_words).score()

    def smog(self, all_sentences=False, ignore_length=False):
        """SMOG Index.
        By default sample 30 sentences. With all_sentences, use the entire
        document. With ignore_length, use all sentences for short documents.
        Both overrides warn when fewer than 30 sentences are available.
        """
        return Smog(self._statistics, self._analyzer.sentences,
                    all_sentences=all_sentences, ignore_length=ignore_length).score()

    def spache(self):
        """Spache Index."""
        return Spache(self._statistics, self._min_words).score()
        
    def lix(self):
        """Läsbarhetsindex."""
        return Lix(self._statistics, self._min_words).score()

    def statistics(self):
        return {
            'num_letters': self._statistics.num_letters,
            'num_words': self._statistics.num_words,
            'num_long_words': self._statistics.num_long_words,
            'num_sentences': self._statistics.num_sentences,
            'num_polysyllabic_words': self._statistics.num_poly_syllable_words,
            'avg_words_per_sentence': self._statistics.avg_words_per_sentence,
            'avg_syllables_per_word': self._statistics.avg_syllables_per_word,
        }
