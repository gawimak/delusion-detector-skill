"""Synthetic, in-memory demonstration; never reads private files."""
import sys
from pathlib import Path
from datetime import date,timedelta
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from analyze import analyze
def demo():
    weak=['好的，早点休息。']*76+['实在不行咱俩凑合过呗']*43+['对啊，你也没睡啊。']*28
    lines=[]
    notes={}
    for i in range(8642):
        day=date(2026,1,1)+timedelta(days=i*180//8642)
        who='我' if i%2==0 else '她'
        text='收到。'
        if i==0:
            text='我喜欢你。'
        if i%2 and i//2<=147:
            j=i//2
            text=weak[j] if j<147 else '周六一起去看电影吗？'
            notes[str(i+1)]='我觉得这是好感信号'
        lines.append(f'{day} {who}：{text}')
    return analyze('\n'.join(lines),notes=notes)
if __name__=='__main__':
    for k,v in demo().items():
        if k!='证据':
            print(k,v)
