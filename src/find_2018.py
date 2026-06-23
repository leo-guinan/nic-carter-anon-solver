from html.parser import HTMLParser
import re

class SimpleExtractor(HTMLParser):
    def __init__(self):
        super().__init__()
        self.lines = []
        self.skip = {'script', 'style', 'noscript'}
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
                self.lines.append(s)

s = SimpleExtractor()
s.feed(open('/tmp/complete_carter.html', encoding='utf-8', errors='ignore').read())

# Find all 2018 references
for i, line in enumerate(s.lines):
    if '2018' in line and len(line) < 200:
        context = ' '.join(s.lines[i:i+5])
        if len(context) > 300:
            print(f'{i}: {line[:120]}')
