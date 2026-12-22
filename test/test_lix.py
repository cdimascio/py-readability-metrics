import unittest

from readability import Readability


class LixTest(unittest.TestCase):
    def test_lix(self):
        text = """
        Läsbarhetsindex (LIX) kan användas för att få uppfattning om hur lätt eller
        svår en text är att läsa. LIX är baserat på medeltalet ord per mening och
        andelen långa ord (ord med fler än 6 bokstäver) uttryckt i procent. Det finns
        flera olika läsbarhetsindex, men i Sverige är LIX det mest använda. LIX
        utvecklades på 1960-talet av pedagogikforskaren Carl-Hugo Björnsson.
        Läsbarhetsindex (LIX) kan användas för att få uppfattning om hur lätt eller
        svår en text är att läsa. LIX är baserat på medeltalet ord per mening och
        andelen långa ord (ord med fler än 6 bokstäver) uttryckt i procent. Det finns
        flera olika läsbarhetsindex, men i Sverige är LIX det mest använda. LIX
        utvecklades på 1960-talet av pedagogikforskaren Carl-Hugo Björnsson.
        """
        result = Readability(text).lix()
        self.assertAlmostEqual(41.47950819672131, result.score)
        self.assertEqual('medium difficulty', result.ease)
