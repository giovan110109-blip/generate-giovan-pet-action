# 醒酒器桌宠 · 单表情生成 Skill

为**已有角色**追加一个表情，例如喝咖啡、挥手或转圈。输入角色的原尺寸透明全身参考图，输出桌宠菜单可导入的 **WebP 动作图集**、动效预览和建议帧间隔。不重做整个角色包。

**[下载 Skill ZIP](./generate-giovan-pet-action.zip?raw=true)** · [醒酒器官网](https://www.giovan.cn/) · [完整角色生成 Skill](https://github.com/giovan110109-blip/generate-giovan-pet)

## 怎么用

1. 从桌宠角色选择页下载「角色参考图」。旧版客户端还没有该按钮时，可从有权使用的角色包取一张原尺寸待机帧。不要用裁过的小封面。
2. 解压 ZIP，将 `generate-giovan-pet-action` 整个文件夹放到 Codex 的用户 Skills 目录（默认 `~/.codex/skills/`）。
3. 打开新的 Codex 会话，附上参考图，发：`$generate-giovan-pet-action 用这张图做 8 帧喝咖啡，给我 WebP 和动效预览。`
4. 看浅底、深底预览，确认角色大小、颜色、饰品和脚底位置不跳，再回桌宠「动作库 → 导入动作」选择静态 WebP。预览 HTML 不用导入。

标准角色通常是每帧 **192×208 px**，8 帧图集就是 **1536×208 px**。自定义角色以参考图的原始画布为准。图集使用透明、无损、单行横排的静态 WebP。脚本负责拼接和格式验证，生成新姿势另需具备图片生成能力的环境；脚本需要 Python 3.10+ 与支持 WebP 的 Pillow。

[Skill 指令](./generate-giovan-pet-action/SKILL.md) · [图集打包脚本](./generate-giovan-pet-action/scripts/pack_action.py)

本仓库不含桌宠软件与任何角色素材。下载角色不等于获得公开发布衍生素材的授权。Skill 不会替你上传动作。

**醒酒器 · Giovan｜[www.giovan.cn](https://www.giovan.cn/)**
