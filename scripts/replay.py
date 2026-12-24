"""Offline Knolo round trip. The shipped example can be checked without rebuilding it."""
from contextlib import contextmanager
from pathlib import Path
from tempfile import TemporaryDirectory
from hashlib import sha256
import os, json, subprocess, sys, shutil, threading
from geometry import HERE, require, run as check_geometry

IMAGE = "skills.v5"
PACK = HERE / "pack"
EVIDENCE = HERE / "evidence"
CASES = {
    "dual-inversion": "simultaneous inverse ambiguity",
    "independent-point": "independent point discriminator",
    "common-scale": "shared metric scale",
    "frame-directions": "camera gripper reference frames",
    "axis-diversity": "nonparallel rotation axes",
    "one-sided-error": "one sided reversal",
    "receipt-boundary": "query provenance boundary",
}
TOPIC = "dual-inversion"
MODULES = HERE / "node_modules"
if not MODULES.is_dir() and os.environ.get("FRAME_WITNESS_MODULES"):
    MODULES = Path(os.environ["FRAME_WITNESS_MODULES"]).resolve()
NODE = shutil.which("node")

def js(tool):
    entry = ("knolo" if tool=="cli" else f"knolo-{tool}")+".mjs"
    return str(MODULES / "@knolo" / tool / "bin" / entry)

def dump(path, value):
    path.write_text(json.dumps(value,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")

def load(path):
    return json.loads(path.read_text(encoding="utf-8"))

def check_versions():
    require(NODE is not None and int(subprocess.check_output([NODE,"-p","process.versions.node.split('.')[0]"]))>=22,"Use Node 22+")
    for key,version in load(HERE/'package.json')['dependencies'].items():
        require(load(MODULES / key / 'package.json')['version']==version, "Run npm ci --ignore-scripts to install the pinned packages")

class Session:
    def __init__(self,root):
        self.root = root
        self.env = dict(os.environ, HOME=str(root), USERPROFILE=str(root))
        for key in ('KNOLO_MCP_CONFIG','KNOLO_HOME','GROK_HOME','NODE_OPTIONS'):
            self.env.pop(key,None)

    def cmd(self, tool, *args, expect_success=True):
        r=subprocess.run([NODE,js(tool),*map(str,args)],capture_output=True,text=True,encoding="utf-8",
                         timeout=30,cwd=self.root,env=self.env)
        if not expect_success:
            require(r.returncode!=0, "Rejected test unexpectedly succeeded")
            return
        require(r.returncode==0, f"{tool} failed: {r.stderr[:480]}")
        return r.stdout

    def rebuild(self):
        # Use an explicit allow-list. No environment auto-discovery is needed.
        cfg=self.root/'box.json'
        dest=self.root/'box'
        clean=self.root/'source'/'skills'
        for name in CASES:
            path=HERE/'skills'/name/'SKILL.md'
            require(path.is_file() and not path.is_symlink(),"Missing source")
            (clean/name).mkdir(parents=True)
            # A CRLF checkout must generate the same image.
            (clean/name/'SKILL.md').write_bytes(path.read_text(encoding="utf-8").encode("utf-8"))
        dump(cfg,{"output":str(dest),"grokHome":str(self.root/'unused'),
                  "agents":["box"],"agentId":"frame-reader",
                  "scopes":{s:{"roots":[str(clean)] if s=="skills" else []}
                            for s in ("skills","files","memory","transcripts")}})
        self.cmd('box','build','--config',cfg)
        self.cmd('box','export','--config',cfg,'--out',self.root/'export','--license','Apache-2.0')
        report=load(self.root/'export'/'export-report.json')
        require(report["ok"] and report["findings"]==[] and not report["overrides"] and
                not report["confirmations"] and len(report["images"])==1,"Unexpected export report")
        img_info=report['images'][0]
        require(img_info['scope']=='skills',"Wrong scope")
        image=self.root/'export'/IMAGE
        require(sha256(image.read_bytes()).hexdigest()==img_info['sha256'],"Image digest")
        require(str(self.root).encode() not in image.read_bytes(),"Image contains scratch path")
        return image,dest/'policy.json',{key:img_info[key] for key in ('sha256','stateRoot','bytes','chunks')}

    def mount(self,image,policy,pin):
        cfg=self.root/'knolo-mcp.json'
        dump(cfg,{"agentId":"frame-reader","sessionId":"frame-witness-public",
                  "auditDir":str(self.root/'audit'),"mounts":[{"id":"skills","path":str(image.resolve()),
                  "sha256":pin['sha256'],"stateRoot":pin['stateRoot'],"policyPath":str(policy.resolve()),
                  "agents":["frame-reader"],"principal":"box:reader"}]})
        return cfg

    @contextmanager
    def mcp(self,cfg):
        with subprocess.Popen([NODE,js("mcp"),"--config",str(cfg)],env=self.env,cwd=self.root,text=True,
                              encoding='utf-8',stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE) as p:
            timer=threading.Timer(35,p.kill)
            timer.start()
            try:
                req=0
                def rpc(method,params,reply=True):
                    nonlocal req
                    req+=1
                    msg={"jsonrpc":"2.0","method":method,"params":params}
                    if reply:
                        msg["id"]=req
                    print(json.dumps(msg),file=p.stdin,flush=True)
                    if not reply:
                        return
                    line=p.stdout.readline()
                    require(line,"MCP closed before replying")
                    row=json.loads(line)
                    require(row.get("id")==req and "result" in row,"Unexpected MCP reply")
                    return row["result"]
                hello=rpc("initialize",{"protocolVersion":"2025-06-18","capabilities":{},
                                        "clientInfo":{"name":"frame-witness","version":"1.0.0"}})
                require(hello["serverInfo"]["version"]=="0.2.4","Unexpected MCP version")
                rpc("notifications/initialized",{},False)
                def call(name,**kwargs):
                    result=rpc("tools/call",{"name":"knolo_"+name,"arguments":kwargs})
                    require(not result.get('isError'),name+" failed")
                    return result['structuredContent']
                yield call
            finally:
                p.stdin.close()
                try:
                    p.wait(timeout=4)
                except subprocess.TimeoutExpired:
                    p.kill()
                    p.wait()
                timer.cancel()

    def query(self,cfg,pin):
        with self.mcp(cfg) as call:
            status=call('status')['mounts']
            require(len(status)==1 and status[0]["status"]=="ready" and status[0]["stateRoot"]==pin["stateRoot"],"No verified mount")
            proof=call("verify",imageId="skills")["results"][0]
            require(proof["valid"] and proof["byteSha256"]==pin["sha256"],"Unexpected MCP image")
            trace=[]
            for name,q in CASES.items():
                results=call("search",query=q,limit=3,imageIds=["skills"])
                hit=results["hits"][0]
                require(hit["match"]=="all" and hit["stateRoot"]==pin["stateRoot"],"No exact retrieval for "+q)
                raw=call("get",**{k:hit[k] for k in ("imageId","objectId","stateRoot")})
                text=raw['content']
                require(text.startswith("source: skills/"+name+"/SKILL.md\n") and hit["objectId"]==raw["objectId"],"Search mismatch")
                require(text.split("\n\n",1)[-1].strip() in (HERE/'skills'/name/'SKILL.md').read_text(encoding="utf-8"),"Source mismatch")
                require(results['receipts'][0]['receiptId']==hit['receiptId'],"Wrong search receipt")
                trace.append(dict(topic=name,query=q,objectId=hit['objectId'],match=hit['match'],source=text.splitlines()[0]))
                if name==TOPIC:
                    main={"query":q,"receiptId":hit["receiptId"],"objectId":raw["objectId"],
                          "stateRoot":raw["stateRoot"],"content":text}
            miss=call("search",query="pineapple orchestra",imageIds=["skills"],limit=3)
            require(not miss['hits'],"Unrelated query returned a hit")
        return trace,main

    def verify(self,bundle,image):
        v=json.loads(self.cmd("cli","receipt","verify",bundle,"--pack",image))
        c=json.loads(self.cmd("cli","receipt","cite",bundle,"--pack",image))
        require(v['ok'] and v['integrity']=="record-and-replay" and v['decision']=="allow","Incomplete receipt")
        require(c['pack']['byteSha256']==v['byteSha256'] and c['pack']['stateRoot']==v['stateRoot'],"Citation pin mismatch")
        require(c["bundleSha256"]=="sha256-"+sha256(bundle.read_bytes()).hexdigest(),"Citation bundle mismatch")
        return v,c

    def replay(self,write=False):
        geometry=check_geometry()
        built,policy,pin=self.rebuild()
        if not write:
            require(pin==load(PACK/'pin.json') and built.read_bytes()==(PACK/IMAGE).read_bytes(),"Different image")
            require(load(policy)==load(PACK/'policy.json'),"Different policy")
        cfg=self.mount(built,policy,pin)
        trace,main=self.query(cfg,pin)
        fresh=self.root/'fresh.json'
        self.cmd("cli","receipt","export",main["receiptId"],"--config",cfg,"--out",fresh)
        verify,cite=self.verify(fresh,built)
        require(verify['receiptId']==main['receiptId'],"Receipt ID mismatch")
        require(str(self.root).encode() not in fresh.read_bytes(),"Bundle contains scratch path")
        if write:
            PACK.mkdir(exist_ok=True)
            EVIDENCE.mkdir(exist_ok=True)
            shutil.copyfile(built,PACK/IMAGE)
            shutil.copyfile(policy,PACK/'policy.json')
            dump(PACK/'pin.json',pin)
            shutil.copyfile(fresh,EVIDENCE/'query.receipt.json')
            for k,x in [('verify',verify),('cite',cite),('search',main),('queries',trace),('geometry',geometry)]:
                dump(EVIDENCE/(k+'.json'),x)
        check,citation=self.verify(EVIDENCE/'query.receipt.json',PACK/IMAGE)
        require(check==load(EVIDENCE/'verify.json') and citation==load(EVIDENCE/'cite.json'),"Changed evidence")
        require(trace==load(EVIDENCE/'queries.json') and geometry==load(EVIDENCE/'geometry.json'),"Unexpected result")
        saved=load(EVIDENCE/'search.json')
        require(saved['receiptId']==check['receiptId'] and {**main,'receiptId':check['receiptId']}==saved,"Changed retrieval")
        original=load(EVIDENCE/'query.receipt.json')["receipt"]
        require(original["query"]==saved["query"] and original["match"]=="all"
                and original["hitCount"]==1 and original["returned"][0]["objectId"]==saved["objectId"],
                "Search record and shipped receipt disagree")
        mount=load(HERE/"examples"/"mount.json")["mounts"][0]
        require(all(mount[k]==pin[k] for k in ("sha256","stateRoot")),"Refresh the example mount")
        print("OK  six paired poses, both orientations, two scales and eight witness cases")
        print("OK  byte-identical image, skills only, no export overrides or findings")
        print("OK  seven MCP searches plus reads, one unrelated query, shipped and fresh receipts")
        print("sha256   ",pin['sha256'])
        print("stateRoot",pin['stateRoot'])
        return trace

if __name__=="__main__":
    require(sys.argv[1:] in ([],["--refresh"]),"Usage: python3 scripts/replay.py [--refresh]")
    check_versions()
    with TemporaryDirectory(prefix='frame-witness-') as temp:
        Session(Path(temp)).replay(write='--refresh' in sys.argv)
