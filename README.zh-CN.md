# 电影首映反差 Skill 🎬
[English](README.md) | [简体中文](README.zh-CN.md)

**让任何东西都能拥有一场好莱坞级首映。** 一个小黄鸭、咖啡杯、宠物、产品或你的原创作品，都能变成电影院集体欢呼的反差短视频。

![实际生成示例](assets/duck-demo.gif)

[看真实生成的 720p 样片](examples/duck-premiere.mp4) · [实测记录](examples/duck.md)

画面是原创 AI 虚构场景，不是真实观众或实际电影首映。

## 怎么用
1. 将这个仓库下载或克隆，用自然语言让你的 Agent 安装 Skill。支持识别 SKILL.md 的 Agent；具体安装路径以对应产品为准。
2. 直接说：“帮我用 Cinema Premiere Director 做一个 10 秒竖屏视频，电影院全场给我的咖啡杯欢呼。”
3. 如果还没接入 LeapLark，根据[官方接入文档](https://leaplark.ai/docs/ai.json)配置 Agent 的安全连接或环境变量。不要把 API Key 贴在聊天框。
4. 选择预算和模型（如果尚未明确），确认生成，然后验收成片。

[Skill 正文](SKILL.md) · [调用指南](references/leaplark.md) · [实时模型价格](https://leaplark.ai/models/)

## 费用
示例真实使用 LeapLark Seedance 2.0 Mini、720p、10 秒，公开目录估价约 $0.289428；实际净扣费未独立核实。每次按最新价格询价，不承诺固定结算价格。提示词助手支持纯文生视频；需要指定照片时，应使用已经实测兼容的图生视频/参考图入口。避免反复生成、自动充值及误用公开素材。

不要把虚构观众当作真实用户评价，不盗用他人素材或音乐，也不保证播放量。

## 本地复现
在 Skill 文件夹里用 Python 3.10+ 运行 `python3 scripts/premiere.py plan --subject "披着红色斗篷的小黄鸭" --out request.json` 即可免费生成请求方案。按[调用指南](references/leaplark.md)查询实时估价；经用户明确批准后才提交单次任务。便携脚本只支持 Mini 文生视频，其他模型仅比价。运行 `python3 -m unittest discover -s tests` 进行离线模拟验收，不产生 API 费用。报价不是结算金额或服务端硬性消费上限。
