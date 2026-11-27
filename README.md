# Rainfall adjustment and reference uncertainty in northern Algeria

Analysis code supporting SDG 15.3.1 methodological sensitivity and reference-agreement assessment.

Data and comprehensive reference Excel: https://doi.org/10.5281/zenodo.24590871

## Tested reference calculation

```console
python reproduce_landcover.py --workbook /path/to/Final_reference_1850_reviewed.xlsx --expected /path/to/Zenodo_Data/results/landcover_agreement_1850.json --out /path/to/new_outputs
```

Python 3.10+ standard library only. The script reads the Excel workbook directly and reproduces all nine I1, I2 and unified-reference estimates for 2000, 2015 and 2022, including normal-approximation intervals and weighted error matrices. It was run and checked against independently computed expected results. Valid final denominators are 977, 1,815 and 1,754; corresponding unified agreement is 72.8%, 68.8% and 69.7%. Year 2000 is exploratory and has 873 NoData records. No separate 2025 accuracy is inferred from a 2022 map.

## Original analysis sources

`scripts/legacy_qgis`, `scripts/legacy_drivers`, `scripts/legacy_livestock`, `scripts/legacy_sensitivity` and `scripts/gee` retain the original source scripts. They require local paths, source datasets and suitable QGIS/GDAL, scientific-Python and compiled TreeSHAP environments. They are archived for transparency; the complete raster workflow and model training were not rerun from this compact deposit. Legacy comments do not override the manuscript's scenario-based, non-causal interpretation. See REPRODUCIBILITY.md.

The reference material is released only as the comprehensive Excel on Zenodo, without images or reference CSVs. The separate 300-cell productivity point files are not distributed in this release; this limits independent reproduction of that check. No validation images are stored in this repository.

Authors: Mohamed Gana; Aziz Meliani; Zouhir Zeghdani; Chaima Touaba. Affiliations and ORCIDs: AUTHORS.md and CITATION.cff. Corresponding author: gana.mohammed@umc.edu.dz.

Code license: MIT. Author-owned data/documentation: CC BY 4.0. Version 1.1.0.

## Download complete source structure

[GitHub_Code_v1.1.0.zip](GitHub_Code_v1.1.0.zip) contains all 38 source/documentation files, including the original scripts in their directory structure. Extract it to obtain the `GitHub_Code` directory; inside that archive the portable command is `python analysis/reproduce_landcover.py ...`. The standalone root script is identical.
