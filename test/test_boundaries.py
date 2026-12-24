import math
import unittest
import warnings
from types import SimpleNamespace

from readability import Readability
from readability.exceptions import ReadabilityException
from readability.scorers import DaleChall, Smog
from readability.text import Analyzer


class ShortTextTest(unittest.TestCase):
    def test_word_minimum(self):
        text = 'The cat sat. ' * 33
        with self.assertRaises(ReadabilityException):
            Readability(text).ari()
        with self.assertWarns(UserWarning):
            short = Readability(text, min_words=99)
        for metric in ('ari', 'coleman_liau', 'dale_chall', 'flesch',
                       'flesch_kincaid', 'gunning_fog', 'linsear_write', 'spache'):
            with self.subTest(metric=metric):
                self.assertTrue(math.isfinite(getattr(short, metric)().score))

    def test_question_marks_do_not_count_as_words(self):
        questions = Readability('Is it hot? ' * 25)
        self.assertEqual(75, questions.statistics()['num_words'])
        with self.assertRaises(ReadabilityException):
            questions.ari()

    def test_no_warning_for_100_words_with_lower_minimum(self):
        with warnings.catch_warnings():
            warnings.simplefilter('error')
            Readability('The cat sat down. ' * 25, min_words=1).ari()

    def test_empty_text(self):
        with self.assertRaises(ReadabilityException):
            Readability('', min_words=0).ari()
        with self.assertRaises(ReadabilityException):
            Readability('').smog(all_sentences=True)

    def test_short_smog_uses_each_sentence_once(self):
        for count in (1, 9, 10, 19, 29):
            r = Readability('An elephant ran. ' + 'The cat sat. ' * (count - 1))
            self.assertEqual(count, r.statistics()['num_sentences'])
            self.assertEqual(1, r.statistics()['num_polysyllabic_words'])
            with self.assertRaises(ReadabilityException):
                r.smog()
            for all_sentences, ignore_length in ((True, False), (False, True), (True, True)):
                with self.subTest(count=count, all_sentences=all_sentences,
                                  ignore_length=ignore_length):
                    with self.assertWarns(UserWarning):
                        result = r.smog(all_sentences=all_sentences, ignore_length=ignore_length)
                    self.assertAlmostEqual(1.043 * math.sqrt(30 / count) + 3.1291,
                                           result.score)

    def test_direct_smog_switches_sample_at_score_time(self):
        analyzer = Analyzer()
        stats = analyzer.analyze('The cat sat. ' * 10 + 'An elephant ran. ' + 'The cat sat. ' * 21)
        scorer = Smog(stats, analyzer.sentences)
        self.assertEqual(3.1291, scorer.score().score)
        scorer.all_sentences = True
        self.assertAlmostEqual(1.043 * math.sqrt(30 / 32) + 3.1291, scorer.score().score)
        scorer.all_sentences = False
        self.assertEqual(3.1291, scorer.score().score)

    def test_smog_sample_boundary(self):
        with warnings.catch_warnings():
            warnings.simplefilter('error')
            r = Readability('An elephant ran. ' * 30)
            self.assertEqual(r.smog().score, r.smog(all_sentences=True).score)
            r = Readability('The cat sat. ' * 10 + 'An elephant ran. ' + 'The cat sat. ' * 21)
            self.assertEqual(3.1291, r.smog().score)
            self.assertEqual(r.smog().score, r.smog(ignore_length=True).score)
            self.assertGreater(r.smog(all_sentences=True).score, r.smog().score)


class ClassificationTest(unittest.TestCase):
    def test_dale_chall_below_five(self):
        stats = SimpleNamespace(num_words=100, num_sentences=20, num_dale_chall_complex=7)
        scorer = DaleChall(stats)
        self.assertAlmostEqual(4.9898, scorer.score().score)
        self.assertEqual(['1', '2', '3', '4'], scorer.score().grade_levels)
        self.assertEqual(['5', '6'], scorer._grade_levels(5))

    def test_flesch_above_100(self):
        result = Readability('The cat sat down. ' * 25).flesch()
        self.assertGreater(result.score, 100)
        self.assertEqual('very_easy', result.ease)
        self.assertEqual(['5'], result.grade_levels)
