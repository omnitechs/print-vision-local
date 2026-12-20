import {createHash} from "node:crypto";
import {mkdir,readFile,writeFile,statfs} from "node:fs/promises";
import {createWriteStream} from "node:fs";
import {Readable,Transform} from "node:stream";
import {pipeline} from "node:stream/promises";
import path from "node:path";

const root=path.resolve(".");
const commit="df8190ef7500459599ebf398c3d1f653754792fd";
await mkdir(root,{recursive:true});const disk=await statfs(root);
if(disk.bavail*disk.bsize<4*1024**3)throw Error("vision_disk_headroom");
const base=`https://raw.githubusercontent.com/TheSpaghettiDetective/obico-server/${commit}/`;
const files={"lib/onnx.py":"ml_api/lib/onnx.py","lib/meta.py":"ml_api/lib/meta.py","model/names":"ml_api/model/names","LICENSE":"LICENSE"};
const hashes={};
const expected={"lib/onnx.py": "8172ac7643bcfdacc254cdbdeb9da8314ade5eb25364106d75542f83c9798ff1", "lib/meta.py": "3f6af45b31ec3b857b35dddd505a0de322bbee70af328cdba30a21e9c5207f1a", "model/names": "ec7f201fd20e7bf6820ff7f59ceef35ad1a49f7998e93c2977dd71972aeba06b", "LICENSE": "8486a10c4393cee1c25392769ddd3b2d6c242d6ec7928e1414efff7dfb2f07ef"};
for(const [name,source] of Object.entries(files)){
 const r=await fetch(base+source,{signal:AbortSignal.timeout(20_000)});if(!r.ok)throw Error("upstream_source_unavailable");
 const bytes=Buffer.from(await r.arrayBuffer());if(bytes.length>128*1024)throw Error("upstream_source_too_large");
 if(createHash("sha256").update(bytes).digest("hex")!==expected[name])throw Error("source_checksum_failed");
 const target=path.join(root,"vendor",name);await mkdir(path.dirname(target),{recursive:true});await writeFile(target,bytes);hashes[name]=createHash("sha256").update(bytes).digest("hex");
}
await writeFile(path.join(root,"vendor/model/model.meta"),"classes=1\nnames=vendor/model/names\n");
const checksum=(await(await fetch(base+"ml_api/model/model-weights.onnx.sha256")).text()).trim();
const url=(await(await fetch(base+"ml_api/model/model-weights.onnx.url")).text()).trim();
if(checksum!=="0a6ebd8e30dbf6a450c50f9c0a5406f04ba7eb1c99fd5996e888c78bb383b9aa"||!url.startsWith("https://www.obico.io/static_pub/ml-models/"))throw Error("model_reference_invalid");
const target=path.join(root,"vendor/model/weights.onnx");
let existing=false;try{existing=createHash("sha256").update(await readFile(target)).digest("hex")===checksum;}catch{}
if(!existing){
 const r=await fetch(url,{signal:AbortSignal.timeout(180_000)});if(!r.ok||!r.body)throw Error("model_download_failed");
 const hash=createHash("sha256");let bytes=0;
 await pipeline(Readable.fromWeb(r.body),new Transform({transform(chunk,encoding,callback){bytes+=chunk.length;if(bytes>300*1024*1024){callback(Error("model_size_limit"));return;}hash.update(chunk);callback(null,chunk);}}),createWriteStream(target));
 if(hash.digest("hex")!==checksum)throw Error("model_checksum_failed");
}

console.log("Verified Obico model and loader",commit);
