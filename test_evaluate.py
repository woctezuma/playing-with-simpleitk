import tempfile
import unittest

import numpy as np
import SimpleITK as sitk

import evaluate


class TestEvaluateMethods(unittest.TestCase):

    def test_get_label_values(self):
        array = np.array([[[0, 1], [1, 2]], [[2, 0], [1, 1]]])

        self.assertEqual(evaluate.get_label_values(array), [1, 2])

    def test_dice_score_per_label(self):
        ground_truth = np.array([[[0, 1], [1, 2]], [[2, 0], [1, 1]]])
        prediction = np.array([[[0, 1], [1, 0]], [[2, 2], [1, 1]]])

        dice_scores = evaluate.dice_score_per_label(ground_truth, prediction)

        self.assertAlmostEqual(dice_scores[1], 1.0)
        self.assertAlmostEqual(dice_scores[2], 0.5)

    def test_dice_score_per_label_empty_masks(self):
        ground_truth = np.zeros((2, 2, 2))
        prediction = np.zeros((2, 2, 2))

        dice_scores = evaluate.dice_score_per_label(ground_truth, prediction, labels=[1])

        self.assertAlmostEqual(dice_scores[1], 1.0)

    def test_evaluate_prediction(self):
        ground_truth = np.zeros((2, 2, 2), dtype=np.uint8)
        ground_truth[0, 0, 0] = 1
        prediction = ground_truth.copy()

        with tempfile.TemporaryDirectory() as tmp_dir:
            ground_truth_name = tmp_dir + '/ground_truth.nii.gz'
            prediction_name = tmp_dir + '/prediction.nii.gz'

            sitk.WriteImage(sitk.GetImageFromArray(ground_truth), ground_truth_name)
            sitk.WriteImage(sitk.GetImageFromArray(prediction), prediction_name)

            dice_scores = evaluate.evaluate_prediction(ground_truth_name, prediction_name)

        self.assertAlmostEqual(dice_scores[1], 1.0)


if __name__ == '__main__':
    unittest.main()
