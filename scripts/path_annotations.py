annotation_normalization = {
    "IC_aggregate_stroma_or_muscularis": [
        "IC aggragate_stroma or muscularis",
        "IC aggreates_stroma or muscularis",
        "IC aggregate_muscularis or stroma",
        "IC aggregate_stroma or muscularis"
    ],
    "IC_aggregate_connective_tissue": [
        "IC aggreagate_connective tissue"
    ],
    "IC_aggregate_submucosa": [
        "IC aggregate submucosa",
        "IC aggregate_submucosa",
        "IC aggregregate_submucosa"
    ],
    "connective_tissue_edema": [
        "connective tissue_1_edema"
    ],
    "connective_tissue_fibroblastic_IC_low": [
        "connective tissue_2_fibroblastic_IC low"
    ],
    "connective_tissue_fibroblastic_IC_med": [
        "connective tissue_3_fibroblastic_IC med"
    ],
    "connective_tissue_muscularis_IC_low": [
        "connective tissue_4_muscularis_IC low"
    ],
    "connective_tissue_hemosiderin": [
        "connective tissue_6_hemosiderin?"
    ],
    "epithelium_submucosa": [
        "epitehlium&submucosa",
        "epithelium&submucosa"
    ],
    "epithelium_lamina_propria": [
        "epithelium&lam propria"
    ],
    "exclude": [
        "exclude"
    ],
    "glandular_tissue": [
        "glandular tissue"
    ],
    "lamina_propria": [
        "lamina propria"
    ],
    "muscularis_IC_med_to_high": [
        "muscularis_IC med to high"
    ],
    "non_neoplastic_epithelium": [
        "non neo epithelium"
    ],
    "squamous_epithelium": [
        "squamous epithelium"
    ],
    "stroma_desmoplastic_IC_low": [
        "stroma desmoplastic_IC low",
        "stroma_desmoplastic_IC low"
    ],
    "stroma_desmoplastic_IC_med_to_high": [
        "stroma desmoplastic_IC med to high",
        "stroma_desmoplastic_IC med to high"
    ],
    "stroma_fibroblastic_IC_low": [
        "stroma_fibroblastic_IC low"
    ],
    "stroma_fibroblastic_IC_med": [
        "stroma_fibroblastic_IC med",
        "stroma_fibroblastic_IC_med"
    ],
    "stroma_fibroblastic_IC_high": [
        "stroma_fibroblastic_IC high",
        "stroma_fibroblastic_IC_high"
    ],
    "submucosa": [
        "submucosa"
    ],
    "tumor": [
        "tumor"
    ],
    "tumor_stroma": [
        "tumor&stroma"
    ],
    "tumor_stroma_IC_low": [
        "tumor&stroma_IC low"
    ],
    "tumor_stroma_IC_med_to_high": [
        "tumor&stroma IC med to high",
        "tumor&stroma_IC med to high"
    ]
}

annotation_no_degrees = {
    "IC_aggregate_stroma_or_muscularis": [
        "IC aggragate_stroma or muscularis",
        "IC aggreates_stroma or muscularis",
        "IC aggregate_muscularis or stroma",
        "IC aggregate_stroma or muscularis"
    ],
    "IC_aggregate_connective_tissue": [
        "IC aggreagate_connective tissue"
    ],
    "IC_aggregate_submucosa": [
        "IC aggregate submucosa",
        "IC aggregate_submucosa",
        "IC aggregregate_submucosa"
    ],
    "connective_tissue_edema": [
        "connective tissue_1_edema"
    ],
    "connective_tissue_fibroblastic_IC": [
        "connective tissue_2_fibroblastic_IC low",
        "connective tissue_3_fibroblastic_IC med",
        "connective tissue_4_muscularis_IC low"
    ],
    "connective_tissue_hemosiderin": [
        "connective tissue_6_hemosiderin?"
    ],
    "epithelium_submucosa": [
        "epitehlium&submucosa",
        "epithelium&submucosa"
    ],
    "epithelium_lamina_propria": [
        "epithelium&lam propria"
    ],
    "exclude": [
        "exclude"
    ],
    "glandular_tissue": [
        "glandular tissue"
    ],
    "lamina_propria": [
        "lamina propria"
    ],
    "muscularis_IC": [
        "muscularis_IC med to high"
    ],
    "non_neoplastic_epithelium": [
        "non neo epithelium"
    ],
    "squamous_epithelium": [
        "squamous epithelium"
    ],
    "stroma_desmoplastic_IC": [
        "stroma desmoplastic_IC low",
        "stroma_desmoplastic_IC low",
        "stroma desmoplastic_IC med to high",
        "stroma_desmoplastic_IC med to high"
    ],
    "stroma_fibroblastic_IC": [
        "stroma_fibroblastic_IC low",
        "stroma_fibroblastic_IC med",
        "stroma_fibroblastic_IC high",
        "stroma_fibroblastic_IC_high"
    ],
    "submucosa": [
        "submucosa"
    ],
    "tumor": [
        "tumor"
    ],
    "tumor_stroma": [
        "tumor&stroma"
    ],
    "tumor_stroma_IC": [
        "tumor&stroma_IC low",
        "tumor&stroma IC med to high",
        "tumor&stroma_IC med to high"
    ]
}


def find_annotation_key(annotation: str, mapping: dict = annotation_normalization) -> str | None:
    for key, variants in mapping.items():
        if annotation in variants:
            return key
    return None


def find_annotation_key_nondegree(annotation: str, mapping: dict = annotation_no_degrees) -> str | None:
    for key, variants in mapping.items():
        if annotation in variants:
            return key
    return None
