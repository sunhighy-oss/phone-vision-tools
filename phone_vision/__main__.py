import argparse,base64,json,subprocess,threading
from pathlib import Path
from .imaging import source_ocr_config,ocr_info,ocr_args
from .request import request_json
from .translation import Translator,TRANSLATION_LANGUAGES

def llm_adapter(url,model):
 def llm(messages,cancel):
  if cancel.is_set():raise ValueError('已取消')
  data=request_json(url.rstrip('/')+'/v1/chat/completions',json.dumps({'model':model,'messages':messages,'max_tokens':512}).encode(),timeout=180)
  return data['choices'][0]['message']['content'].strip()
 return llm

def runner(args,**kwargs):
 return subprocess.run([str(x) for x in args],capture_output=True,text=True,timeout=kwargs.get('timeout',30),check=True).stdout

def main():
 p=argparse.ArgumentParser(description='本地OCR与兼容模型接口；不下载/启动模型，不默认云端调用')
 p.add_argument('--data',default='data');s=p.add_subparsers(dest='action',required=True)
 s.add_parser('languages')
 for action in ('ocr','check-ocr'):
  x=s.add_parser(action);x.add_argument('--source',choices=['auto',*TRANSLATION_LANGUAGES],default='auto')
  if action=='ocr':x.add_argument('image');x.add_argument('--psm',choices=[3,6,11],type=int,default=3)
 x=s.add_parser('translate');x.add_argument('--text',required=True);x.add_argument('--source',default='auto',choices=['auto',*TRANSLATION_LANGUAGES]);x.add_argument('--target',default='zh',choices=['auto',*TRANSLATION_LANGUAGES]);x.add_argument('--url',default='http://127.0.0.1:8081');x.add_argument('--model',default='local-assistant')
 x=s.add_parser('describe');x.add_argument('image');x.add_argument('--url',default='http://127.0.0.1:8082');x.add_argument('--model',default='local-vision');x.add_argument('--timeout',type=int,default=600)
 a=p.parse_args();Path(a.data).mkdir(parents=True,exist_ok=True)
 if a.action=='languages':result={k:v[0] for k,v in TRANSLATION_LANGUAGES.items()}
 elif a.action in ('ocr','check-ocr'):
  cfg=source_ocr_config({'data_dir':a.data,'ocr_languages':'chi_sim+eng'},a.source);info=ocr_info(cfg,runner)
  if a.action=='check-ocr':result=info
  else:
   if not info['ready']:raise ValueError('OCR未就绪，请检查tesseract及对应语言包：'+str(info))
   result={'original':runner(['tesseract',str(Path(a.image).resolve()),'stdout',*ocr_args(cfg),'-l',cfg['ocr_languages'],'--psm',str(a.psm)],timeout=120)}
 elif a.action=='translate':result={'translation':Translator(llm_adapter(a.url,a.model)).translate(a.text,a.target,threading.Event(),source=a.source)}
 else:
  image=Path(a.image)
  if image.stat().st_size>8*1024*1024:raise ValueError('图片超过8MB，请先缩图；工具不会修改原图')
  raw=image.read_bytes()
  if not raw.startswith(b'\xff\xd8\xff'):raise ValueError('辨物入口请使用JPEG；其他格式请先转换')
  photo='data:image/jpeg;base64,'+base64.b64encode(raw).decode()
  payload={'model':a.model,'messages':[{'role':'user','content':[{'type':'text','text':'请用中文说明主要物品的名称和简短介绍；不确定时说明不确定。'},{'type':'image_url','image_url':{'url':photo}}]}],'max_tokens':120}
  result=request_json(a.url.rstrip('/')+'/v1/chat/completions',json.dumps(payload).encode(),a.timeout)
 print(json.dumps(result,ensure_ascii=False,indent=2))
if __name__=='__main__':main()
