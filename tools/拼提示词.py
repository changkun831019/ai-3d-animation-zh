# 把「提示词模板 + 风格说明 + 底座」拼成一份能直接发给 AI 的提示词。
# 用法：python3 -I tools/拼提示词.py 风格/01_白模.md [提示词/01_白模.md]
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
style_path = Path(sys.argv[1])
out_path = Path(sys.argv[2]) if len(sys.argv) > 2 else ROOT / '提示词' / style_path.name

tpl = (ROOT / '提示词模板.md').read_text(encoding='utf-8')
style = style_path.read_text(encoding='utf-8').strip()
base = (ROOT / '底座' / '底座.html').read_text(encoding='utf-8')

name = re.search(r'^## 风格：(.+)$', style, re.M).group(1).strip()
m = re.search(r'^示范主题：(.+)$', style, re.M)
example = m.group(1).strip() if m else ''
style_body = re.sub(r'^示范主题：.+$', '', style, flags=re.M).strip()

MARK = '// ===================== 场景：从这里往下写 ====================='
head = base[:base.index(MARK)]
scene = MARK + '''
start({
  ratio: '16:9',            // 画幅：'16:9' 横屏 | '4:3' | '9:16' 竖屏
  seconds: 20,              // 没有配音时的总长（秒）；有 srt 时可以不写
  theme: {},                // 按风格说明填颜色
  captions: [               // 字幕：[开始秒, 结束秒, '字幕']；有配音就删掉，改填 srt
  ],
  // srt: `把 SRT 原文贴在这里`,
  // voice: 'voice.mp3',    // 配音文件（和网页放在同一个文件夹）；也可以打开网页后点底部的"配音"选文件
  sfx: [],                  // 音效：[秒, 'pop'] …… 也可以在 build 里用 k.sfx(秒, 'pop')
  build(k) {
    // 1. 在这里搭场景（只跑一次）
    // 2. 最后 return (t) => { 按时间 t 把每样东西摆好 };
  },
});
</script>
</body>
</html>'''

prompt = (tpl.replace('{风格名}', name)
             .replace('{示范主题}', example)
             .replace('{风格说明}', style_body)
             .replace('{底座}', (head + scene).strip()))
out_path.parent.mkdir(parents=True, exist_ok=True)
out_path.write_text(prompt, encoding='utf-8')
print(out_path, len(prompt), '字符')
