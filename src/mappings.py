"""
src/mappings.py

Clinical definitions and lookup tables for the Medicare Risk Scoring project.
Reference: Quan et al. (2005) "Coding Algorithms for Defining Comorbidities in ICD-9-CM"
"""

# ICD-9-CM prefixes for Charlson Comorbidity Index (Quan adaptation)
CHARLSON_MAPPING = {
    'MI':             ['410', '412'],
    'CHF':            ['428'],
    'PVD':            ['4439', '441', '7854', 'V434'],
    'Stroke':         ['430', '431', '432', '433', '434', '435', '436', '437', '438'],
    'Dementia':       ['290'],
    'COPD':           ['490', '491', '492', '493', '494', '495', '496', '500', '501', '502', '503', '504', '505', '5064'],
    'Rheum_Disease':  ['7100', '7101', '7104', '7140', '7141', '7142', '71481', '725'],
    'Peptic_Ulcer':   ['531', '532', '533', '534'],
    'Liver_Mild':     ['5712', '5715', '5716', '5714'],
    'Diabetes':       ['250'],
    'Diabetes_Comp':  ['2504', '2505', '2506', '2507'],
    'Paraplegia':     ['3441', '342'],
    'Renal_Disease':  ['582', '583', '585', '586', '588'],
    'Cancer':         ['140', '141', '142', '143', '144', '145', '146', '147', '148', '149', '150', '151', '152', '153', '154', '155', '156', '157', '158', '159', '160', '161', '162', '163', '164', '165', '170', '171', '172', '174', '175', '176', '179', '180', '181', '182', '183', '184', '185', '186', '187', '188', '189', '190', '191', '192', '193', '194', '195'],
    'Liver_Severe':   ['5722', '5723', '5724', '5728'],
    'Metastatic_Ca':  ['196', '197', '198', '199'],
    'HIV':            ['042', '043', '044']
}

# Scoring weights
CHARLSON_WEIGHTS = {
    'MI': 1, 'CHF': 1, 'PVD': 1, 'Stroke': 1, 'Dementia': 1, 'COPD': 1, 
    'Rheum_Disease': 1, 'Peptic_Ulcer': 1, 'Liver_Mild': 1, 'Diabetes': 1,
    'Diabetes_Comp': 2, 'Paraplegia': 2, 'Renal_Disease': 2, 'Cancer': 2,
    'Liver_Severe': 3, 'Metastatic_Ca': 6, 'HIV': 6
}