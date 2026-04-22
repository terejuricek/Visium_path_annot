"""
Custom standardization template.

Use this file as a starting point for your own mapping.
Required: annotation_normalization dictionary.
Optional: annotation_no_degrees dictionary.
"""

annotation_normalization = {
    "tumor": [
        "tumor",
        "Tumor"
    ],
    "tumor_stroma": [
        "tumor&stroma",
        "Tumor and stroma"
    ],
    "lamina_propria": [
        "lamina propria"
    ]
}

# Optional fallback dictionary. If omitted, annotation_normalization is reused.
annotation_no_degrees = {
    "tumor": [
        "tumor",
        "Tumor"
    ],
    "tumor_stroma": [
        "tumor&stroma",
        "Tumor and stroma"
    ],
    "lamina_propria": [
        "lamina propria"
    ]
}
