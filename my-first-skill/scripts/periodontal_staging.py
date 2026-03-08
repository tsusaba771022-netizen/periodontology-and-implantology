#!/usr/bin/env python3
"""
Periodontal Disease Staging & Grading Calculator
Based on the 2017 World Workshop Classification (AAP/EFP)
"""


def calculate_stage(cal_max: float, bone_loss_pct: float, tooth_loss: int,
                    furcation: int, mobility: int, complexity: dict) -> str:
    """
    Determine periodontal disease Stage (I-IV).

    Args:
        cal_max: Maximum clinical attachment level (mm)
        bone_loss_pct: Maximum radiographic bone loss (% of root length)
        tooth_loss: Number of teeth lost due to periodontitis
        furcation: Maximum furcation involvement (0=none, 1=Class I, 2=Class II, 3=Class III)
        mobility: Maximum tooth mobility (0=none, 1=Class I, 2=Class II, 3=Class III)
        complexity: dict with keys: 'max_pd' (probing depth), 'vertical_bone_loss' (bool),
                    'ridge_defect' (bool), 'bite_collapse' (bool), 'flaring' (bool),
                    'less_than_20_teeth' (bool)

    Returns:
        Stage as string: "Stage I", "Stage II", "Stage III", or "Stage IV"
    """
    # Stage IV complexity factors
    if (complexity.get('bite_collapse') or complexity.get('flaring') or
            complexity.get('less_than_20_teeth') or mobility == 3):
        return "Stage IV"

    # Stage III: tooth loss due to periodontitis or severe complexity
    if tooth_loss > 0 or furcation == 3 or complexity.get('ridge_defect'):
        return "Stage III"

    # Severity-based staging using CAL and bone loss
    if cal_max >= 5 or bone_loss_pct >= 50:
        return "Stage III"
    elif cal_max >= 3 or bone_loss_pct >= 15:
        if complexity.get('max_pd', 0) >= 6 or complexity.get('vertical_bone_loss'):
            return "Stage III"
        return "Stage II"
    elif 1 <= cal_max < 3 or bone_loss_pct < 15:
        return "Stage I"

    return "Stage I"


def calculate_grade(bone_loss_pct: float, age: int, smoking_ppd: float,
                    hba1c: float | None) -> str:
    """
    Determine periodontal disease Grade (A-C).

    Args:
        bone_loss_pct: Radiographic bone loss (% of root length)
        age: Patient age in years
        smoking_ppd: Cigarettes per day (0 if non-smoker)
        hba1c: HbA1c percentage (None if no diabetes)

    Returns:
        Grade as string: "Grade A", "Grade B", or "Grade C"
    """
    # Grade C modifiers (risk factors that upgrade to C)
    if smoking_ppd >= 10:
        return "Grade C"
    if hba1c is not None and hba1c >= 7.0:
        return "Grade C"

    # Primary criterion: % bone loss / age
    ratio = bone_loss_pct / age if age > 0 else 0

    if ratio >= 1.0:
        base_grade = "Grade C"
    elif ratio >= 0.5:
        base_grade = "Grade B"
    else:
        base_grade = "Grade A"

    # Grade B modifier: smoker < 10 cpd upgrades A -> B
    if smoking_ppd > 0 and base_grade == "Grade A":
        base_grade = "Grade B"

    return base_grade


def assess_implant_site(bone_height_mm: float, bone_width_mm: float,
                        keratinized_tissue_mm: float, isq: float | None = None) -> dict:
    """
    Basic implant site assessment.

    Args:
        bone_height_mm: Available bone height in mm
        bone_width_mm: Available bone width in mm
        keratinized_tissue_mm: Width of keratinized tissue in mm
        isq: Implant Stability Quotient (optional, for loading protocol)

    Returns:
        dict with assessment results
    """
    results = {}

    # Bone height assessment (minimum 10mm recommended for standard implants)
    if bone_height_mm >= 10:
        results['bone_height'] = 'Adequate for standard implant'
    elif bone_height_mm >= 8:
        results['bone_height'] = 'Consider short implant (6-8mm) or bone augmentation'
    else:
        results['bone_height'] = 'Bone augmentation likely required'

    # Bone width assessment (minimum 6mm for standard diameter, 5mm for narrow)
    if bone_width_mm >= 6:
        results['bone_width'] = 'Adequate for standard diameter implant'
    elif bone_width_mm >= 5:
        results['bone_width'] = 'Consider narrow diameter implant'
    else:
        results['bone_width'] = 'Horizontal augmentation required'

    # Keratinized tissue (≥2mm recommended peri-implant)
    if keratinized_tissue_mm >= 2:
        results['soft_tissue'] = 'Adequate keratinized tissue'
    else:
        results['soft_tissue'] = f'Insufficient keratinized tissue ({keratinized_tissue_mm}mm); consider soft tissue augmentation'

    # Loading protocol recommendation based on ISQ
    if isq is not None:
        if isq >= 70:
            results['loading_protocol'] = 'Immediate loading possible (ISQ ≥70)'
        elif isq >= 60:
            results['loading_protocol'] = 'Early loading (ISQ 60-69)'
        else:
            results['loading_protocol'] = 'Conventional loading recommended (ISQ <60)'

    return results


def main():
    print("=== Periodontal Staging & Grading Calculator ===\n")

    # Example case
    print("--- Example Case ---")
    print("Patient: 45-year-old, smoker 5 cpd, no diabetes")
    print("Max CAL: 4mm, Bone loss: 25%, Furcation: Class I\n")

    stage = calculate_stage(
        cal_max=4.0,
        bone_loss_pct=25.0,
        tooth_loss=0,
        furcation=1,
        mobility=0,
        complexity={'max_pd': 5, 'vertical_bone_loss': False}
    )

    grade = calculate_grade(
        bone_loss_pct=25.0,
        age=45,
        smoking_ppd=5,
        hba1c=None
    )

    print(f"Classification: {stage}, {grade}")
    print()

    print("--- Implant Site Assessment (Site #36) ---")
    print("Bone height: 9mm, Width: 7mm, KT: 1.5mm, ISQ: 72\n")

    implant = assess_implant_site(
        bone_height_mm=9.0,
        bone_width_mm=7.0,
        keratinized_tissue_mm=1.5,
        isq=72
    )

    for key, value in implant.items():
        print(f"  {key.replace('_', ' ').title()}: {value}")


if __name__ == "__main__":
    main()
