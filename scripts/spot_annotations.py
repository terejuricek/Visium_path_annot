import gzip
import json
from pathlib import Path
from typing import List, Optional, Tuple, Union

import h5py
import numpy as np
import pandas as pd


class PyramidMetadata:
    def __init__(self, h5_path: Union[str, Path]):
        self.path = Path(h5_path)
        if not self.path.exists():
            raise FileNotFoundError(f"Pyramid file not found: {h5_path}")

        with h5py.File(str(self.path), "r") as f:
            self.attrs = dict(f.attrs)
            self.mpp_x = float(self.attrs.get("mpp_x", np.nan))
            self.mpp_y = float(self.attrs.get("mpp_y", np.nan))
            self.mag_step = float(self.attrs.get("mag_step", 2.0))
            self.max_level = int(self.attrs.get("max_level", 0))
            self.extent = np.array(self.attrs.get("extent", []))

            if not np.isnan(self.mpp_x) and not np.isnan(self.mpp_y):
                self.base_mpp = 0.5 * (self.mpp_x + self.mpp_y)
            else:
                self.base_mpp = None

    def get_mpp_for_level(self, level: int) -> float:
        if self.base_mpp is None:
            raise RuntimeError("Base MPP not available in pyramid attributes")
        return float(self.base_mpp * (self.mag_step ** level))

    def get_extent_for_level(self, level: int) -> Tuple[int, int]:
        if self.extent.size == 0:
            raise RuntimeError("Extent information not available in pyramid")
        if self.extent.shape[0] == 2 and level < self.extent.shape[1]:
            return int(self.extent[0, level]), int(self.extent[1, level])
        raise ValueError(f"Invalid level {level} (max: {self.extent.shape[1] - 1})")

    def get_available_levels(self) -> List[int]:
        if self.extent.size > 0:
            return list(range(self.extent.shape[1]))
        return list(range(self.max_level + 1))


def load_spot_annotations(json_path: Union[str, Path]) -> Tuple[pd.DataFrame, dict]:
    json_path = Path(json_path)
    if not json_path.exists():
        raise FileNotFoundError(f"Annotation file not found: {json_path}")

    if json_path.suffix == ".gz":
        with gzip.open(json_path, "rb") as f:
            annot_dict = json.loads(f.read())
    else:
        with open(json_path, "r", encoding="utf-8") as f:
            annot_dict = json.load(f)

    metadata = {
        "name": annot_dict.get("name", ""),
        "mpp": annot_dict.get("mpp", None),
        "image_shape": annot_dict.get("image_shape", {}),
    }

    spots = []
    layers = annot_dict.get("annotations", {})
    for layer_name, objects in layers.items():
        for obj in objects:
            center = obj.get("center")
            if center is None or len(center) < 2:
                continue
            spots.append(
                {
                    "spot_name": obj.get("name", "unknown"),
                    "x": float(center[0]),
                    "y": float(center[1]),
                    "radius": float(obj.get("radius", 0.0)),
                    "layer": layer_name,
                }
            )

    spots_df = pd.DataFrame(spots)
    if len(spots_df) == 0:
        raise ValueError("No spot annotations found in JSON file")

    return spots_df, metadata


def rescale_coordinates(
    spots_df: pd.DataFrame,
    annotation_mpp: float,
    target_level: int,
    pyramid: PyramidMetadata,
) -> pd.DataFrame:
    level_mpp = pyramid.get_mpp_for_level(target_level)
    scale = annotation_mpp / level_mpp

    result_df = spots_df.copy()
    result_df["x_level"] = spots_df["x"] * scale
    result_df["y_level"] = spots_df["y"] * scale
    result_df["radius_level"] = spots_df["radius"] * scale
    result_df["pyramid_level"] = target_level
    result_df["level_mpp"] = level_mpp
    result_df["scale_factor"] = scale
    return result_df


def load_and_rescale_spots(
    sample_path: Union[str, Path],
    target_level: int = 0,
    output_csv: Optional[Union[str, Path]] = None,
) -> pd.DataFrame:
    sample_path = Path(sample_path)

    json_path = sample_path / "annot_0.json"
    if not json_path.exists():
        json_path = sample_path / "annot_0.json.gz"
    if not json_path.exists():
        raise FileNotFoundError(f"No annotation file found in {sample_path}")

    pyramid_path = sample_path / "pyramid_0.h5"
    if not pyramid_path.exists():
        raise FileNotFoundError(f"No pyramid file found in {sample_path}")

    spots_df, metadata = load_spot_annotations(json_path)
    pyramid = PyramidMetadata(pyramid_path)

    annotation_mpp = metadata["mpp"]
    if annotation_mpp is None:
        raise ValueError("Annotation MPP not found in metadata")

    spots_rescaled = rescale_coordinates(spots_df, annotation_mpp, target_level, pyramid)

    if output_csv is not None:
        output_csv = Path(output_csv)
        output_csv.parent.mkdir(parents=True, exist_ok=True)
        spots_rescaled.to_csv(output_csv, index=False)

    return spots_rescaled
