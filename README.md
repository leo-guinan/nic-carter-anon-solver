# Nic Carter Anonymous Medium Article — Mindware Block

Repo for attacking the authorship anonym challenge: Nic Carter(@nic_carter) wrote one anonymous Medium article in 2018, not about crypto, under a pseudonym, with “pretty good uptake.” Find it.

## What This Repo Is For

Style-fingerprinting infrastructure for identifying anonymous Medium articles by comparing to a known-author style profile.

## What We Know

- Author: Nic Carter
- Year: 2018
- Topic: NOT crypto
- Platform: Medium
- Pseudonym: unknown
- Coverage: “pretty good uptake” on Medium
- Network hint: Hira (@hiraweb3) claims to have found it (“That prose is unmistakable”)

## Corpus

`data/known/` contains extracted texts from the bitcoinwords.github.io curated collection:
- 11 posts, 2018–2020
- Source: https://bitcoinwords.github.io/the-complete-carter
- Notice: this curated collection is COMPLETELY crypto-focused; the anonymous non-crypto post is NOT in this archive

## Style Profile

`data/nic_carter_style_profile.json` — aggregate stylistic signatures from the 11 known texts:
- avg_sent_len: 20.3 ± 2.2 words
- parenthetical_density: 10.3% ± 5.1%
- em_dash_density: 7.6% ± 3.0%
- ttr: 0.327 ± 0.054
- std_sent_len: 11.5 ± 2.7

## Commands

Build profile from known corpus:
```bash
python3 src/extract_known.py
python3 src/style_fingerprint.py
```

Probe arbitrary text against profile:
```bash
python3 src/probe.py "path/to/text.txt"
python3 src/probe.py "inline text here"
```

## Constraints

- Medium blocks direct automated retrieval (Cloudflare)
- Web search does not surface the anonymous post directly
- The post is under a pseudonym and is the ONLY article from that account
- Without a candidate set, this is a needle-in-haystack problem
- Known 2018 Nic Carter non-crypto posts (e.g., “On Writing”) are under his real name, not the pseudonym

## Current State

Repository with pipeline and style profile built. Candidate search blocked by Medium access controls and absence of a public candidate corpus.

## How to Advance This

1. Obtain a 2018 Medium non-crypto corpus (requires dataset or manual curation)
2. OR identify the pseudonym through other signals
3. OR access to Medium archives or datasets

The style fingerprinting pipeline is reusable. The main blocker is the candidate pool.
