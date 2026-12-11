// Long Ngo, 2026. Apache-2.0. Mapping from LONG-VN-FOLD (MIT, see notice).
import {fold} from "./longfold.js";
const groups=["aàáạảãâầấậẩẫăằắặẳẵ","eèéẹẻẽêềếệểễ","iìíịỉĩ","oòóọỏõôồốộổỗơờớợởỡ","uùúụủũưừứựửữ","yỳýỵỷỹ","dđ","AÀÁẠẢÃÂẦẤẬẨẪĂẰẮẶẲẴ","EÈÉẸẺẼÊỀẾỆỂỄ","IÌÍỊỈĨ","OÒÓỌỎÕÔỒỐỘỔỖƠỜỚỢỞỠ","UÙÚỤỦŨƯỪỨỰỬỮ","YỲÝỴỶỸ","DĐ"];
const mapping=new Map(groups.flatMap(g=>Array.from(g.slice(1),c=>[c,g[0]])));
function scalar(s){if(typeof s!=="string"||/[\uD800-\uDFFF]/u.test(s))throw new TypeError("Invalid Unicode string");return s;}
export function encode(text){const normalized=scalar(text).normalize("NFC");const chars=Array.from(normalized),patches=[];const folded=chars.map((c,i)=>{const b=mapping.get(c);if(b!==undefined){patches.push([i,c]);return b;}return c;}).join("");return {format:"LONG-REV-1",folded,patches};}
export function decode(packet){if(!packet||packet.format!=="LONG-REV-1"||!Array.isArray(packet.patches))throw new TypeError("Invalid format");const chars=Array.from(scalar(packet.folded));let prev=-1;for(const p of packet.patches){if(!Array.isArray(p)||p.length!==2)throw new Error("Invalid patch");const [i,c]=p;if(!Number.isSafeInteger(i)||i<=prev||i>=chars.length||typeof c!=="string"||!mapping.has(c)||mapping.get(c)!==chars[i])throw new Error("Invalid patch");chars[i]=c;prev=i;}const result=chars.join("");if(result!==result.normalize("NFC")||fold(result)!==packet.folded)throw new Error("Invalid reconstructed NFC text");return result;}
export {fold};
// Hashes are corruption checks, not authentication.
async function sha(s){const bytes=await crypto.subtle.digest("SHA-256",new TextEncoder().encode(s));return Array.from(new Uint8Array(bytes),b=>b.toString(16).padStart(2,"0")).join("");}
export async function pack(text){const p=encode(text);return {...p,sha256:await sha(decode(p))};}
export async function unpack(p){const result=decode(p);if(typeof p.sha256!=="string"||p.sha256!==await sha(result))throw Error("Checksum mismatch");return result;}
