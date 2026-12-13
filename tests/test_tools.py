import threading,unittest
from unittest.mock import Mock,patch
from phone_vision.translation import Translator,TRANSLATION_LANGUAGES
from phone_vision.imaging import source_ocr_config,ocr_info
from phone_vision.vision import VisionRuntime
from phone_vision.request import request_json
class ToolsTests(unittest.TestCase):
 def test_translation_direction_and_correction(self):
  model=Mock(side_effect=['Where is the station?','车站在哪里？'])
  t=Translator(model);self.assertEqual(t.translate('Where is the station?','zh',threading.Event(),source='en'),'车站在哪里？')
  self.assertEqual(model.call_count,2);self.assertIn('Source language: English',model.call_args.args[0][0]['content'])
  self.assertEqual(len(TRANSLATION_LANGUAGES),18)
 def test_ocr_source_not_target(self):
  cfg=source_ocr_config({'data_dir':'data','ocr_languages':'chi_sim+eng'},'ja')
  self.assertEqual(cfg['ocr_languages'],'jpn+eng')
  with patch('phone_vision.imaging.shutil.which',return_value='/bin/tesseract'):
   self.assertEqual(ocr_info(cfg,lambda *a,**k:'eng')['missing'],['jpn'])
 def test_external_vision_service_not_killed(self):
  v=VisionRuntime({})
  with patch.object(v,'healthy',return_value=True),patch('phone_vision.vision.subprocess.Popen') as start:
   v.ensure(threading.Event());v.release();start.assert_not_called()
 def test_model_timeout_message(self):
  with patch('phone_vision.request.urlopen',side_effect=TimeoutError()):
   with self.assertRaisesRegex(ValueError,'超过60秒'):request_json('http://127.0.0.1',b'{}',60)
