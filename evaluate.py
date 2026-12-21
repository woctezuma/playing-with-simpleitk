import argparse
import sys
from pathlib import Path

import numpy as np
import SimpleITK as sitk


def get_label_values(array):
    labels = [int(label) for label in np.unique(array) if label > 0]

    return labels


def dice_score_per_label(ground_truth_array,
                         prediction_array,
                         labels=None):
    if labels is None:
        labels = sorted(set(get_label_values(ground_truth_array))
                        | set(get_label_values(prediction_array)))

    dice_scores = dict()

    for label in labels:
        ground_truth_mask = ground_truth_array == label
        prediction_mask = prediction_array == label

        denominator = np.sum(ground_truth_mask) + np.sum(prediction_mask)

        if denominator == 0:
            continue

        dice_scores[label] = 2.0 * np.sum(ground_truth_mask & prediction_mask) / denominator

    return dice_scores


def evaluate_prediction(ground_truth_file_name,
                        prediction_file_name,
                        labels=None):
    ground_truth_image = sitk.ReadImage(str(ground_truth_file_name))
    prediction_image = sitk.ReadImage(str(prediction_file_name))

    for attribute in ['GetSize', 'GetSpacing', 'GetOrigin', 'GetDirection']:
        ground_truth_geometry = getattr(ground_truth_image, attribute)()
        prediction_geometry = getattr(prediction_image, attribute)()

        if ground_truth_geometry != prediction_geometry:
            raise ValueError('Mismatched {} between ground truth {} and prediction {}: {} != {}'.format(
                attribute,
                ground_truth_file_name,
                prediction_file_name,
                ground_truth_geometry,
                prediction_geometry
            ))

    ground_truth_array = sitk.GetArrayFromImage(ground_truth_image)
    prediction_array = sitk.GetArrayFromImage(prediction_image)

    return dice_score_per_label(ground_truth_array, prediction_array, labels=labels)


def main(ground_truth_folder=None,
         prediction_folder=None,
         file_pattern='*.nii.gz',
         labels=None):
    if ground_truth_folder is None:
        ground_truth_folder = 'data/output/labelsTr/'

    if prediction_folder is None:
        prediction_folder = ground_truth_folder

    ground_truth_folder = Path(ground_truth_folder)
    prediction_folder = Path(prediction_folder)

    prediction_file_list = sorted(prediction_folder.glob(file_pattern))

    if not prediction_file_list:
        print('No prediction file found in {} with pattern {}'.format(
            prediction_folder,
            file_pattern
        ), file=sys.stderr)

        return False

    dice_scores_per_label = dict()

    evaluated_file_names = set()

    for prediction_file_name in prediction_file_list:
        file_name = prediction_file_name.name
        ground_truth_file_name = ground_truth_folder / file_name

        if not ground_truth_file_name.is_file():
            raise FileNotFoundError('No ground truth file found for prediction: {}'.format(
                ground_truth_file_name
            ))

        dice_scores = evaluate_prediction(ground_truth_file_name,
                                          prediction_file_name,
                                          labels=labels)

        print('{} ; Dice per label = {}'.format(
            file_name,
            {label: round(float(score), 3) for label, score in dice_scores.items()}
        ))

        evaluated_file_names.add(file_name)

        for label, score in dice_scores.items():
            dice_scores_per_label.setdefault(label, []).append(score)

    ground_truth_file_names = {path.name for path in ground_truth_folder.glob(file_pattern)}
    missing_file_names = sorted(ground_truth_file_names - evaluated_file_names)

    if missing_file_names:
        print('Warning: {} ground truth file(s) without prediction, excluded from averages: {}'.format(
            len(missing_file_names),
            missing_file_names
        ), file=sys.stderr)

    for label in sorted(dice_scores_per_label):
        scores = dice_scores_per_label[label]
        print('Label {} ; average Dice = {:.3f} (#patients={})'.format(
            label,
            np.mean(scores),
            len(scores)
        ))

    return True


def parse_args():
    parser = argparse.ArgumentParser(
        description='Evaluate predicted segmentations against ground truth with a Dice score per label.'
    )
    parser.add_argument('--ground-truth-folder',
                        default=None,
                        help='Folder with ground truth NIfTI files (default: data/output/labelsTr/).')
    parser.add_argument('--prediction-folder',
                        default=None,
                        help='Folder with predicted NIfTI files (default: same as ground truth).')
    parser.add_argument('--file-pattern',
                        default='*.nii.gz',
                        help='Glob pattern to list prediction files (default: *.nii.gz).')
    parser.add_argument('--labels',
                        nargs='+',
                        type=int,
                        default=None,
                        help='Labels to evaluate (default: all foreground labels of the ground truth).')

    return parser.parse_args()


if __name__ == '__main__':
    args = parse_args()
    success = main(ground_truth_folder=args.ground_truth_folder,
                   prediction_folder=args.prediction_folder,
                   file_pattern=args.file_pattern,
                   labels=args.labels)
    sys.exit(0 if success else 1)
