"""
Hematological Cell Classification Classes Configuration
Based on medical requirements from clinical document
"""

# Define comprehensive class mapping for 5-step pipeline
CLASS_MAPPING = {
    # Step 1: WBC vs Non-WBC (background objects)
    "wbc_detection": {
        0: "background",
        1: "wbc"
    },
    
    # Step 2: Nuclear morphology classification  
    "nuclear_morphology": {
        0: "multilobulated_nucleus",  # neutrophil, eosinophil, basophil
        1: "mononuclear_nucleus"      # lymphocyte, monocyte, blast cells
    },
    
    # Step 3: Mononuclear cell types classification
    "mononuclear_classification": {
        0: "normal_lymphocyte",       # Normal lymphocyte
        1: "normal_monocyte",         # Normal monocyte  
        2: "blast_cell"               # Any blast (myeloblast, lymphoblast, etc.)
    },
    
    # Step 4: Blast cell classification
    "blast_classification": {
        0: "myeloblast",              # AML lineage - needs different treatment
        1: "lymphoblast"              # ALL lineage - steroid-based treatment
    },
    
    # Step 5: Myeloblast subtype classification (APL detection)
    "myeloblast_subtype": {
        0: "non_apl_myeloblast",      # Regular AML - standard treatment
        1: "ap_promyelocytic",        # APL subtype - EMERGENCY ATRA/ATO treatment
    },
    
    # Final clinical decision classes
    "clinical_decision": {
        0: "normal_cell",             # No treatment needed
        1: "monitor",                 # Regular monitoring
        2: "standard_leukemia",       # Standard oncology referral
        3: "apl_emergency"            # IMMEDIATE ATRA/ATO treatment
    }
}

# Class definitions with clinical significance
CELL_TYPES = {
    # Normal cells
    "normal_lymphocyte": {
        "class_id": 0,
        "size": "8-12 μm",
        "nucleus": "Round/oval, dense chromatin",
        "cytoplasm": "Scant, pale blue",
        "clinical_action": "Normal - no action needed"
    },
    
    "normal_monocyte": {
        "class_id": 1, 
        "size": "12-18 μm",
        "nucleus": "Kidney-shaped/oval",
        "cytoplasm": "Abundant, gray-blue",
        "clinical_action": "Normal - no action needed"
    },
    
    # Blast cells
    "myeloblast": {
        "class_id": 2,
        "size": "10-20 μm", 
        "nucleus": "Round/oval, fine chromatin, prominent nucleoli",
        "cytoplasm": "Moderate, may contain Auer rods",
        "clinical_action": "AML - oncology referral, consider ATRA if APL suspected"
    },
    
    "lymphoblast": {
        "class_id": 3,
        "size": "10-18 μm",
        "nucleus": "Round, clumped chromatin, 1-2 nucleoli", 
        "cytoplasm": "Scant, basophilic, no granules",
        "clinical_action": "ALL - oncology referral, steroid-based induction"
    },
    
    # APL subtype
    "ap_promyelocytic": {
        "class_id": 4,
        "size": "12-20 μm",
        "nucleus": "Irregular, kidney-shaped",
        "cytoplasm": "Heavy granules, multiple Auer rods (faggot cells)",
        "clinical_action": "APL EMERGENCY - immediate ATRA/ATO treatment"
    },
    
    # Additional blast types
    "monoblast": {
        "class_id": 5,
        "size": "12-20 μm",
        "nucleus": "Round/oval, may be folded, fine chromatin, prominent nucleoli",
        "cytoplasm": "Abundant, grayish-blue, may show Golgi zone",
        "clinical_action": "AML - monocytic variant, oncology referral, cytochemical studies (NSE+)"
    },
    
    # Reactive/atypical cells
    "atypical_lymphocyte": {
        "class_id": 6,
        "size": "12-18 μm",
        "nucleus": "Varied (may be enlarged, irregular), chromatin may be less dense",
        "cytoplasm": "Increased amount, basophilic, may be vacuolated",
        "clinical_action": "Reactive changes - may indicate viral infection (EBV, CMV), consider clinical correlation"
    }
}

# Dataset configuration
DATASET_CONFIG = {
    "train_split": 0.7,
    "val_split": 0.15, 
    "test_split": 0.15,
    "min_samples_per_class": 100,  # Minimum samples required per class
    "target_image_size": 256,       # Standardized image size for MONAI
    "class_weights": {             # Handle class imbalance
        "normal_lymphocyte": 1.0,
        "normal_monocyte": 1.2,
        "myeloblast": 5.0,        # Rare - higher weight
        "lymphoblast": 3.0,       # Less rare than myeloblast
        "ap_promyelocytic": 10.0, # Very rare - highest weight
        "monoblast": 6.0,         # Rare blast type - high weight
        "atypical_lymphocyte": 2.0 # Reactive cells - moderate weight
    }
}

# Clinical priorities for evaluation metrics
CLINICAL_PRIORITIES = {
    "apl_sensitivity": 1.0,        # Highest priority - patient safety
    "apl_specificity": 0.9,        # High priority - avoid false positives
    "blast_sensitivity": 0.95,     # High priority - catch all blasts  
    "blast_specificity": 0.85,     # Moderate priority
    "normal_specificity": 0.90,    # Important - reduce false alarms
    "overall_accuracy": 0.80       # Good baseline accuracy
}

# Configuration loaded successfully
# Total cell types defined: {len(CELL_TYPES)}
# Clinical priorities configured: {len(CLINICAL_PRIORITIES)}