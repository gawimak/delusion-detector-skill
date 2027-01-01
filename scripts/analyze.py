"""自作多情 Skill | offline, standard library only."""
import argparse
import collections
import datetime as dt
import json
import re
import sys
from pathlib import Path

TAGS = ['礼貌','玩笑','普通聊天','明确表达','具体邀约','边界或否定','需看语境','未分类']
LABELS = ['礼貌当关心','玩笑当暗示','普通聊天当双向奔赴']
DATE = r'\d{4}[-/.年]\d{1,2}[-/.月]\d{1,2}日?'
TIME = r'\d{1,2}:\d{2}(?::\d{2})?'
LINE = re.compile(r'^(?:\[?((?:'+DATE+r'(?:[ T]'+TIME+r')?|'+TIME+r'))\]?\s*)?([^:：\n]{1,60})[:：]\s*(.*)$')
SYSTEM = {'系统','系统消息','系统通知','system','System'}
def date(s):
    if not s:
        return None
    s=str(s).strip()
    if re.fullmatch(TIME,s):
        dt.time.fromisoformat(s.zfill(5 if len(s)<=5 else 8))
        return None
    s=re.sub('[年/月.]','-',s).replace('日','').replace('T',' ')
    fmt='%Y-%m-%d'
    if ' ' in s:
        fmt+=' %H:%M:%S' if s.count(':')==2 else ' %H:%M'
    return dt.datetime.strptime(s,fmt).date()

def parse(raw):
    raw=raw.lstrip('\ufeff')
    rows=[]
    skipped=[]
    if raw.lstrip().startswith(('{','[')) and not re.match(r'\s*\[\d',raw):
        data=json.loads(raw)
        if isinstance(data,dict):
            data=data.get('messages')
        if not isinstance(data,list):
            raise ValueError('JSON 请使用数组或 messages 数组')
        for n,item in enumerate(data,1):
            if not isinstance(item,dict):
                raise ValueError('消息必须是对象')
            who=item.get('sender',item.get('role'))
            text=item.get('text',item.get('content'))
            if not isinstance(who,str) or not isinstance(text,str):
                raise ValueError('缺少 sender 或 text 文本')
            rows.append((n,who.strip(),text.strip(),date(item.get('time'))))
    else:
        for n,line in enumerate(raw.splitlines(),1):
            line=line.strip()
            if not line:
                continue
            m=LINE.fullmatch(line)
            if not m:
                skipped.append(n)
                continue
            stamp,who,text=m.groups()
            rows.append((n,who.strip(),text.strip(),date(stamp)))
    return rows,skipped

def classify(text):
    x=re.sub(r'\s','',text)
    test=lambda p: re.search(p,x) is not None
    if test(r'转发|引用|歌词|台词|比如|假如|如果|[“”「」"]|他(说|问)|她(说|问)|朋友说|开玩笑的|逗你的|我喜欢你们|[不没]是[不没]'):
        return 6
    if test(r'你不喜欢我|你爱我吗|你不爱我|不喜欢你吗|不喜欢你[？?]|我喜欢你的|喜欢你做|我喜欢你但|我爱你但'):
        return 6
    if test(r'只.{0,4}(朋友|同事)|做朋友吧|别再联系|别误会|不喜欢你|不爱你|不想.{0,4}(谈|恋爱|在一起)|没感觉|不合适|不可能|对不起.{0,4}(拒绝|不能)'):
        return 5
    if test(r'凑合过|嫁给你算了|勉强收了你|哈哈.{0,8}(对象|结婚|娶|嫁)|开个玩笑'):
        return 1
    if test(r'^(还没睡啊|你也没睡啊|对啊，你也没睡啊|吃饭了吗|吃了吗|在干嘛|在干吗|在吗|下班了吗|睡了吗)[?？。]*$'):
        return 2
    if test(r'哈哈|[?？]|以前|曾经|当时|当年|过去|后来|算了|但是|可是|才怪|要是|分手|说过|刚才|绝不|骗|玩笑|也许|好像|不确定'):
        return 6
    if test(r'^(我(也|真|真的|一直|很|好|特别|确实|非常|还是|只|就是){0,3}(喜欢你|爱你|想和你在一起|想跟你在一起|喜欢上你了)|喜欢你|我想做你的[男女]朋友|我们(正式)?在一起吧|做我[男女]朋友吧|我愿意做你[男女]朋友)(啦|啊|了|呀|哦|呢)?[!！。~～❤❤️]*$'):
        return 3
    if test(r'谢啦|谢谢|不客气|早点(睡|休息)|晚安|早安|路上小心|注意安全|多喝热水|注意身体|辛苦了|到家.{0,5}(说|告诉)'):
        return 0
    if test(r'还没睡|也没睡|吃饭了吗|吃了吗|在干嘛|在干吗|在吗|下班了吗|今天好冷|在忙吗|这么巧|你也在|睡了吗|刚到家'):
        return 2
    return 7

def tag(text):
    z=classify(text)
    if z in (6,7) and re.search('明天|周[一二三四五六日末]|星期.|今晚|后天|礼拜',text) and re.search('一起|约你|单独|咱俩|我们俩',text) and re.search('吃|看|见面|喝|逛|约会|散步',text) and not re.search('不|没|别|取消|转发|说|如果|“|”|哈哈|假如',text):
        return 4
    return z

def analyze(raw,me='我',days=None,exclude=(),notes=None):
    rows,skipped=parse(raw)
    rows=[r for r in rows if r[1] not in SYSTEM and r[2] and r[2] not in ('[图片]','[语音]','[表情]','[视频]')]
    names={r[1] for r in rows}
    if me not in names or len(names)!=2 or '' in names:
        raise ValueError('需要两名发言者，请核对 --me、消息格式和群聊混入情况')
    if days is not None:
        if days<1 or any(r[3] is None for r in rows):
            raise ValueError('按天筛选需完整日期和正整数天数')
        cutoff=max(r[3] for r in rows)-dt.timedelta(days=days-1)
        rows=[r for r in rows if r[3]>=cutoff]
    if not set(exclude)<={r[0] for r in rows}:
        raise ValueError('排除编号不存在或不在时间窗内')
    rows=[r for r in rows if r[0] not in exclude]
    if len({r[1] for r in rows})!=2:
        raise ValueError('筛选后缺少一方消息')
    notes={} if notes is None else notes
    if not isinstance(notes,dict) or not all(isinstance(v,str) and v.strip() for v in notes.values()):
        raise ValueError('解读文件须为编号到本人解读文字的映射')
    lookup={str(n) for n,w,x,d in rows if w!=me}
    if not notes.keys()<=lookup:
        raise ValueError('解读须指向范围内对方的原句编号')
    counts=collections.Counter()
    own=collections.Counter()
    annotated=collections.Counter()
    evidence=[]
    starts=collections.Counter()
    seen=set()
    dates=[]
    for n,w,x,d in rows:
        role='我' if w==me else '对方'
        if d:
            dates.append(d)
            if d not in seen:
                starts[role]+=1
                seen.add(d)
        i=tag(x)
        (own if w==me else counts)[TAGS[i]]+=1
        note=notes.get(str(n))
        if note:
            annotated[TAGS[i]]+=1
        if i!=7 or note:
            item={'编号':n,'角色':role,'类别':TAGS[i],'原句':x}
            if note:
                item['本人解读']=note
            evidence.append(item)
    weak=sum(counts[k] for k in TAGS[:3])
    direct=counts[TAGS[3]]
    annotated_weak=sum(annotated[k] for k in TAGS[:3])
    total=len(notes)
    score=round(100*annotated_weak/total,1) if total>=5 else None
    complete=len(dates)==len(rows)
    ordered=complete and dates==sorted(dates)
    span=(max(dates)-min(dates)).days+1 if complete else None
    sides=int(direct>0)+int(own[TAGS[3]]>0)
    return {'有效消息':len(rows),'未解析行':skipped,'排除编号':sorted(exclude),
            '样本跨度天数':span,'双方发言条数':{'我':sum(own.values()),'对方':sum(counts.values())},
            '按文件顺序每日首条':dict(starts) if ordered else None,
            '对方分类':{k:counts[k] for k in TAGS},'本人分类':{k:own[k] for k in TAGS},
            '待复核弱信号':weak,'仅看明确表达':direct,'明确表达人数':str(sides)+'/2',
            '本人提供解读数':total,'弱信号解读数':annotated_weak,
            '自作多情指数_娱乐百分比':score,'证据':evidence}

def report(r,cmd,limit=3):
    a=r['对方分类']
    out=['# 自作多情 Skill · 聊天复盘','仅统计样本中的表达，不判定感情或关系。']
    span=r['样本跨度天数']
    out.append('有效消息 {} 条 ｜ 样本跨度 {}'.format(r['有效消息'],str(span)+' 天' if span else '未知'))
    if r['未解析行']:
        out.append('⚠ 未解析 {} 行，请核对前 10 个编号 {}'.format(len(r['未解析行']),r['未解析行'][:10]))
    if r['排除编号']:
        out.append('已排除 '+str(r['排除编号']))
    if r['按文件顺序每日首条']:
        out.append('每日首条（按文件顺序） '+str(r['按文件顺序每日首条']))
    if cmd in ('analyze','detect-delusion','generate-report'):
        out+=['','## 容易被加戏的片段（待复核）']
        for i,key in enumerate(LABELS):
            out.append('- {}　{} 条'.format(key,a[TAGS[i]]))
        out.append('共 {} 条候选，每条仅计一次。'.format(r['待复核弱信号']))
        score=r['自作多情指数_娱乐百分比']
        out.append('本人解读 {} 条，其中原句属弱信号 {} 条。'.format(r['本人提供解读数'],r['弱信号解读数']))
        out.append('自作多情指数（娱乐） '+(str(score)+'%' if score is not None else '暂不计算，至少需要 5 条本人标注。'))
    out+=['','## 关闭主观解读后','对方直接表达 {} 条 ｜ 具体邀约 {} 条 ｜ 边界或否定 {} 条'.format(a[TAGS[3]],a[TAGS[4]],a[TAGS[5]]),
          '直接表达意愿的人数 '+r['明确表达人数']+'，恋爱关系仍需双方确认。']
    if a[TAGS[5]]:
        out.append('存在边界或否定句，先核对时间与对象，尊重拒绝，不追问。')
    if not a[TAGS[3]]:
        out.append('未匹配到直接表达，不代表对方从未喜欢过你。')
    if cmd=='generate-report':
        out+=['','## 可分享摘要（不含原话）','聊天 {} 条，待复核 {} 条，直接表达人数 {}。'.format(r['有效消息'],r['待复核弱信号'],r['明确表达人数'])]
        if r['明确表达人数']=='1/2' and not a[TAGS[3]] and not a[TAGS[5]]:
            out.append('本剧已有一位编剧，另一位尚未确认参演。')
    order={'check-evidence':[5,3,4,6],'remove-imagination':[5,3,4],'detect-delusion':[0,1,2]}.get(cmd,[5,3,4,0,1,2,6])
    for i in order:
        group=[v for v in r['证据'] if v['类别']==TAGS[i] and v['角色']=='对方']
        if group:
            out+=['','### '+TAGS[i]+' · 节选']
            for v in group[:limit]:
                out.append('> #{} {}'.format(v['编号'],v['原句'].replace('\n',' ')))
                if '本人解读' in v and cmd not in ('remove-imagination','check-evidence'):
                    out.append('  本人解读　'+v['本人解读'])
    return '\n'.join(out)

def main():
    p=argparse.ArgumentParser(description='自作多情 Skill · 本地复盘')
    p.add_argument('file',help='TXT / JSON 或 - 标准输入')
    p.add_argument('--me',default='我')
    p.add_argument('--days',type=int)
    p.add_argument('--notes')
    p.add_argument('--exclude',type=int,nargs='+',default=[])
    p.add_argument('--cmd',type=lambda x:x.lstrip('/'),choices=['analyze','detect-delusion','check-evidence','remove-imagination','generate-report'],default='generate-report')
    mode=p.add_mutually_exclusive_group()
    mode.add_argument('--share',action='store_true',help='仅生成无原句的汇总卡')
    mode.add_argument('--json',action='store_true',help='输出结构化证据，含私密原句')
    p.add_argument('--encoding',default='utf-8-sig',choices=['utf-8-sig','gb18030'])
    args=p.parse_args()
    try:
        raw=(sys.stdin.buffer.read() if args.file=='-' else Path(args.file).read_bytes()).decode(args.encoding)
        notes=json.loads(Path(args.notes).read_text(encoding='utf-8-sig')) if args.notes else None
        r=analyze(raw,args.me,args.days,args.exclude,notes)
        if args.cmd in ('remove-imagination','check-evidence'):
            r=analyze(raw,args.me,args.days,args.exclude)
            r['证据']=[v for v in r['证据'] if v['类别'] in TAGS[3:6] or (args.cmd=='check-evidence' and v['类别']==TAGS[6])]
        if args.share:
            print('自作多情 Skill ｜ 娱乐复盘')
            print('样本 {} 条 · 待复核 {} 条'.format(r['有效消息'],r['待复核弱信号']))
            print('礼貌 {} · 玩笑 {} · 普通聊天 {}'.format(*[r['对方分类'][k] for k in TAGS[:3]]))
            print('直接表达人数 '+r['明确表达人数']+' · 不代表恋爱关系')
            if r['自作多情指数_娱乐百分比'] is not None:
                print('本人标注中的弱信号占比 {}%'.format(r['自作多情指数_娱乐百分比']))
            return
        print(json.dumps(r,ensure_ascii=False,indent=2) if args.json else report(r,args.cmd))
    except (OSError,UnicodeError,ValueError,OverflowError,RecursionError) as err:
        p.error(str(err) if type(err)==ValueError and str(err).startswith(('需要','筛选','排除','解读','按天','缺少','消息','JSON')) else '请检查文件、日期、JSON 结构及编码。')
if __name__=='__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    main()
