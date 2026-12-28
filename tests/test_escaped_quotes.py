"""Keep escaped quotes inside Liberty simple attribute values."""
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from liberty_parser import LP


class EscapedQuoteRegression(unittest.TestCase):
    def assert_roundtrip(self, raw):
        text = 'library(test) { comment : "' + raw + '"; area : 1.0; }\n'
        direct = LP(text)
        self.assertEqual(direct.navigate_single('library', 'comment').get_val(), raw)
        self.assertEqual(direct.navigate_single('library', 'area').get_val(), '1.0')
        with TemporaryDirectory() as tmp:
            source = Path(tmp) / 'cell.lib'
            dest = Path(tmp) / 'roundtrip.lib'
            source.write_text(text)
            parsed = LP(str(source))
            self.assertEqual(parsed.navigate_single('library', 'comment').get_val(), raw)
            self.assertEqual(parsed.navigate_single('library','area').get_val(), '1.0')
            parsed.write_liberty(str(dest))
            self.assertEqual(dest.read_bytes(), source.read_bytes())

    def test_escaped_quote_odd_backslash_parity(self):
        for slashes in (1, 3, 5, 7, 9, 11):
            for tail in ('; after', ': after', '{ after', '} after',
                         '( after', ') after', 'plain after', '* after'):
                with self.subTest(slashes=slashes, tail=tail):
                    self.assert_roundtrip('start'+chr(92)*slashes+'"'+tail)

    def test_even_backslash_closes_string_and_ordinary_punctuation(self):
        for slashes in (0, 2, 4, 6, 8, 10):
            for body in ('plain', 'syntax ; : { } ( ) *', 'literal '+chr(92)+'q'):
                with self.subTest(slashes=slashes, body=body):
                    self.assert_roundtrip(body+chr(92)*slashes)


if __name__ == '__main__':
    unittest.main()
