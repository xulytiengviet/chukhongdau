import assert from "node:assert/strict";
import {readFileSync} from "node:fs";
import {encode,decode,fold,pack,unpack} from "./core.mjs";
const {vectors,malformed}=JSON.parse(readFileSync(new URL("gold.json",import.meta.url),"utf8"));
for(const v of vectors){assert.deepEqual(encode(v.input),v.packet);assert.equal(decode(v.packet),v.expected);assert.equal(fold(v.input),v.packet.folded);assert.equal(await unpack(await pack(v.input)),v.expected);}
for(const p of malformed)assert.throws(()=>decode(p));
const p=await pack("má");await assert.rejects(()=>unpack({...p,patches:[[1,"à"]]}));await assert.rejects(()=>unpack({...p,sha256:"bad"}));
assert.throws(()=>encode("\ud800"));assert.throws(()=>encode(null));
console.log(JSON.stringify({roundtrip:vectors.length,malformed:malformed.length,status:"PASS"}));
