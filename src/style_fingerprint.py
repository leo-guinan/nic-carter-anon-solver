"""
Style fingerprint for Nic Carter known texts.
Computes aggregate stylistic features from corpus for use in authorship probing.
"""
import os
import re
import json
import numpy as np
from collections import Counter

DIRECTORY = 'data/known'

def load_corpus(directory=DIRECTORY):
    texts = []
    files = sorted(os.listdir(directory))
    for fname in files:
        if fname.endswith('.txt'):
            with open(os.path.join(directory, fname), encoding='utf-8') as f:
                texts.append(f.read())
    return texts

def sentence_stats(text):
    sentences = re.split(r'(?<=[.!?])\s+', text)
    lengths = [len(s.split()) for s in sentences if s.strip()]
    if not lengths:
        return {'avg_sent_len': 0, 'std_sent_len': 0, 'count': 0}
    return {
        'avg_sent_len': float(np.mean(lengths)),
        'std_sent_len': float(np.std(lengths)),
        'count': len(lengths)
    }

def lexical_stats(text):
    words = re.findall(r"[A-Za-z]+(?:'[A-Za-z]+)?", text.lower())
    if not words:
        return {'ttr': 0, 'hapax': 0, 'avg_word_len': 0}
    types = len(set(words))
    hapax = sum(1 for w, c in Counter(words).items() if c == 1)
    return {
        'ttr': types / len(words),
        'hapax': hapax,
        'avg_word_len': float(np.mean([len(w) for w in words]))
    }

def punctuation_profile(text):
    pp = len(re.findall(r'\([^)]+\)', text))
    ex = text.count('!')
    que = text.count('?')
    emd = text.count('—') + text.count('--')
    sent = max(len(re.split(r'(?<=[.!?])\s+', text)), 1)
    return {
        'parenthetical_density': pp / sent,
        'exclamation_density': ex / sent,
        'question_density': que / sent,
        'em_dash_density': emd / sent,
        'colon_density': text.count(':') / sent,
        'semicolon_density': text.count(';') / sent,
    }

def build_profile(texts):
    global_stats = {
        'avg_sent_len': [],
        'std_sent_len': [],
        'ttr': [],
        'hapax': [],
        'avg_word_len': [],
        'parenthetical_density': [],
        'exclamation_density': [],
        'question_density': [],
        'em_dash_density': [],
        'colon_density': [],
        'semicolon_density': [],
    }
    for text in texts:
        ss = sentence_stats(text)
        ls = lexical_stats(text)
        pp = punctuation_profile(text)
        for k, v in ss.items():
            if k != 'count':
                global_stats[k].append(v)
        for k, v in ls.items():
            global_stats[k].append(v)
        for k, v in pp.items():
            global_stats[k].append(v)

    profile = {}
    for k, vals in global_stats.items():
        profile[k] = {
            'mean': float(np.mean(vals)),
            'std': float(np.std(vals)),
            'min': float(np.min(vals)),
            'max': float(np.max(vals)),
            'n': len(vals)
        }
    return profile

def profile_distance(text, profile):
    ss = sentence_stats(text)
    ls = lexical_stats(text)
    pp = punctuation_profile(text)
    feats = {}
    for k, v in ss.items():
        if k != 'count':
            feats[k] = v
    for k, v in ls.items():
        feats[k] = v
    for k, v in pp.items():
        feats[k] = v

    # Euclidean distance in normalized feature space
    dist = 0.0
    count = 0
    for k, val in feats.items():
        if k in profile:
            mu = profile[k]['mean']
            sigma = profile[k]['std'] if profile[k]['std'] > 1e-9 else 1.0
            dist += ((val - mu) / sigma) ** 2
            count += 1
    return np.sqrt(dist) if count else 999.0

if __name__ == '__main__':
    texts = load_corpus()
    if not texts:
        print("No texts found in data/known/")
        exit(1)
    profile = build_profile(texts)
    with open('data/nic_carter_style_profile.json', 'w') as f:
        json.dump(profile, f, indent=2)
    print(f"Profile built from {len(texts)} texts")
    print(json.dumps(profile, indent=2)[:2000])
