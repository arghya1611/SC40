#!/usr/bin/env python3
"""
extract_mpa_columns.py
----------------------
Extracts 4 columns (clade_name, clade_taxid, relative_abundance, estimated_number_of_reads_from_the_clade)
from MetaPhlAn4 'rel_ab_w_read_stats' output files and writes cleaned .tsv files.

Usage:
    python extract_mpa_columns.py -i "*_mpa_taxonomy.tsv"
"""

import argparse
import glob
import os
import pandas as pd

def parse_args():
    p = argparse.ArgumentParser(description="Extract key columns from MetaPhlAn4 outputs.")
    p.add_argument("-i", "--input_pattern", required=True,
                   help="Input file pattern, e.g. '*_mpa_taxonomy.tsv'")
    return p.parse_args()

def clean_metaphlan_file(filepath):
    """Extract desired columns from MetaPhlAn4 output."""
    with open(filepath, "r") as f:
        lines = [l.strip() for l in f if l.strip()]
    
    # Find header line
    header_line = None
    for i, l in enumerate(lines):
        if l.startswith("#clade_name") or l.startswith("clade_name"):
            header_line = i
            break
    if header_line is None:
        print(f"⚠️ No valid header found in {filepath}")
        return None
    
    # Extract data
    header = lines[header_line].replace("#", "").split("\t")
    data = [l.split("\t") for l in lines[header_line+1:]]
    df = pd.DataFrame(data, columns=header)
    
    # Select columns
    keep_cols = ["clade_name", "clade_taxid", "relative_abundance", "estimated_number_of_reads_from_the_clade"]
    df = df[keep_cols]
    
    # Save cleaned file
    out = os.path.splitext(filepath)[0] + "_clean.tsv"
    df.to_csv(out, sep="\t", index=False)
    print(f"✅ Cleaned file written: {out}")
    return out

def main():
    args = parse_args()
    files = sorted(glob.glob(args.input_pattern))
    if not files:
        print("No files found!")
        return
    
    print(f"🔍 Found {len(files)} MetaPhlAn files.\n")
    for f in files:
        clean_metaphlan_file(f)

if __name__ == "__main__":
    main()
