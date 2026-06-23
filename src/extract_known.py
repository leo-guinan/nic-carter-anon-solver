from html.parser import HTMLParser
import re
import json
import os

class TextExtractor(HTMLParser):
    def __init__(self):
        super().__init__()
        self.text = []
        self.skip = {'script', 'style', 'noscript', 'nav', 'header', 'footer', 'svg'}
        self.depth = 0
    def handle_starttag(self, tag, attrs):
        if tag in self.skip:
            self.depth += 1
    def handle_endtag(self, tag):
        if tag in self.skip and self.depth > 0:
            self.depth -= 1
    def handle_data(self, data):
        if self.depth == 0:
            s = data.strip()
            if s:
                self.text.append(s)

def extract_posts_from_complete_carter(html_path='/tmp/complete_carter.html'):
    p = TextExtractor()
    p.feed(open(html_path, encoding='utf-8', errors='ignore').read())

    posts = []
    current_post = {'lines': []}
    current_date = 'unknown'

    for line in p.text:
        date_match = re.search(r'((?:January|February|March|April|May|June|July|August|September|October|November|December)\s+\d{1,2},?\s*\d{4})', line)
        if date_match:
            if current_post['lines']:
                posts.append({'date': current_date, 'lines': current_post['lines']})
            current_post = {'lines': [line]}
            current_date = date_match.group(1)
        else:
            current_post['lines'].append(line)

    if current_post['lines']:
        posts.append({'date': current_date, 'lines': current_post['lines']})

    return posts

def save_posts(posts, out_dir='data/known'):
    os.makedirs(out_dir, exist_ok=True)
    for i, post in enumerate(posts):
        text = ' '.join(post['lines'])
        # Only save posts with substantial text
        if len(text) > 500:
            fname = f"{out_dir}/{post['date'].replace(',', '').replace(' ', '_')}_carter_{i}.txt"
            with open(fname, 'w', encoding='utf-8') as f:
                f.write(text)
            print(f"Saved {fname} ({len(text)} chars)")

if __name__ == '__main__':
    posts = extract_posts_from_complete_carter()
    save_posts(posts)
