# Playing with SimpleITK and nnU-Net

[![Build status][build-image]][build]
[![Code coverage][codecov-image]][codecov]
[![Code Quality][codacy-image]][codacy]

This repository contains Python code to play with [SimpleITK](https://github.com/SimpleITK/SimpleITK) and [nnU-Net](https://github.com/MIC-DKFZ/nnUNet).

## Requirements

-   Install [Python 3.X](https://www.python.org/downloads/),
-   Install the required packages:

```bash
pip install -r requirements.txt
```

## Data

-   Download data from the [Combined (CT-MR) Healthy Abdominal Organ Segmentation](https://chaos.grand-challenge.org/Combined_Healthy_Abdominal_Organ_Segmentation/) (CHAOS) challenge,
-   Extract the archive to `data/`.

Alternatively, data can be found in [**Releases**](https://github.com/woctezuma/playing-with-simpleitk/releases) on Github.

## Usage

### Prepare data

-   Convert data from [DICOM](https://en.wikipedia.org/wiki/DICOM) to [NifTI](https://en.wikipedia.org/wiki/Neuroimaging_Informatics_Technology_Initiative) with SimpleITK:
```bash
python convert_to_nii.py
```

Options are available to select the data root, the modalities (e.g. `ct`, `mr`), and the patients:
```bash
python convert_to_nii.py --data-root data/ --modalities ct mr --patients 1 2 3
```

The ground truth is read from the folder of the first image modality (e.g. `MR/<patient>/Ground/` with `--modalities mr`), and channel indices follow the nnU-Net convention, starting at `_0000` for the first image modality.

-   Follow instructions for the folder structure of data, as [detailed for nnU-Net](https://github.com/MIC-DKFZ/nnUNet/blob/master/documentation/dataset_format.md).

### Train nnU-Net

-   Run the [`playing_with_pytorch.ipynb`][playing_with_pytorch] notebook.
[![Open In Colab][colab-badge]][playing_with_pytorch]

Training was performed with:
-   a training dataset of 5 images downsampled to 4x4x4mm,
-   no cross-validation (in which case the validation dataset is the same as the training dataset to find the best checkpoint and to decrease the learning rate).

Training for 1 epoch can require 2m30s, but up to 10m, depending on the machine which you obtained.

Results obtained after ~ 100 epochs are shown below:

![Training](https://raw.githubusercontent.com/wiki/woctezuma/playing-with-simpleitk/img/training.png)

where:
-   training loss is in blue,
-   validation loss is in red,
-   evaluation metric (to maximize) is in green.

In terms of Dice scores, the average is:
-   99.1% for the 5 patients of the training data,
-   94.8% for the 15 patients of the validation data (training data not used).

### Evaluate segmentations

-   Compute the Dice score per label (organ) between predicted segmentations and ground truth:
```bash
python evaluate.py --ground-truth-folder data/output/labelsTr/ --prediction-folder path/to/predictions/
```

Labels present in either the ground truth or the prediction are evaluated. For each patient, a label absent from both is skipped, and ground truth files without a matching prediction are reported and excluded from the averages. Images with mismatched size, spacing, origin, or direction raise an error.

## References

-   [Github repository](https://github.com/SimpleITK/SimpleITK) for SimpleITK,
-   [Notebooks](https://github.com/InsightSoftwareConsortium/SimpleITK-Notebooks) for SimpleITK,
-   [Documentation](https://simpleitk.readthedocs.io/) for SimpleITK,
-   [nnU-Net](https://github.com/MIC-DKFZ/nnUNet),
-   [Combined (CT-MR) Healthy Abdominal Organ Segmentation](https://chaos.grand-challenge.org/Combined_Healthy_Abdominal_Organ_Segmentation/) (CHAOS) challenge,
-   Evaluation of segmentation results with [tools](https://github.com/emrekavur/CHAOS-evaluation) provided by organizers of CHAOS.

<!-- Definitions -->

[build]: <https://github.com/woctezuma/playing-with-simpleitk/actions>
[build-image]: <https://github.com/woctezuma/playing-with-simpleitk/workflows/build/badge.svg?branch=master>

[pyup]: <https://pyup.io/repos/github/woctezuma/playing-with-simpleitk/>
[dependency-image]: <https://pyup.io/repos/github/woctezuma/playing-with-simpleitk/shield.svg>
[python3-image]: <https://pyup.io/repos/github/woctezuma/playing-with-simpleitk/python-3-shield.svg>

[codecov]: <https://codecov.io/gh/woctezuma/playing-with-simpleitk>
[codecov-image]: <https://codecov.io/gh/woctezuma/playing-with-simpleitk/branch/master/graph/badge.svg>

[codacy]: <https://www.codacy.com/app/woctezuma/playing-with-simpleitk>
[codacy-image]: <https://api.codacy.com/project/badge/Grade/df2510e9694b409d94ae5ddc36d7f75b>

[playing_with_pytorch]: <https://colab.research.google.com/github/woctezuma/playing-with-simpleitk/blob/master/playing_with_pytorch.ipynb>

[colab-badge]: <https://colab.research.google.com/assets/colab-badge.svg>
