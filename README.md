# Creator Skills · 自媒体创作助手

一组中文 AI 创作技能。每位创作者通过对话和样片确定自己的表达方式，按自己的节奏完成从选题到多平台交付的工作。

> 例如，用户说「帮我剪个视频」，新账号会先了解想分享什么、希望谁看到。用户选择「只用实拍」后，后续制作会跳过插图选风格。本期临时修改不会自动变成长期偏好。

## 五个技能

| 技能 | 适用场景 |
| --- | --- |
| [creator-onboarding](skills/creator-onboarding/SKILL.md) | 新账号首次访谈、逐项确认、保存档案、恢复历史版本 |
| [creator-style](skills/creator-style/SKILL.md) | 旁白和节奏试选、字幕样片、封面与声音偏好 |
| [creator-voiceover](skills/creator-voiceover/SKILL.md) | 选题讨论、事实核查、口播稿修改 |
| [creator-video-production](skills/creator-video-production/SKILL.md) | 录音测时、分镜、素材检查、母版制作计划 |
| [creator-multi-platform](skills/creator-multi-platform/SKILL.md) | 画幅与安全区检查、B 站横屏章节合成、交付清单 |

## 快速开始

先准备 Git、Python 3.10 以上版本，以及支持读取 SKILL.md 和运行本地脚本的 AI 助手。档案工具依赖 Unix 文件锁，已在 macOS 验证。视频处理需要 FFmpeg 和 ffprobe，字幕试选还需要 Pillow 和中文字体。

以下示例创建一个新的个人工作区。已有工作区请先检查同名技能，避免覆盖。

```sh
git clone https://github.com/easyaitech/creator-skills.git
mkdir my-creator
mkdir -p my-creator/.agents/skills
cp -R creator-skills/skills/creator-* my-creator/.agents/skills/
cd my-creator
python3 .agents/skills/creator-onboarding/scripts/entry.py
```

首次检查应输出「账号定位」。在助手中打开 my-creator，确认五个技能都可见。如果宿主使用自己的技能目录，请一起安装五个目录并保持同级结构。

### 让新账号自动开始初始化

将下面这段加入该助手的常驻指令。若自行开发消息入口，请在每轮分发前调用 entry.py 或其 route(root, text) 函数。单独复制技能文件无法拦截所有宿主消息。

> 每轮先在当前创作者工作区运行 creator-onboarding/scripts/entry.py。除非结果为「已完成」，所有输入先交给 creator-onboarding，包括问候、普通问题、制作要求和附件。每轮只问一个问题，允许暂停，未经本人确认不保存。完成初始化后按本人要求选用其他技能，不自动发布。

## 设置与隐私

- [空白模板](profile.template.json) 中的 null 表示尚未确定，false 表示明确关闭。长期设置保存在工作区的 profile.json，单期覆盖保存在 内容/期号/episode.json。
- 从工作区运行 `python3 .agents/skills/creator-onboarding/scripts/settings.py show` 查看进度。提案、最终确认、版本恢复详见[保存协议](skills/creator-onboarding/SKILL.md)。.settings 包含历史偏好，请妥善保管。
- 一人一个工作区。目录划分不能替代访问控制。多人托管时应分开运行身份、凭据、存储权限和会话。工具检查提案版本，宿主负责确认操作者身份和真实同意。
- 仓库只含通用技能与辅助脚本。飞书接入、Orca 账号、模型、图片生成服务、商业字体及私人素材需自行配置。脚本不会代为发布。

## 本地验证

在仓库根目录运行以下测试，使用临时文件和合成素材。

```sh
python3 tests/entry.py
python3 tests/preferences.py
python3 tests/check.py
```

前两项检查初始化、确认与回退。第三项检查制作计划、音频测时和横屏章节切换。实际剪辑效果与外部服务需在自己的环境验收。
