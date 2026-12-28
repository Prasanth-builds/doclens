import unittest
from engine import DOCS, parse, reconcile, demo


class DocumentTests(unittest.TestCase):
    def test_actual_ocr(self):
        self.assertEqual([r['status'] for r in demo()['items']],['Match','Conflict'])

    def test_duplicates(self):
        with self.assertRaises(ValueError):
            parse('Order 12\n4892 3\n4892 4')

    def test_missing(self):
        texts = dict.fromkeys(DOCS,'Order 12\n4892 3')
        texts['Order'] += '\n8462 5'
        self.assertEqual(reconcile(texts)['items'][1]['status'],'Missing')

    def test_cross_order(self):
        texts = dict.fromkeys(DOCS,'Order 12\n4892 3')
        texts['Receipt'] = 'Order 15\n4892 3'
        with self.assertRaises(ValueError):
            reconcile(texts)

    def test_unsafe_guess(self):
        with self.assertRaises(ValueError):
            parse('Order 12\n4892 3\n8462 S')
