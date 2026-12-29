import itertools
import tempfile
import unittest
from pathlib import Path

from liberty_parser import LP


class InsertRoundtripTest(unittest.TestCase):
    def test_empty_inline_and_multiline_groups(self):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / 'input.lib'
            target = Path(directory) / 'output.lib'
            corrected = total = 0
            for n, sep, index, amount in itertools.product(
                    range(5), (' ', '\n  ', '\n\t', '', '\t'),
                    ('last', 0, -1, 1, 20, -20, -2), (1, 2)):
                total += 1
                with self.subTest(n=n, sep=sep, index=index, amount=amount):
                    names = ['attr' + str(i) for i in range(n)]
                    extra = ['new' + str(i) for i in range(amount)]
                    source.write_text('library (L) {' + sep + sep.join(k + ':1;' for k in names) + sep + '}')
                    obj = LP(str(source))
                    group = obj.navigate_single('library')
                    at = len(names) if index == 'last' else index
                    at = min(len(names), max(0, len(names) + at if at < 0 else at))
                    expected = names[:]
                    for i, key in enumerate(extra):
                        expected.insert(at + i, key)
                    group.add_blocks(sep.join(k + ' :2;' for k in extra), index)
                    obj.write_liberty(str(target))
                    readback = LP(str(target)).navigate_single('library')
                    actual = [e.lib_dict['N'].strip() for e in readback.lib_dict['E']]
                    self.assertEqual(actual, expected)
                    self.assertEqual([readback.get_val(k) for k in extra], ['2'] * amount)
                    self.assertEqual([readback.get_val(k) for k in names], ['1'] * n)
                    corrected += 1
            print(f'{corrected}/{total} insertion oracle cases')

    def test_empty_file_insert(self):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / 'empty.lib'
            target = Path(directory) / 'output.lib'
            source.write_text('')
            obj = LP(str(source))
            obj.add_blocks('library (new) {}', 'last')
            obj.write_liberty(str(target))
            self.assertIsNotNone(LP(str(target)).navigate_single('library:new'))
