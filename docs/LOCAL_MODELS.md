# 本地模型配置

CLI默认只访问已有服务，不自动下载或启动。翻译服务需兼容POST /v1/chat/completions；辨物服务必须接受image_url图片块。模型名使用服务实际alias。默认地址分别为127.0.0.1:8081和8082。

库接口`VisionRuntime(config)`可供自己的集成程序显式调用；配置vision_url、vision_bin或llama_bin、vision_model_file、vision_mmproj、vision_model、threads、data_dir，并提前创建data_dir。ensure(cancel_event)只管理自身启动的进程，release()不杀外部已有服务。当前启动命令针对本机8082，其他自定义服务须提前启动。模型启动和推理超时不同，分别观察日志，不自动反复重试。
