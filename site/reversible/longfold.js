// LONG-VN-FOLD 1.0.0 (MIT)
const groups = ["aàáạảãâầấậẩẫăằắặẳẵ","eèéẹẻẽêềếệểễ","iìíịỉĩ","oòóọỏõôồốộổỗơờớợởỡ","uùúụủũưừứựửữ","yỳýỵỷỹ","dđ","AÀÁẠẢÃÂẦẤẬẨẪĂẰẮẶẲẴ","EÈÉẸẺẼÊỀẾỆỂỄ","IÌÍỊỈĨ","OÒÓỌỎÕÔỒỐỘỔỖƠỜỚỢỞỠ","UÙÚỤỦŨƯỪỨỰỬỮ","YỲÝỴỶỸ","DĐ"];
const mapping = new Map(groups.flatMap(g => Array.from(g.slice(1), c => [c,g[0]])));
export function fold(text) {
  if (typeof text !== "string") throw new TypeError("Expected string");
  if (/[\uD800-\uDFFF]/u.test(text)) throw new TypeError("Ill-formed UTF-16");
  return Array.from(text.normalize("NFC"), c => mapping.get(c) ?? c).join("");
}
