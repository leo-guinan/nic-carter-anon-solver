#!/usr/bin/env python3
"""
Probe arbitrary text against Nic Carter's known style profile.
Outputs distance and whether the text falls within known feature bounds.
"""
import sys
import os
import json
import argparse

# Add parent dir to path so we can import style_fingerprint
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from src.style_fingerprint import profile_distance, build_profile, load_corpus

PROFILE_PATH = 'data/nic_carter_style_profile.json'

def clean_text(text):
    """Load raw text (from file or string) into plain text."""
    if os.path.exists(text):
        with open(text, encoding='utf-8') as f:
            return f.read()
    return text

def probe(text):
    with open(PROFILE_PATH) as f:
        profile = json.load(f)
    dist = profile_distance(text, profile)
    ss = {}
    ls = {}
    pp = {}
    # Recompute features for display
    import re
    import numpy as np
    sentences = re.split(r'(?<=[.!?])\s+', text)
    lengths = [len(s.split()) for s in sentences if s.strip()]
    if lengths:
        ss['avg_sent_len'] = float(np.mean(lengths))
        ss['std_sent_len'] = float(np.std(lengths))
    words = re.findall(r"[A-Za-z]+(?:'[A-Za-z]+)?", text.lower())
    if words:
        ls['ttr'] = len(set(words)) / len(words)
        ls['avg_word_len'] = float(np.mean([len(w) for w in words]))
    pp['parenthetical_density'] = len(re.findall(r'\([^)]+\)', text)) / max(len(sentences), 1)
    pp['em_dash_density'] = (text.count('—') + text.count('--')) / max(len(sentences), 1)

    # Determine sigma-distance for key features
    feature_keys = ['avg_sent_len', 'parenthetical_density', 'em_dash_density', 'ttr']
    z_scores = {}
    for k in feature_keys:
        if k in ss:
            val = ss[k]
        elif k in pp:
            val = pp[k]
        elif k in ls:
            val = ls[k]
        else:
            continue
        mu = profile[k]['mean']
        sigma = profile[k]['std'] if profile[k]['std'] > 1e-9 else 1.0
        z_scores[k] = (val - mu) / sigma

    return {
        'euclidean_distance': dist,
        'z_scores': z_scores,
        'within_profile_bounds': all(abs(z) < 3 for z in z_scores.values()),
    }

def main():
    parser = argparse.ArgumentParser(description='Probe text against Nic Carter style profile')
    parser.add_argument('text', help='Text string or path to a file')
    parser.add_argument('--json', action='store_true', help='Output as JSON')
    args = parser.parse_args()

    text = clean_text(args.text)
    if not text.strip():
        print("Empty text provided.")
        sys.exit(1)

    result = probe(text)
    if args.json:
        print(json.dumps(result, indent=2))
    else:
        print(f"Euclidean distance: {result['euclidean_distance']:.3f}")
        print("Z-scores:")
        for k, v in result['z_scores'].items():
            print(f"  {k}: {v:+.2f}")
        print(f"Within profile bounds (|z|<3): {result['within_profile_bounds']}")

if __name__ == '__main__':
    main()
