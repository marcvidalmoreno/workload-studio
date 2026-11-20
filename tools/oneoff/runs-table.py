# One-off (2026-11-20): Runs table becomes data-driven (sc-for) with sortable headers,
# info tooltips, a Shading | Bars switch with its legend, and mini bars.
import re

p = 'screens/Main.dc.html'
s = open(p, encoding='utf-8', newline='').read()
lines = s.split('\n')


def idx(pred, start=0):
    for i in range(start, len(lines)):
        if pred(lines[i]):
            return i
    raise Exception('not found')


th0 = idx(lambda l: l.strip() == '<sc-raw-thead>')
tb1 = idx(lambda l: l.strip() == '</sc-raw-tbody>')
box = idx(lambda l: 'overflow-x: auto' in l and 'border-radius: 12px' in l)
assert box == th0 - 2, (box, th0)


def head(key, label, tip, right=False, last=False):
    pad = 'padding: 12px 16px 12px 8px' if last else 'padding: 12px 8px'
    al = '; text-align: right' if right else ''
    tipcls = 'tiptext tip-right' if (right or last) else 'tiptext'
    if key != 'src':
        sortpart = (f'<button type="button" class="sortbtn" sc-camel-on-click="{{{{sort.{key}.go}}}}">{label}'
                    f'<span class="sorti" aria-hidden="true">{{{{sort.{key}.icon}}}}</span></button>')
        aria = f' aria-sort="{{{{sort.{key}.aria}}}}"'
    else:
        sortpart, aria = f'<span>{label}</span>', ''
    return (f'<sc-raw-th scope="col"{aria} style="{pad}; font-weight: 500; border-bottom: 1px solid #E4E4E0; vertical-align: bottom{al}">'
            f'<span class="th{" th-right" if right else ""}">{sortpart}<span class="tipwrap">'
            f'<button type="button" class="tip" aria-label="About {label.lower()}" aria-describedby="tip-{key}">i</button>'
            f'<span role="tooltip" id="tip-{key}" class="{tipcls}">{tip}</span></span></span></sc-raw-th>')


thead = '\n'.join([
    '<sc-raw-thead>', '<sc-raw-tr style="font-size: 12px; color: #5F5F5A">',
    '<sc-raw-th scope="col" style="padding: 12px 16px; font-weight: 500; border-bottom: 1px solid #E4E4E0; width: 40px"><span style="position: absolute; left: -9999px">Select</span></sc-raw-th>',
    head('name', 'Workload', 'Model, number format (FP8, BF16, INT8) and batch size that were benchmarked.'),
    head('hw', 'Hardware', 'Chip type and how many chips. Future chips don’t exist yet: their numbers are projected.'),
    head('status', 'Status', 'What the bench is doing now: Queued → Loading weights → Warming up → Measuring → Done.'),
    head('lat', 'Latency p50 / token', 'Median time to generate one token (half the tokens are faster). Lower is better.', right=True),
    head('cost', 'Cost / 1M tokens', 'Estimated cost to generate one million tokens on this setup. Lower is better.', right=True),
    head('src', 'Source', 'Measured on real hardware (aistack bench), or projected by the kelis model.', last=True),
    '</sc-raw-tr>', '</sc-raw-thead>'])

TD = 'border-bottom: 1px solid #ECECE8'
bar = lambda w, f: (f'<sc-if value="{{{{barsOn}}}}"><span class="mbar" aria-hidden="true">'
                    f'<span class="mfill {{{{r.{f}}}}}" style="width: {{{{r.{w}}}}}%"></span></span></sc-if>')
tbody = '\n'.join([
    '<sc-raw-tbody>',
    '<sc-for list="{{table}}" as="r" hint-placeholder-count="7">',
    '<sc-raw-tr style="background: {{r.rowBg}}">',
    f'<sc-raw-td style="padding: 14px 16px; {TD}"><input type="checkbox" checked="{{{{r.on}}}}" disabled="{{{{r.disabled}}}}" sc-camel-on-change="{{{{r.toggle}}}}" aria-label="{{{{r.label}}}}" style="width: 18px; height: 18px"></sc-raw-td>',
    f'<sc-raw-td style="padding: 14px 8px; {TD}"><span style="display: inline-flex; flex-wrap: wrap; align-items: center; gap: 8px; color: {{{{r.muted}}}}">'
    '<span class="lab lab-{{r.lab}}" title="{{r.labName}}" aria-hidden="true"></span>'
    '<sc-if value="{{r.link}}"><a href="Run.dc.html" style="font-weight: 600; text-decoration: none">{{r.name}}</a></sc-if>'
    '<sc-if value="{{r.plain}}"><span>{{r.name}}</span></sc-if>'
    '<sc-if value="{{r.tag}}"><span style="font-size: 12px; color: #3A3A37; border: 1px solid #CFCFC9; border-radius: 4px; padding: 0 6px">{{r.tag}}</span></sc-if>'
    '</span></sc-raw-td>',
    f'<sc-raw-td style="padding: 14px 8px; {TD}"><span class="who" style="color: {{{{r.muted}}}}"><span class="chip {{{{r.chipClass}}}}" aria-hidden="true">{{{{r.chip}}}}</span>{{{{r.hw}}}}</span></sc-raw-td>',
    f'<sc-raw-td class="num" style="padding: 14px 8px; {TD}"><span class="st" style="color: {{{{r.statusColor}}}}; font-weight: {{{{r.statusWeight}}}}"><span class="ico ico-{{{{r.kind}}}} {{{{r.kindExtra}}}}" aria-hidden="true"></span>{{{{r.status}}}}</span></sc-raw-td>',
    f'<sc-raw-td class="num" style="padding: 14px 8px; {TD}; text-align: right; background: {{{{r.latBg}}}}; color: {{{{r.muted}}}}"><span class="cellnum"><span>{{{{r.latText}}}} <span style="color: #5F5F5A">{{{{r.latNote}}}}</span></span>{bar("latW", "latFill")}</span></sc-raw-td>',
    f'<sc-raw-td class="num" style="padding: 14px 8px; {TD}; text-align: right; background: {{{{r.costBg}}}}; color: {{{{r.muted}}}}"><span class="cellnum"><span>{{{{r.costText}}}}</span>{bar("costW", "costFill")}</span></sc-raw-td>',
    f'<sc-raw-td style="padding: 14px 16px; {TD}">'
    '<sc-if value="{{r.measured}}"><span style="display: inline-flex; align-items: center; gap: 8px"><span aria-hidden="true" style="width: 10px; height: 10px; border-radius: 2px; background: #3A3A37"></span>Measured</span></sc-if>'
    '<sc-if value="{{r.projected}}"><span style="display: inline-flex; align-items: center; gap: 8px"><span class="hatch" aria-hidden="true" style="width: 10px; height: 10px; border-radius: 2px; border: 1px solid #6B6B66; box-sizing: border-box"></span>Projected · kelis</span></sc-if>'
    '<sc-if value="{{r.noSource}}"><span style="color: #5F5F5A">—</span></sc-if></sc-raw-td>',
    '</sc-raw-tr>', '</sc-for>', '</sc-raw-tbody>'])

swatch = lambda cls: f'<span class="mbar" aria-hidden="true" style="width: 28px"><span class="mfill {cls}" style="width: 100%"></span></span>'
toolbar = '\n'.join([
    '<div style="display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 12px; margin-bottom: -12px">',
    '<div role="group" aria-label="Show latency and cost as" class="seg">',
    '<button type="button" aria-pressed="{{shadeOn}}" sc-camel-on-click="{{showShade}}">Shading</button>',
    '<button type="button" aria-pressed="{{barsOn}}" sc-camel-on-click="{{showBars}}">Bars</button>',
    '</div>',
    '<sc-if value="{{shadeOn}}"><p class="legend" style="margin: 0"><span>Lower</span><span class="heat-scale" aria-hidden="true"></span><span>Higher</span>'
    '<span style="color: #8A8A84">· latency and cost, per column · live numbers stay plain</span></p></sc-if>',
    '<sc-if value="{{barsOn}}"><p class="legend" style="margin: 0">' + swatch('') + '<span>Measured</span>' + swatch('f-live') + '<span>Live</span>'
    + swatch('f-proj hatch') + '<span>Projected</span><span style="color: #8A8A84">· one scale per column</span></p></sc-if>',
    '</div>'])

s = '\n'.join(lines[:box] + [toolbar] + lines[box:th0] + [thead, tbody] + lines[tb1 + 1:])

s, n = re.subn(r'\n<span style="display: inline-flex; align-items: center; gap: 8px"><span class="heat-legend" aria-hidden="true"></span>'
               r'Darker cell = higher number \(slower or pricier\)</span>', '', s)
assert n == 1

old_css = ".heat-legend{width:28px;height:10px;border-radius:2px;background:linear-gradient(90deg,rgba(244,192,6,.06),rgba(244,192,6,.32))}"
assert s.count(old_css) == 1
s = s.replace(old_css, open('tools/oneoff/runs-table.css', encoding='utf-8').read().strip())
open(p, 'w', encoding='utf-8', newline='').write(s)
print('markup ok')
