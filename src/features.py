# src/features.py
import pandas as pd
from functools import reduce
import mappings

def get_temporal_features(conn, cohort_df, end_date='20091231'):
    """Calculates CCI scores using only claims that occurred BEFORE the end_date."""
    print("Extracting temporal clinical features...")
    sources = [
        {'table': 'inpatient_claims',  'code_count': 10},
        {'table': 'outpatient_claims', 'code_count': 10},
        {'table': 'carrier_claims_A',  'code_count': 8},
        {'table': 'carrier_claims_B',  'code_count': 8}
    ]

    all_diagnoses = []
    for source in sources:
        table, limit = source['table'], source['code_count']
        cols = ['desynpuf_id'] + [f'icd9_dgns_cd_{i}' for i in range(1, limit + 1)]
        col_string = ", ".join(cols)

        query = f"SELECT {col_string} FROM {table} WHERE clm_from_dt <= '{end_date}'"
        try:
            df = pd.read_sql(query, conn)
            df = df[df['desynpuf_id'].isin(cohort_df['desynpuf_id'])]
            df_long = df.melt(id_vars='desynpuf_id', value_vars=cols[1:], value_name='code').dropna()
            all_diagnoses.append(df_long)
        except Exception as e:
            pass # Silently skip empty or missing tables in production

    full_history = pd.concat(all_diagnoses, ignore_index=True)
    patient_conditions = pd.DataFrame({'desynpuf_id': cohort_df['desynpuf_id'].unique()})

    for condition, prefixes in mappings.CHARLSON_MAPPING.items():
        pattern = f"^(?:{'|'.join(prefixes)})"
        matches = full_history[full_history['code'].str.contains(pattern, na=False, regex=True)]
        ids = matches['desynpuf_id'].unique()
        patient_conditions[condition] = patient_conditions['desynpuf_id'].isin(ids).astype(int)

    patient_conditions['cci_score'] = 0
    for condition, weight in mappings.CHARLSON_WEIGHTS.items():
        if condition in patient_conditions.columns:
            patient_conditions['cci_score'] += patient_conditions[condition] * weight

    return patient_conditions

def get_target_2010(conn, cohort_df):
    """Generates binary target for 2010 inpatient admissions."""
    print("Generating 2010 target labels...")
    query = "SELECT DISTINCT desynpuf_id FROM inpatient_claims WHERE clm_from_dt BETWEEN '20100101' AND '20101231'"
    hospitalized_patients = pd.read_sql(query, conn)
    
    df_target = cohort_df[['desynpuf_id']].copy()
    df_target['target'] = df_target['desynpuf_id'].isin(hospitalized_patients['desynpuf_id']).astype(int)
    return df_target

def get_beneficiary_features(conn, cohort_year=2009):
    """Extracts demographic and geographic features from the beneficiary file."""
    print(f"Extracting beneficiary demographics ({cohort_year})...")
    cols = [
        'desynpuf_id', 'bene_birth_dt', 'bene_sex_ident_cd', 'bene_race_cd',
        'sp_state_code', 'bene_county_cd', 'sp_alzhdmta', 'sp_chf', 'sp_chrnkidn', 
        'sp_cncr', 'sp_copd', 'sp_depressn', 'sp_diabetes', 'sp_ischmcht', 
        'sp_osteoprs', 'sp_ra_oa', 'sp_strketia'
    ]
    query = f"SELECT {', '.join(cols)} FROM beneficiary_{cohort_year}"
    df = pd.read_sql(query, conn)

    df['birth_year'] = df['bene_birth_dt'].str[:4].astype(int)
    df['age'] = cohort_year - df['birth_year']
    df['is_male'] = (df['bene_sex_ident_cd'] == '1').astype(int)
    df['race_cd'] = df['bene_race_cd'].astype(int)
    df['state_id'] = df['sp_state_code'].astype(int)
    df['county_id'] = (df['sp_state_code'].astype(str) + df['bene_county_cd'].astype(str)).astype(int)

    condition_cols = [c for c in cols if c.startswith('sp_') and c != 'sp_state_code']
    for c in condition_cols:
        df[c] = df[c].astype(int).map({1: 1, 2: 0})

    drop_cols = ['bene_birth_dt', 'bene_sex_ident_cd', 'bene_race_cd', 'sp_state_code', 'bene_county_cd', 'birth_year']
    return df.drop(columns=drop_cols)

def get_utilization_features(conn, end_date='20091231'):
    """Aggregates claim counts and costs."""
    print("Calculating historical utilization metrics...")
    table_configs = [
        ('inpatient_claims',  'SUM(clm_pmt_amt)'),
        ('outpatient_claims', 'SUM(clm_pmt_amt)'),
        ('carrier_claims_A',  "SUM(" + " + ".join([f"COALESCE(line_nch_pmt_amt_{i}, 0)" for i in range(1, 14)]) + ")"),
        ('carrier_claims_B',  "SUM(" + " + ".join([f"COALESCE(line_nch_pmt_amt_{i}, 0)" for i in range(1, 14)]) + ")")
    ]

    aggs = []
    for table, cost_logic in table_configs:
        query = f"SELECT desynpuf_id, COUNT(*) as count_{table}, {cost_logic} as cost_{table} FROM {table} WHERE clm_from_dt <= '{end_date}' GROUP BY desynpuf_id"
        try:
            aggs.append(pd.read_sql(query, conn))
        except Exception:
            pass

    if not aggs:
        return pd.DataFrame()

    df_util = reduce(lambda left, right: pd.merge(left, right, on='desynpuf_id', how='outer'), aggs).fillna(0)
    
    cost_cols = [c for c in df_util.columns if 'cost_' in c]
    count_cols = [c for c in df_util.columns if 'count_' in c]
    df_util['total_cost_2009'] = df_util[cost_cols].sum(axis=1)
    df_util['total_claims_2009'] = df_util[count_cols].sum(axis=1)
    
    return df_util

def build_master_table(conn, df_cohort):
    """Orchestrates feature extraction and merges into final modeling matrix."""
    df_demo = get_beneficiary_features(conn, 2009)
    df_cci = get_temporal_features(conn, df_cohort, end_date='20091231')
    df_util = get_utilization_features(conn, end_date='20091231')
    df_target = get_target_2010(conn, df_cohort)

    print("Merging feature spaces...")
    master = df_demo.merge(df_cci, on='desynpuf_id', how='left')
    master = master.merge(df_util, on='desynpuf_id', how='left')
    master = master.merge(df_target, on='desynpuf_id', how='left')

    return master.fillna(0)