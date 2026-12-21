import tempfile
import unittest
from pathlib import Path

import numpy as np
import SimpleITK as sitk

import evaluate


def write_nifti(array, file_name):
    sitk.WriteImage(sitk.GetImageFromArray(array), str(file_name))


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

    def test_dice_score_per_label_empty_masks_are_skipped(self):
        ground_truth = np.zeros((2, 2, 2))
        prediction = np.zeros((2, 2, 2))

        dice_scores = evaluate.dice_score_per_label(ground_truth, prediction, labels=[1])

        self.assertEqual(dice_scores, {})

    def test_dice_score_per_label_prediction_only_label(self):
        ground_truth = np.zeros((2, 2, 2))
        ground_truth[0, 0, 0] = 1
        prediction = ground_truth.copy()
        prediction[1, 1, 1] = 2

        dice_scores = evaluate.dice_score_per_label(ground_truth, prediction)

        self.assertAlmostEqual(dice_scores[1], 1.0)
        self.assertAlmostEqual(dice_scores[2], 0.0)

    def test_evaluate_prediction(self):
        ground_truth = np.zeros((2, 2, 2), dtype=np.uint8)
        ground_truth[0, 0, 0] = 1
        prediction = ground_truth.copy()

        with tempfile.TemporaryDirectory() as tmp_dir:
            ground_truth_name = tmp_dir + '/ground_truth.nii.gz'
            prediction_name = tmp_dir + '/prediction.nii.gz'

            write_nifti(ground_truth, ground_truth_name)
            write_nifti(prediction, prediction_name)

            dice_scores = evaluate.evaluate_prediction(ground_truth_name, prediction_name)

        self.assertAlmostEqual(dice_scores[1], 1.0)

    def test_evaluate_prediction_mismatched_geometry(self):
        ground_truth = np.zeros((2, 2, 2), dtype=np.uint8)
        prediction = np.zeros((3, 2, 2), dtype=np.uint8)

        with tempfile.TemporaryDirectory() as tmp_dir:
            ground_truth_name = tmp_dir + '/ground_truth.nii.gz'
            prediction_name = tmp_dir + '/prediction.nii.gz'

            write_nifti(ground_truth, ground_truth_name)
            write_nifti(prediction, prediction_name)

            with self.assertRaises(ValueError):
                evaluate.evaluate_prediction(ground_truth_name, prediction_name)

    def test_main_without_trailing_slash(self):
        array = np.zeros((2, 2, 2), dtype=np.uint8)
        array[0, 0, 0] = 1

        with tempfile.TemporaryDirectory() as tmp_dir:
            ground_truth_folder = Path(tmp_dir) / 'ground_truth'
            prediction_folder = Path(tmp_dir) / 'prediction'
            ground_truth_folder.mkdir()
            prediction_folder.mkdir()

            write_nifti(array, ground_truth_folder / 'patientID1.nii.gz')
            write_nifti(array, prediction_folder / 'patientID1.nii.gz')

            success = evaluate.main(ground_truth_folder=str(ground_truth_folder),
                                    prediction_folder=str(prediction_folder))

        self.assertTrue(success)

    def test_main_without_prediction_files(self):
        with tempfile.TemporaryDirectory() as tmp_dir:
            success = evaluate.main(ground_truth_folder=tmp_dir,
                                    prediction_folder=tmp_dir)

        self.assertFalse(success)

    def test_main_missing_ground_truth(self):
        array = np.zeros((2, 2, 2), dtype=np.uint8)
        array[0, 0, 0] = 1

        with tempfile.TemporaryDirectory() as tmp_dir:
            ground_truth_folder = Path(tmp_dir) / 'ground_truth'
            prediction_folder = Path(tmp_dir) / 'prediction'
            ground_truth_folder.mkdir()
            prediction_folder.mkdir()

            write_nifti(array, prediction_folder / 'patientID1.nii.gz')

            with self.assertRaises(FileNotFoundError):
                evaluate.main(ground_truth_folder=str(ground_truth_folder),
                              prediction_folder=str(prediction_folder))


if __name__ == '__main__':
    unittest.main()
