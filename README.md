# 手机OCR、翻译与视觉接口工具

对应PA10文字识别/翻译、PA11辨物。独立组件包含Tesseract检查、OCR提取、18种目标语言翻译、兼容本地视觉接口，以及按需视觉服务管理类。不是自带模型的成品App。

## 使用

需要Python3.8+；OCR需外部Tesseract与对应原文语言包，翻译与辨物需自己已经启动的兼容模型服务。

```bash
python3 -m phone_vision languages
python3 -m phone_vision check-ocr --source en
python3 -m phone_vision ocr ./notice.png --source en
python3 -m phone_vision translate --text 'Where is the station?' --source en --target zh
python3 -m phone_vision translate --text '车站在哪里？' --source zh --target en
python3 -m phone_vision describe ./object.jpg
```

翻译默认连接本机8081，辨物默认8082。使用`--url`和`--model`指定实际服务；更改为外部地址会发送文本或图片到该地址，需自己确认服务条件。CLI不默认调用任何收费云API，不自动下载或启动模型。`describe`入口限定JPEG且不超过8MB；应先裁剪/缩图，原图不会修改。图像模型必须真的支持图片，不可用纯文字模型替代。

## 18种目标语言与双向入口

中文、英文、日文、俄文、德文、法文、西班牙文、土耳其文、韩文、希腊文、希伯来语、波兰语、捷克语、葡萄牙语、波斯语、意大利语、阿拉伯语、拉丁语。`--target zh`即外文译中文；`--target auto`仅使用当前文字特征启发式，不是通用语言检测。OCR原文语言包与翻译目标分开检查。

已有实现不等于所有语言同等质量，当前导出测试使用模拟模型响应。保留并校正OCR原文，再检查译文；不提供专业翻译或鉴定保证。库中的VisionRuntime供集成程序显式使用，配置参阅`docs/LOCAL_MODELS.md`。

此项目是小荣手机助手开发经历中提取的独立开源候选。代码按Apache-2.0发布，外部工具和依赖保留各自许可；不包含模型、私人录音、音乐、照片和书籍。

运行检查：

```bash
python3 tools/verify_repository.py
python3 tools/run_tests.py
```

初始快照v0.1.0。具体本地检查见`docs/VALIDATION.md`；GitHub CI、设备专项和模型实效分别记录，不能由源码测试推定。本地候选不代表远端已发布，真实状态见`OPEN_SOURCE_STATUS.json`。
