# Pathology Annotation Standalone

## Purpose
This standalone module analyzes and visualizes pathology spot annotations from Visium sample data.

## Data Source and Citation
The data used in this workflow are based on the colorectal cancer spatial transcriptomics dataset from:

Valdeolivas, A., Amberg, B., Giroud, N. et al. Profiling the heterogeneity of colorectal cancer consensus molecular subtypes using spatial transcriptomics. npj Precis. Onc. 8, 10 (2024). https://doi.org/10.1038/s41698-023-00488-4

If you use this workflow, please cite the publication above and follow the original data usage terms.

## Required File Structure (Diagram)
Use this folder/file structure so notebook imports and relative paths work correctly:

```text
pathology_annotation_standalone/
├── README.md
├── requirements.txt
├── notebooks/
│   └── pathology_annotations_exploration.ipynb
├── scripts/
│   ├── annotation_analysis_utils.py
│   ├── path_annotations.py
│   └── spot_annotations.py
└── customization/
	├── custom_standardization_template.py
	└── my_standardization.py            # optional user file
```

Important:
- The optional user file `my_standardization.py` can have any filename, but it should stay in `customization/`.

## Required Data Structure (Loaded by Notebook)
The notebook also expects specific external data layout configured in setup cell 3 via:
- raw_PATH
- processed_PATH

### 1) Processed sample data (images + spot geometry source)
`processed_PATH` must contain patient folders and sample `.cp` folders.

```text
processed_PATH/
├── SN123/
│   ├── SN123_A551763_Rep1.cp/
│   │   ├── pyramid_0.h5
│   │   ├── annot_0.json            # or annot_0.json.gz
│   │   └── ...
│   ├── SN123_A595688_Rep1.cp/
│   └── ...
├── SN124/
│   ├── SN124_A551763_Rep2.cp/
│   │   ├── pyramid_0.h5
│   │   ├── annot_0.json            # or annot_0.json.gz
│   │   └── ...
│   └── ...
├── SN048/
│   └── ...
└── SN84/
	└── ...
```

Required files per sample folder:
- `pyramid_0.h5` (used for image loading)
- `annot_0.json` or `annot_0.json.gz` (used for spot coordinates and radii)

### 2) Raw pathology annotation labels
`raw_PATH` must contain the `Pathology_SpotAnnotations` folder with per-sample CSV files:

```text
raw_PATH/
└── Pathology_SpotAnnotations/
	├── Pathologist_Annotations_SN123_A551763_Rep1.csv
	├── Pathologist_Annotations_SN123_A595688_Rep1.csv
	├── Pathologist_Annotations_SN124_A551763_Rep2.csv
	└── ...
```

CSV naming rule used by the notebook:
- `Pathologist_Annotations_{sample}.csv`

If either the processed sample files or pathology CSV files are missing for a sample, that sample will be skipped or reported with an error in output.

## What it does
- Loads and standardizes pathologist annotation labels
- Computes per-sample annotation composition
- Visualizes all-sample overlays and selected-sample overlays
- Renders high-resolution overlays for requested samples
- Supports user-provided standardization dictionaries
- Supports user-provided annotation colors for overlays and plots

## Custom Dictionary Setup
In notebook setup cell 3, set:
- CUSTOM_STANDARDIZATION_SCRIPT (path to your Python mapping script)
- CUSTOM_PRIMARY_MAPPING_NAME (dictionary variable name, usually annotation_normalization)
- CUSTOM_SECONDARY_MAPPING_NAME (optional second dictionary variable, usually annotation_no_degrees)

If CUSTOM_STANDARDIZATION_SCRIPT is None, default mappings from scripts/path_annotations.py are used.

## Custom Standardization Dictionary Format
The custom Python script must define:
- annotation_normalization (dict)

Optional in the same script:
- annotation_no_degrees (dict)

If `annotation_no_degrees` is missing, the loader reuses `annotation_normalization`.

Expected format:
- Keys are canonical annotation names.
- Values are lists of raw labels that should map to the canonical key.

Example:

```python
annotation_normalization = {
	"dysplastic": ["tumor", "Tumor", "tumor&stroma", "Tumor and stroma"],
	"normal": ["lamina propria"]
}
```

Example setup values in notebook cell 3:

```python
CUSTOM_STANDARDIZATION_SCRIPT = NOTEBOOK_DIR.parent / 'customization' / 'my_standardization.py'
CUSTOM_PRIMARY_MAPPING_NAME = 'annotation_normalization'
CUSTOM_SECONDARY_MAPPING_NAME = 'annotation_no_degrees'
```

## Custom Color Setup
In notebook setup cell 3, set CUSTOM_ANNOTATION_COLORS to a list of colors.

Important:
- The list order must match sorted annotation keys exactly.
- The list length must equal the number of annotation keys.
- If you do not provide colors (CUSTOM_ANNOTATION_COLORS = None), colors are auto-generated.

How to set colors safely:
1. Run setup and annotation-loading cells once.
2. Copy the printed `sorted_annots` order.
3. Set `CUSTOM_ANNOTATION_COLORS` in the exact same order and with equal length.
4. Re-run from cell 3 onward.

Example:

```python
CUSTOM_ANNOTATION_COLORS = [
	'#264653', '#2A9D8F', '#E9C46A', '#F4A261', '#E76F51'
]
```

## Troubleshooting
- Wrong custom script path: `FileNotFoundError`
- Missing required dictionary in custom script: `ValueError`
- Color list length differs from annotation key count: `ValueError`

## Recommended Workflow
1. Configure dataset paths in notebook cell 3.
2. Optionally set custom dictionary script path and dictionary names.
3. Run load/standardize cell and inspect printed `sorted_annots`.
4. Optionally set custom colors in the same order.
5. Re-run visualization cells.

## Notes
- The notebook currently points to the same dataset mount paths used in your main project.
- If you move this folder to a different machine, update the path variables in notebook cell 3.
