"""Bring the verified finding and saved case into the page opening."""
from pathlib import Path

page = Path("website/dist/index.html")
html = page.read_text()
evidence = Path("FINDINGS.md").read_text()
assert all(value in evidence for value in ('0.083', '0.211', '60'))
start = html.index('          <p class="lede" id="question">')
end = html.index('\n        </div>', start)
background = html[start:end]
button = '<button id="open-saved" type="button" class="primary">Open this gridworld in the bench</button>'
assert html.count(button) == 1
opening = '''          <p class="opening-result">In 60 synthetic gridworlds, the regret model’s lead did not detectably shrink when segments grew from 3 to 10 actions. The <strong>95% interval spanned −0.083 to 0.211</strong>, so the result is inconclusive.</p>
          <p><button id="open-saved" type="button" class="primary needs-data">Inspect a saved gridworld</button></p>
          <details>
            <summary>Paper result and comparison details</summary>
''' + background + '''
          </details>'''
page.write_text((html[:start] + opening + html[end:]).replace('          ' + button + '\n', '', 1))
