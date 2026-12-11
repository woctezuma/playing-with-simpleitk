import unittest

from data_output import get_image_modality_convention


class TestDataOutputMethods(unittest.TestCase):

    def test_image_modality_convention(self):
        self.assertEqual(get_image_modality_convention('ct'), '_0000')
        self.assertEqual(get_image_modality_convention('mr'), '_0001')
        self.assertEqual(get_image_modality_convention('truth'), '')


if __name__ == '__main__':
    unittest.main()
