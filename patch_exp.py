import re

with open('E:\\Ai resumer\\app.js', 'r', encoding='utf-8') as f:
    content = f.read()

new_block = """    // Experience - explicit mentions first, then date ranges
    var exp = 0;
    var ep1 = text.match(/(\\d+)\\+?\\s*years?\\s+of\\s+(?:professional\\s+|relevant\\s+|work\\s+)?experience/i);
    var ep2 = text.match(/experience\\s*[:\\s]\\s*(\\d+)\\+?\\s*years?/i);
    var ep3 = text.match(/(\\d+)\\+?\\s*yrs?\\.?\\s+(?:of\\s+)?(?:exp|experience)/i);
    var ep4 = text.match(/over\\s+(\\d+)\\s+years?/i);
    var ep5 = text.match(/(\\d+)\\+\\s*years?/i);
    if (ep1)      exp = parseInt(ep1[1]);
    else if (ep2) exp = parseInt(ep2[1]);
    else if (ep3) exp = parseInt(ep3[1]);
    else if (ep4) exp = parseInt(ep4[1]);
    else if (ep5) exp = parseInt(ep5[1]);

    if (!exp) {
      var normT = text.replace(/[\\u2013\\u2014\\u2012\\u2015]/g, '-');
      var simpleRe = /(?:(?:jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\\.?\\s+)?((?:19|20)\\d{2})\\s*(?:-|to)\\s*(?:(?:jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\\.?\\s+)?((?:19|20)\\d{2}|present|current|now)/gi;
      var dm;
      var nowY = new Date().getFullYear();
      var segs = [];
      while ((dm = simpleRe.exec(normT)) !== null) {
        var sy = parseInt(dm[1]);
        var eyStr = dm[2].toLowerCase();
        var ey = /present|current|now/.test(eyStr) ? nowY : parseInt(dm[2]);
        if (!isNaN(sy) && !isNaN(ey) && ey >= sy && sy >= 1970 && sy <= nowY) {
          segs.push([sy, ey]);
        }
      }
      if (segs.length) {
        segs.sort(function(a,b){ return a[0]-b[0]; });
        var merged = [segs[0].slice()];
        for (var si = 1; si < segs.length; si++) {
          var last = merged[merged.length-1];
          if (segs[si][0] <= last[1]) { last[1] = Math.max(last[1], segs[si][1]); }
          else { merged.push(segs[si].slice()); }
        }
        var tot = 0;
        for (var mi = 0; mi < merged.length; mi++) { tot += merged[mi][1] - merged[mi][0]; }
        exp = Math.min(tot, 45);
      }
    }"""

# Replace everything from "// Experience" comment to end of the if(!exp) block
pattern = r'    // Experience.*?exp = Math\.min\(tot, 45\);\n      \}\n    \}'
m = re.search(pattern, content, re.DOTALL)
if m:
    content = content[:m.start()] + new_block + content[m.end():]
    print("Replaced OK")
else:
    # Try older pattern
    pattern2 = r'    // Experience.*?exp = Math\.min\(total, 45\);\n      \}\n    \}'
    m2 = re.search(pattern2, content, re.DOTALL)
    if m2:
        content = content[:m2.start()] + new_block + content[m2.end():]
        print("Replaced with pattern2 OK")
    else:
        print("ERROR: pattern not found")
        idx = content.find('// Experience')
        print("Context:", repr(content[idx:idx+600]))

with open('E:\\Ai resumer\\app.js', 'w', encoding='utf-8') as f:
    f.write(content)
print("File size:", len(content))
