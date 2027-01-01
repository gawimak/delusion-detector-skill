# 🤡 自作多情 Skill

**她说“早点睡”，你听到的是“她心疼我”。中间那一步是谁补的？**

把聊天原句与自己的解读分开，找出值得重看的礼貌、玩笑、日常互动和直接表达。只做双人聊天复盘与娱乐统计。无需 API Key，本地 Python 脚本不联网。没有网站、登录或上传接口。

## 30 秒试用

解压后在含有 SKILL.md 的目录打开终端。需 Python 3.10 或更新版本，仅用标准库。Windows 可将 python 换成 py -3，macOS / Linux 可改用 python3。

```sh
python scripts/analyze.py references/example.txt --notes references/notes.json
python scripts/analyze.py references/example.txt --cmd remove-imagination
python scripts/analyze.py references/example.txt --notes references/notes.json --share
```

虚构示例共 8 条消息。5 条个人解读中有 4 条对应弱信号，娱乐指数为 80.0%。对方 0 条直接表达，保留 1 次具体邀约。约看电影是一件可以确认的事，想不想恋爱还需要双方沟通。

## 换成自己的记录

在仓库外创建 chat.txt，保存为 UTF-8，一条消息一行。

```text
2026-06-01 21:10 我：到家了
2026-06-01 21:11 小林：早点睡吧
2026-06-02 11:00 小林：周末一起去看电影吗？
```

```sh
python scripts/analyze.py ../chat.txt --me 我
python scripts/analyze.py ../chat.txt --me 小林 --days 180
python scripts/analyze.py ../chat.txt --exclude 2
```

把你曾当成好感的句子单独标注，格式同 [notes.json](references/notes.json)，键为对方消息的原始行号，值为你当时的想法。加 --notes 指定文件。至少 5 条标注才出娱乐指数。无标注也能分析。支持整理后的微信、QQ 文本及通用 JSON，详见[输入与规则](references/rules.md)。不直接读取手机、数据库、语音或图片。

## 作为 AI Skill 使用

将完整目录 delusion-detector-skill 放入支持 SKILL.md 的宿主技能目录，保留 agents、scripts、references。按宿主方式加载后，试着说“用自作多情 Skill 复盘这段对话，引用原句，列出反证”。宿主需能运行 Python 才能自动统计。可识图的宿主能辅助转写截图，须先核对说话人。命令行可独立使用。

| 对话指令 | 功能 |
|---|---|
| /analyze | 三类候选和样本概况 |
| /detect-delusion | 复核原句与用户解读 |
| /check-evidence | 查直接表达、邀约、反证和歧义 |
| /remove-imagination | 隐藏主观解读，保留直接表达、邀约和边界 |
| /generate-report | 完整复盘，默认模式 |

脚本通过 --cmd 加指令名调用。默认仅展示每类最多 3 条对方原句，--json 查看结构化记录，--share 仅输出汇总。保存报告前请注意隐私。

## 视频同款样例与测试

```sh
python examples/replay.py
python -m unittest discover -s tests
```

replay.py 在内存生成 180 天、8,642 条虚构消息，其中礼貌 76、玩笑 43、普通聊天 28，共 147 条。另有 1 次明确邀约，148 条个人解读中弱信号占 99.3%。演示包含大量重复句，只验证计算和处理流程，不是准确率测试。真实分析不注入这些数值。

## 边界与隐私

只分析有权使用的脱敏记录。分享请用 --share，完整报告和 JSON 可含原话。纯本地请直接运行脚本；把内容发给 AI 宿主可能涉及云端处理。不要把私聊、备注、截图或真实输出提交到 GitHub 或 Issue。

中文规则可能漏掉反讽、方言、暗示，也可能误解引用和时间变化。未命中不代表没人喜欢你；表达人数不等于恋爱人数。不会判断对方内心、是否知情或心理状态。请尊重边界。
