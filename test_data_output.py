import unittest

from data_output import get_image_modality_convention


class TestDataOutputMethods(unittest.TestCase):

    def test_image_modality_convention(self):
        self.assertEqual(get_image_modality_convention('ct'), '_0000')
        self.assertEqual(get_image_modality_convention('mr'), '_0001')
        self.assertEqual(get_image_modality_convention('truth'), '')

    def test_image_modality_convention_single_modality(self):
        self.assertEqual(get_image_modality_convention('mr', modalities=['mr']), '_0000')
        self.assertEqual(get_image_modality_convention('ct', modalities=['mr', 'ct']), '_0001')


if __name__ == '__main__':
    unittest.main()
