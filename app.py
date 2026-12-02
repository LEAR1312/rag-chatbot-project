from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from pathlib import Path
import os,json,re,urllib.request,math
from pypdf import PdfReader
os.chdir(Path(__file__).resolve().parent)
NAMES={'academic':'학사 일정 및 수강 신청 안내','scholarship':'장학금 신청 안내','graduation':'졸업 요건 안내'}
KEYS={'academic':['학사','일정','수강','정정','신청'], 'scholarship':['장학','장학금','서류','성적증명서'], 'graduation':['졸업','학점','전공 필수','이수']}
DOCS=[]
for f in Path('docs').glob('*.pdf'):
 for i,page in enumerate(PdfReader(f).pages):
  DOCS.append(dict(name=NAMES[f.stem],url=f.as_posix(),page=i+1,text=page.extract_text(),key=f.stem))
def answer(q):
 ranked=sorted(DOCS,key=lambda d:sum(len(k) for k in KEYS[d['key']] if k in q and k!='신청'),reverse=True)
 d=ranked[0]
 if not any(k in q and k!='신청' for k in KEYS[d['key']]):return {'answer':'확인 가능한 근거가 부족합니다. 학교 공식 안내를 확인해 주세요.','sources':[],'mode':'검색 결과 없음'}
 source={k:d[k] for k in ('name','url','page')}
 try:
  prompt='다음 가상 실습 문서에 명시된 내용만 사용해 한국어로 질문에 답하세요. 근거가 없으면 확인 가능한 근거가 부족합니다라고 답하세요. 실제 학교 공지가 아님을 명시하세요.\n문서: '+d['text']+'\n질문: '+q
  req=urllib.request.Request('http://127.0.0.1:11434/api/generate',data=json.dumps({'model':'qwen2.5:1.5b','prompt':prompt,'stream':False,'options':{'temperature':0}}).encode(),headers={'Content-Type':'application/json'})
  with urllib.request.urlopen(req,timeout=120) as r: a=json.load(r)['response']
  return {'answer':a,'sources':[source],'mode':'로컬 AI 생성 (Ollama)'}
 except Exception as e:
  return {'answer':'AI 생성 연결 실패. 아래는 검색한 문서 원문입니다.\n'+d['text'],'sources':[source],'mode':'검색 전용 (AI 미실행)','error':str(e)}
class Handler(SimpleHTTPRequestHandler):
 def do_POST(self):
  if self.path!='/ask': self.send_error(404);return
  try:
   q=json.loads(self.rfile.read(int(self.headers['Content-Length'])))['question'].strip()
   if not q: raise ValueError('질문을 입력하세요.')
   result=answer(q); status=200
  except Exception as e: result={'answer':str(e),'sources':[],'mode':'오류'};status=400
  b=json.dumps(result,ensure_ascii=False).encode();self.send_response(status);self.send_header('Content-Type','application/json; charset=utf-8');self.end_headers();self.wfile.write(b)
if __name__=='__main__':
 print('http://localhost:8000');ThreadingHTTPServer(('127.0.0.1',8000),Handler).serve_forever()
