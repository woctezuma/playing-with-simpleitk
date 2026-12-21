import unittest

from data_input import get_patient_indices, get_path_to_ground_truth, get_path_to_image


class TestDataInputMethods(unittest.TestCase):

    def test_get_patient_indices(self):
        patient_indices = get_patient_indices(data_root='data/unit_test/',
                                              verbose=False)

        self.assertEqual(patient_indices, [1])

    def test_get_path_to_image_modality(self):
        self.assertIn('CT/1/',
                      get_path_to_image(1, data_root='data/unit_test/', modality='ct'))
        self.assertIn('MR/1/',
                      get_path_to_image(1, data_root='data/unit_test/', modality='mr'))

    def test_get_path_to_ground_truth_modality(self):
        self.assertIn('CT/1/Ground/',
                      get_path_to_ground_truth(1, data_root='data/unit_test/', modality='ct'))
        self.assertIn('MR/1/Ground/',
                      get_path_to_ground_truth(1, data_root='data/unit_test/', modality='mr'))


if __name__ == '__main__':
    unittest.main()
