import re
import unicodedata
import importlib.util
from pathlib import Path
from typing import Optional

import h5py
import pandas as pd
import matplotlib.colors as mcolors
import seaborn as sns

from path_annotations import (
    annotation_no_degrees,
    annotation_normalization,
    find_annotation_key,
    find_annotation_key_nondegree,
)
from spot_annotations import load_and_rescale_spots


def sample_folder(processed_path: Path, patient: str, sample: str) -> Path:
    return processed_path / patient / f"{sample}.cp"


def pyramid_path(processed_path: Path, patient: str, sample: str) -> Path:
    return sample_folder(processed_path, patient, sample) / "pyramid_0.h5"


def pathologist_annot_path(raw_path: Path, sample: str) -> Path:
    return raw_path / "Pathology_SpotAnnotations" / f"Pathologist_Annotations_{sample}.csv"


def load_image(processed_path: Path, patient: str, sample: str, level: int) -> object:
    with h5py.File(pyramid_path(processed_path, patient, sample), "r") as f:
        return f[str(level)]["data"][:]


def get_spots(processed_path: Path, patient: str, sample: str, level: int) -> pd.DataFrame:
    return load_and_rescale_spots(sample_path=sample_folder(processed_path, patient, sample), target_level=level)


def load_standardization_from_python(
    custom_script_path: Optional[Path] = None,
    primary_mapping_name: str = "annotation_normalization",
    secondary_mapping_name: str = "annotation_no_degrees",
) -> tuple[dict, dict]:
    if custom_script_path is None:
        return annotation_normalization, annotation_no_degrees

    custom_script_path = Path(custom_script_path)
    if not custom_script_path.exists():
        raise FileNotFoundError(f"Custom mapping script not found: {custom_script_path}")

    module_name = f"custom_annotation_mapping_{custom_script_path.stem}"
    spec = importlib.util.spec_from_file_location(module_name, str(custom_script_path))
    if spec is None or spec.loader is None:
        raise RuntimeError(f"Unable to import custom mapping script: {custom_script_path}")

    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)

    primary_mapping = getattr(module, primary_mapping_name, None)
    secondary_mapping = getattr(module, secondary_mapping_name, None)

    if not isinstance(primary_mapping, dict):
        raise ValueError(
            f"'{primary_mapping_name}' was not found as a dictionary in {custom_script_path}"
        )

    if secondary_mapping is None:
        secondary_mapping = primary_mapping
    if not isinstance(secondary_mapping, dict):
        raise ValueError(
            f"'{secondary_mapping_name}' was found but is not a dictionary in {custom_script_path}"
        )

    return primary_mapping, secondary_mapping


def _canon_label(s: str) -> str:
    s = unicodedata.normalize("NFKC", str(s)).strip().lower()
    s = s.replace("&", " and ")
    s = re.sub(r"[^a-z0-9]+", "_", s)
    s = re.sub(r"_+", "_", s).strip("_")
    return s


def _build_reverse_annotation_map(mapping: dict) -> dict:
    rev = {}
    for key, variants in mapping.items():
        key_s = str(key).strip()
        rev[key_s] = key_s
        rev[_canon_label(key_s)] = key_s
        for v in variants:
            v_s = str(v).strip()
            rev[v_s] = key_s
            rev[_canon_label(v_s)] = key_s
    return rev


def _find_annotation_key_from_mapping(annotation: str, mapping: dict) -> Optional[str]:
    for key, variants in mapping.items():
        if annotation in variants:
            return key
    return None


_REVERSE_ANNOT_MAP_FULL = _build_reverse_annotation_map(annotation_normalization)
_REVERSE_ANNOT_MAP_NODEG = _build_reverse_annotation_map(annotation_no_degrees)


def normalize_annotation_label(
    raw_label,
    primary_mapping: Optional[dict] = None,
    secondary_mapping: Optional[dict] = None,
) -> str:
    primary_mapping = primary_mapping or annotation_normalization
    secondary_mapping = secondary_mapping or annotation_no_degrees

    reverse_primary = _build_reverse_annotation_map(primary_mapping)
    reverse_secondary = _build_reverse_annotation_map(secondary_mapping)

    if pd.isna(raw_label):
        return "No annotation"
    s = str(raw_label).strip()
    if not s:
        return "No annotation"

    if s in reverse_primary:
        return reverse_primary[s]
    if s in reverse_secondary:
        return reverse_secondary[s]

    cs = _canon_label(s)
    if cs in reverse_primary:
        return reverse_primary[cs]
    if cs in reverse_secondary:
        return reverse_secondary[cs]

    mapped = _find_annotation_key_from_mapping(s, primary_mapping)
    if mapped is not None:
        return mapped
    mapped = _find_annotation_key_from_mapping(s, secondary_mapping)
    if mapped is not None:
        return mapped

    return find_annotation_key(s) or find_annotation_key_nondegree(s) or s


def load_pathologist_annotations_standardized(
    raw_path: Path,
    sample: str,
    primary_mapping: Optional[dict] = None,
    secondary_mapping: Optional[dict] = None,
) -> Optional[pd.DataFrame]:
    p = pathologist_annot_path(raw_path, sample)
    if not p.exists():
        return None

    parsed = None
    for sep in ["\t", ",", ";", "|"]:
        try:
            df = pd.read_csv(p, sep=sep)
            if len(df.columns) >= 2:
                parsed = df
                break
        except Exception:
            continue

    if parsed is None:
        return None

    parsed.columns = parsed.columns.str.strip()
    parsed = parsed.rename(columns={parsed.columns[0]: "Barcode", parsed.columns[1]: "Pathologist Annotations"})
    parsed["annotation_standardized"] = parsed["Pathologist Annotations"].apply(
        lambda x: normalize_annotation_label(
            x,
            primary_mapping=primary_mapping,
            secondary_mapping=secondary_mapping,
        )
    )
    parsed["Barcode"] = parsed["Barcode"].astype(str).str.strip()
    return parsed


def build_annotation_color_map(
    annotation_keys: list[str],
    user_colors: Optional[list[str]] = None,
    no_annotation_color: str = "#CCCCCC",
    palette_name: str = "Spectral",
) -> dict[str, str]:
    if user_colors is not None:
        if len(user_colors) != len(annotation_keys):
            raise ValueError(
                "Length of user_colors must exactly match the number of annotation keys. "
                f"Got {len(user_colors)} colors for {len(annotation_keys)} keys."
            )
        colors = [mcolors.to_hex(c) for c in user_colors]
    else:
        palette = sns.color_palette(palette_name, n_colors=max(len(annotation_keys), 1))
        colors = [mcolors.rgb2hex(c) for c in palette]

    color_map = {k: colors[i] for i, k in enumerate(annotation_keys)}
    color_map["No annotation"] = mcolors.to_hex(no_annotation_color)
    return color_map


def merge_spots_and_annotations(spots_df: pd.DataFrame, annot_df: Optional[pd.DataFrame]) -> pd.DataFrame:
    spots = spots_df.copy()
    spots["barcode"] = spots["spot_name"].astype(str).str.split("-").str[1:].str.join("-")
    if annot_df is None:
        spots["annotation_standardized"] = "No annotation"
        return spots

    out = spots.merge(
        annot_df[["Barcode", "annotation_standardized"]],
        left_on="barcode",
        right_on="Barcode",
        how="left",
    )
    out["annotation_standardized"] = out["annotation_standardized"].fillna("No annotation")
    return out
