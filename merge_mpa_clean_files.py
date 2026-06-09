#!/usr/bin/env python3
"""
merge_mpa_clean_files.py
------------------------
Merges multiple *_mpa_taxonomy_clean.tsv files into two matrices:
1. Relative abundance
2. Estimated number of reads

Usage:
    python merge_mpa_clean_files.py -i "*_mpa_taxonomy_clean.tsv" -o merged_output
"""

import argparse
import glob
import os
import pandas as pd

def parse_args():
    p = argparse.ArgumentParser(description="Merge MetaPhlAn4 cleaned outputs into abundance and read matrices.")
    p.add_argument("-i", "--input_pattern", required=True,
                   help="Glob pattern for input files, e.g. '*_mpa_taxonomy_clean.tsv'")
    p.add_argument("-o", "--output_prefix", required=True,
                   help="Prefix for output files, e.g. 'merged_mpa'")
    return p.parse_args()

def load_mpa_file(filepath):
    """Load cleaned MetaPhlAn file as two DataFrames (rel_ab and reads)."""
    df = pd.read_csv(filepath, sep="\t")
    sample_name = os.path.basename(filepath).replace("_mpa_taxonomy_clean.tsv", "")
    rel_ab = df[["clade_name", "relative_abundance"]].rename(columns={"relative_abundance": sample_name})
    reads = df[["clade_name", "estimated_number_of_reads_from_the_clade"]].rename(columns={"estimated_number_of_reads_from_the_clade": sample_name})
    return rel_ab, reads

def main():
    args = parse_args()
    files = sorted(glob.glob(args.input_pattern))
    if not files:
        print("❌ No input files found.")
        return
    
    print(f"🔍 Found {len(files)} cleaned MetaPhlAn files.")
    
    rel_ab_list, reads_list = [], []
    for f in files:
        rel_ab, reads = load_mpa_file(f)
        rel_ab_list.append(rel_ab)
        reads_list.append(reads)
    
    # Merge by clade_name
    rel_ab_merged = rel_ab_list[0]
    reads_merged = reads_list[0]
    for df in rel_ab_list[1:]:
        rel_ab_merged = pd.merge(rel_ab_merged, df, on="clade_name", how="outer")
    for df in reads_list[1:]:
        reads_merged = pd.merge(reads_merged, df, on="clade_name", how="outer")
    
    # Fill missing values with 0
    rel_ab_merged.fillna(0, inplace=True)
    reads_merged.fillna(0, inplace=True)
    
    # Write outputs
    rel_ab_out = f"{args.output_prefix}_relative_abundance.tsv"
    reads_out = f"{args.output_prefix}_reads.tsv"
    rel_ab_merged.to_csv(rel_ab_out, sep="\t", index=False)
    reads_merged.to_csv(reads_out, sep="\t", index=False)
    
    print(f"✅ Wrote: {rel_ab_out}")
    print(f"✅ Wrote: {reads_out}")

if __name__ == "__main__":
    main()
