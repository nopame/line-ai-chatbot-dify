# ค่ากรอกฟอร์ม (ค่าเริ่มต้นของทุกหน้าจอที่ระบบติดตั้งต้องกรอก)

ไฟล์นี้บันทึกจากการติดตั้งจริง (30 พ.ย. 2569 · ปรับ 1 ธ.ค. 2569: OpenRouter, เอกสารบริษัทไฟล์เดียว, การ์ดแบบรายการ, webhook ผ่าน API · ปรับ 15 ธ.ค. 2569: เมนู Dify แบบใหม่, ผู้ใช้เลือกไฟล์เอง, ค่าลับ LINE คัดลอกจาก LINE Developers, ชุดคำสั่ง B10) · `prompt-dify.md` ใช้ค่าในไฟล์นี้เป็นค่าเริ่มต้นเวลากรอกฟอร์ม
แก้ค่าในคอลัมน์ "ค่าที่ใช้" ได้ · ค่าที่เขียนว่า `.env: XXX` ให้อ่านจากไฟล์ `.env` · ค่าลับ (key/token) ระบบไม่กรอกเอง ต้องให้ผู้ใช้วาง

---

## A. LINE

### A1. สร้าง LINE OA ใหม่
หน้า: `https://entry.line.biz/form/entry/unverified` (ลิงก์ "สร้างใหม่" ใน OA Manager เปิดแท็บใหม่ ให้ไปที่ URL นี้ตรง ๆ)

| ช่อง | บังคับ | ค่าที่ใช้ | หมายเหตุ |
|---|---|---|---|
| ชื่อบัญชี | ✔ | `.env: LINE_OA_NAME` (ค่าเริ่มต้น `Jong Stit AI (Demo)`) | ไม่เกิน 20 ตัวอักษร |
| อีเมล | ✔ | อีเมล Google ที่ล็อกอินอยู่ (ดูได้ที่ myaccount.google.com/personal-info) | ถามผู้ใช้ถ้ามีหลายบัญชี |
| ประเทศที่ตั้งบริษัท & ธุรกิจ | ✔ | ไทย | ค่าเริ่มต้นของหน้า |
| ชื่อบริษัท/ธุรกิจ | – | `Jong Stit Co., Ltd.` | ≤100 ตัวอักษร |
| ประเภทธุรกิจ (หลัก) | ✔ | องค์กรธุรกิจ, กลุ่มองค์กร | |
| ประเภทธุรกิจ (ย่อย) | ✔ | ธุรกิจ, องค์กร(อื่นๆ) | |

ลำดับหน้าจอ: กรอก → **ตกลง** (= ยอมรับข้อกำหนด) → หน้าตรวจสอบ → **เสร็จสิ้น** → ได้ basic ID (เช่น `@621bixep`) → เข้า OA ครั้งแรกจะมีหน้า **"ข้อตกลงเกี่ยวกับการใช้ข้อมูล"** กด **ยอมรับ** → popup "ยินดีต้อนรับ" กดปิด (×)

### A2. เปิด Messaging API
หน้า: `https://manager.line.biz/account/<basicId>/setting/messaging-api` → **ใช้ Messaging API**

| ช่อง | ค่าที่ใช้ | หมายเหตุ |
|---|---|---|
| โพรไวเดอร์ | สร้างใหม่ชื่อ `jongstit-ai-chatbot` (มีแล้วเลือกตัวเดิม) | **ห้ามมีคำว่า "line"** ในชื่อ (คำสงวน) ไม่งั้นขึ้น 400 Bad request |
| นโยบายความเป็นส่วนตัว (URL) | เว้นว่าง | ไม่บังคับ |
| ข้อกำหนดการใช้บริการ (URL) | เว้นว่าง | ไม่บังคับ |

ลำดับ: เลือก/สร้างโพรไวเดอร์ → **ยอมรับ** → หน้า URL นโยบาย กด **ตกลง** → ยืนยัน **ตกลง** (ผูกแล้วแก้ไม่ได้) → ได้ Channel ID (ใช้ในขั้น A5)

### A3. ตั้งค่าการตอบกลับ
หน้า: `https://manager.line.biz/account/<basicId>/setting/response` · กดสวิตช์แล้วบันทึกทันที (มีแถบ "บันทึกแล้ว")

| ตั้งค่า | ค่าเริ่มต้นของ OA ใหม่ | ค่าที่ใช้ | ลำดับที่กด |
|---|---|---|---|
| ข้อความตอบกลับอัตโนมัติ | เปิด | **ปิด** | 1 (ต้องปิดก่อนเปิดแชท) |
| ข้อความทักทายเพื่อนใหม่ | เปิด | **ปิด** (ปลั๊กอิน Dify ส่งข้อความต้อนรับแทน) | 2 |
| แชท | ปิด | **เปิด** (ให้แอดมินตอบเองได้) | 3 |
| Webhook | ปิด (กดไม่ได้) | เปิดในขั้น A6 หลังมี URL | – |

### A4. แชทกลุ่ม
หน้า: `https://manager.line.biz/account/<basicId>/setting` → "เข้าร่วมในแชท" = **ไม่อนุญาตให้เข้าร่วมกลุ่มหรือแชทแบบหลายคน** (ค่าเริ่มต้นของ OA ใหม่ ไม่ต้องแก้)

### A5. Channel access token
หน้า: `https://developers.line.biz/console/channel/<channelId>/messaging-api` (ถ้าคำสั่งเปิดหน้าค้าง ให้เปลี่ยน URL ด้วย JavaScript `location.href`)

| ช่อง | ค่าที่ใช้ |
|---|---|
| Channel access token (long-lived) | ยังไม่มี → **Issue** → ยืนยัน **Issue** · มีแล้ว → ใช้ตัวเดิม (ห้าม Reissue) |
| Channel secret | อยู่แท็บ Basic settings (และหน้า Messaging API ใน OA Manager) |

ระบบ**ไม่อ่าน**ค่าทั้งสองจากหน้าจอ (ระบบความปลอดภัยปฏิเสธ) · ผู้ใช้คัดลอกเองแล้ววางใน Dify (prompt A4) · Channel secret = 32 ตัวอักษร · token ~172 ตัวอักษร · ผู้ใช้จะเก็บลง `.env` เองด้วยก็ได้ แล้วใช้ `setup_check.py line-info` / `line-webhook` ได้

### A6. Webhook (หลังได้ URL จาก Dify)
ทางเลือก (ผู้ใช้ใส่ token ใน `.env` เอง): `python3 tools/setup_check.py line-webhook <URL>` → หน้าเดียวกับ A5 เปิด **Use webhook**
ทางหลัก: หน้าเดียวกับ A5 → Webhook settings → Edit → วาง URL → Update → **Verify** (ต้อง Success · ครั้งแรกมัก timeout รอ 5 วินาทีกดใหม่) → เปิด **Use webhook**

---

## B. Dify

### B0. ก่อนเริ่ม
- **ชื่อเมนู (Dify ธ.ค. 2569 · UI อังกฤษ):**

| ไทย (เดิม) | อังกฤษ (ปัจจุบัน) | URL |
|---|---|---|
| การผสานรวม → ผู้ให้บริการโมเดล | Integrations → Model Provider | `/integrations/model-provider` |
| การผสานรวม → การเพิ่ม | Integrations → Extension | `/integrations/extension` |
| สตูดิโอ | Studio | `/apps` |
| คลังความรู้ | Knowledge | `/datasets` · สร้าง `/datasets/create` |
| การทดสอบการดึงข้อมูล | Retrieval Testing | `/datasets/<id>/hitTesting` |
| ดูตัวอย่าง | Preview | ในหน้าแอป |
| ตีพิมพ์ → เผยแพร่การอัปเดต | Publish → Publish Update | ในหน้าแอป |
| บันทึก (ของแอป) | Logs | ในหน้าแอป |
| บันทึก / "ประหยัด" (ปุ่ม) | Save | – |

- **ล็อกอิน Dify ไว้ก่อนรัน prompt** (เหมือน Google และ LINE) · หน้าเลือกบัญชี Google มีหลายบัญชี เสี่ยงเลือกผิด
- หน้า signin / Marketplace มีแถบคุกกี้ → **Reject All**
- ตรวจบัญชีที่ล็อกอินจริงที่เมนูมุมล่างซ้าย · มี workspace อยู่แล้วใช้ตัวเดิมได้ (ชื่อเช่น "Dify's Workspace" ไม่ต้องเปลี่ยน) · แผนต้องเป็น **SANDBOX**

### B1. ติดตั้งปลั๊กอิน OpenRouter
หน้า: `https://cloud.dify.ai/plugins?category=discover` (เมนู การผสานรวม → ผู้ให้บริการโมเดล) → ค้น `openrouter` → การ์ด **OpenRouter** (langgenius · รองรับ LLM, text embedding, rerank) → ชี้เมาส์ที่การ์ดก่อน → **ติดตั้ง** (Install) → ยืนยัน **ติดตั้ง** (รอ ~10 วินาที)

### B2. ใส่ OpenRouter API key
ผู้ให้บริการโมเดล → การ์ด OpenRouter → **เพิ่มคีย์ API** (หรือ ตั้งค่า) → หน้าต่าง "การกำหนดค่าการอนุญาต API"

| ช่อง | บังคับ | ค่าที่ใช้ |
|---|---|---|
| ชื่อข้อมูลรับรอง | – | `dify-line-bot` |
| API Key | ✔ | `.env: OPENROUTER_API_KEY` (**ผู้ใช้วางเอง** · ขึ้นต้น `sk-or-v1-`) |
| ช่องอื่น | – | ค่าเริ่มต้น |

กด **บันทึก** → Dify ตรวจ key ให้ (จุดเขียว + ชื่อ credential บนการ์ด)
*(ติดตั้งจริงผ่านแล้ว 15 ธ.ค. 2569 · ปลั๊กอิน OpenRouter 0.4.0)*

### B3. โมเดลเริ่มต้นของระบบ
หน้า ผู้ให้บริการโมเดล → ปุ่ม **การตั้งค่าโมเดลระบบ** (มุมขวาบน) → หน้าต่าง Default Model Settings · ในแต่ละ dropdown พิมพ์ค้นชื่อรุ่นได้

| ช่อง | ค่าที่ใช้ |
|---|---|
| แบบจำลองการให้เหตุผลของระบบ (System Reasoning Model) | `AI_MODEL` ใน `.env` (ค่าเริ่มต้น `openai/gpt-6-luna` · ผู้ให้บริการ OpenRouter) |
| โมเดลการฝัง (Embedding Model) | `EMBEDDING_MODEL` ใน `.env` (ค่าเริ่มต้น `openai/text-embedding-3-small` · OpenRouter) |
| จัดอันดับโมเดลใหม่ (Rerank) | เว้น |
| Speech-to-Text / Text-to-Speech | เว้น |

กด **บันทึก** (ปุ่มอาจแปลว่า "ประหยัด") → แถบเตือนสีส้ม "ยังไม่ได้ตั้งค่าโมเดลระบบ" หายไป

### B4. คลังความรู้ "Jong Stit สินค้า"
หน้า: `https://cloud.dify.ai/datasets/create` → นำเข้าจากไฟล์ → อัปโหลด `Docs/1-สินค้า.md` (Sandbox อัปโหลดได้ **ครั้งละ 1 ไฟล์**) → **ถัดไป**

| ช่อง | ค่าที่ใช้ | หมายเหตุ |
|---|---|---|
| โหมดแบ่งชิ้น | ทั่วไป (General) | |
| ตัวคั่น | `[[สินค้า]]` | 1 สินค้า = 1 ชิ้น |
| ความยาวก้อนสูงสุด | `2000` characters | ชิ้นยาวสุด ~1,150 ตัวอักษร |
| การทับซ้อนของก้อน | `1` | ใส่ 0 ไม่ได้ ระบบปัดเป็น 1 (ไม่มีผลเพราะไม่มีชิ้นเกินความยาว) |
| แทนที่ช่องว่าง/บรรทัดใหม่ต่อเนื่อง | ✔ (ค่าเริ่มต้น) | |
| ลบ URL และอีเมล | ✘ (ค่าเริ่มต้น) | **ห้ามติ๊ก** ลิงก์สินค้าจะหาย |
| โหมดดัชนี | คุณภาพสูง (High Quality) | |
| โมเดลการฝัง | `openai/text-embedding-3-small` (OpenRouter) | |
| การค้นคืน | ไฮบริด → คะแนนถ่วงน้ำหนัก ความหมาย 0.7 / คำ 0.3 | |
| Top K | `8` | |
| เกณฑ์คะแนน | ปิด | |

กด **ดูตัวอย่าง Chunk** ต้องได้ราว 424 ชิ้น ขึ้นต้น "รหัสสินค้า:" → **บันทึกและประมวลผล** · ผลจริง: 424 ชิ้น เฉลี่ย 864 ตัวอักษร ใช้ 7.7 วินาที ~238k tokens

เปลี่ยนชื่อ: `/datasets/<id>/settings` → ชื่อความรู้ `Jong Stit สินค้า` · คำอธิบาย `สินค้าผ้าของ Jong Stit: ผ้าถัก ผ้า fleece ผ้าห่ม/โฮมเท็กซ์ไทล์ รหัสสินค้า สเปก การใช้งาน ลิงก์หน้าสินค้า` → ปุ่มบันทึก (แปลว่า "ประหยัด") · Dify ตั้งชื่อเริ่มต้นตามชื่อไฟล์ ต้องเปลี่ยนเอง

### B5. คลังความรู้ "Jong Stit เอกสาร"
สร้างด้วยไฟล์ `Docs/2-เอกสารบริษัท.md` ไฟล์เดียว (รวมข้อมูลบริษัท สมัครงาน นโยบายความเป็นส่วนตัว นโยบายคุกกี้ · เดิมแยก 4 ไฟล์ ต้องอัปโหลดทีละไฟล์)

| ช่อง | ค่าที่ใช้ | หมายเหตุ |
|---|---|---|
| โหมดแบ่งชิ้น | ทั่วไป แบบกำหนดเอง | **ห้ามใช้อัตโนมัติ** (ตัวคั่น `\n` แตกทุกบรรทัด หัวข้อแยกจากเนื้อหา) |
| ตัวคั่น | `\n## ` | 1 หัวข้อ `##` = 1 ชิ้น |
| ความยาวก้อนสูงสุด | `1024` characters | หัวข้อยาวสุด ~700 ตัวอักษร |
| การทับซ้อน | `50` (ค่าเริ่มต้น) | |
| โหมดดัชนี / โมเดลการฝัง / การค้นคืน | เหมือน B4 | |
| Top K | `4` | |

ผลที่ถูกต้อง: ~39 ชิ้น แต่ละชิ้นขึ้นต้นด้วยชื่อหัวข้อ เช่น "ข้อมูลบริษัท · ติดต่อ", "สมัครงาน · พนักงานฝ่ายผลิต (รับจำนวนมาก)", "คำถามที่พบบ่อย · มีใบรับรองมาตรฐานอะไรบ้าง"
ชื่อ `Jong Stit เอกสาร` · คำอธิบาย `ข้อมูลบริษัท Jong Stit (ที่ตั้ง ใบรับรอง เวลาทำการ ช่องทางติดต่อ การสั่งซื้อ) การสมัครงาน นโยบายความเป็นส่วนตัวและนโยบายคุกกี้`
ถ้าแบ่งผิดไปแล้ว: เปิดเอกสาร → ⋯ (มุมขวาบน) → **การตั้งค่าก้อน** → แก้ตัวคั่น → ดูตัวอย่าง Chunk → บันทึกและประมวลผล

### B6. ทดสอบการดึงข้อมูล (Retrieval Testing)
หน้า: `/datasets/<id>/hitTesting` → พิมพ์คำค้น → **การทดสอบ**

| คลัง | คำค้น | ผลที่ต้องได้ (อันดับต้น ๆ) | ผลรอบ 30 พ.ย. |
|---|---|---|---|
| สินค้า | ผ้าทำเสื้อโปโล | ผ้าโปโล / Polo / Pique | ✓ |
| สินค้า | ผ้าห่มเด็ก | ผ้าที่เหมาะกับผ้าห่ม | ~ (Jacquard / Sherpa) |
| สินค้า | fleece | ผ้าสำลี / Polar Fleece | ✓ |
| สินค้า | ผ้ารีไซเคิล | สินค้า "รีไซเคิล" | ✓ |
| สินค้า | P235 | P235 อันดับ 1 | ✓ |
| เอกสาร | เวลาทำการ เบอร์ติดต่อฝ่ายขาย | ชิ้น "ข้อมูลบริษัท · ติดต่อ" | ✓ |
| เอกสาร | สมัครงานฝ่ายผลิต | ชิ้น "สมัครงาน · พนักงานฝ่ายผลิต" | ✓ |
| เอกสาร | มีใบรับรองอะไรบ้าง | ชิ้น "คำถามที่พบบ่อย · มีใบรับรองมาตรฐานอะไรบ้าง" | (ใหม่ 1 ธ.ค.) |

ผ่านเมื่อ ≥ 7/8 · (ตั้งแต่ 1 ธ.ค. คำถามที่พบบ่อยย้ายจาก `system-prompt.txt` มาอยู่ในคลังเอกสาร)

### B7. Chatflow (นำเข้า DSL)
สร้างไฟล์: `python3 tools/make_dsl.py <ID คลังสินค้า> <ID คลังเอกสาร> dsl-app.yml` (ID ดูจาก URL `/datasets/<id>/…`) · ยังไม่มีคลัง: `python3 tools/make_dsl.py - - dsl-nokb.yml` (นำเข้าแอปก่อน แล้วเลือกคลังในโหนดทางหน้าเว็บ: Knowledge Retrieval = 2 คลัง · Retrieve More = คลังสินค้า · **Publish ไม่ได้จนกว่าจะมีคลัง**)
สตูดิโอ (`/apps`) → **นำเข้าแอป** → จากไฟล์ → อัปโหลด → **สร้าง** · แก้ภายหลัง: ⋯ ข้างชื่อแอป → **นำเข้า DSL** (ทับของเดิม) → ในหน้าดูตัวอย่างกด ↻ เริ่มบทสนทนาใหม่
ค่าที่ไฟล์ตั้งให้: Start (`displayName` ข้อความ · ไม่มีตัวแปรรูป: ยังไม่รองรับรูปจากลูกค้า) → IF/ELSE "ดูเพิ่ม?" (ข้อความขึ้นต้น "ดูเพิ่ม" หรือ "More:")
- ไม่ใช่: Knowledge Retrieval (2 คลัง, Top K 12, ถ่วงน้ำหนัก 0.7/0.3) → LLM (OpenRouter `AI_MODEL` ค่าเริ่มต้น `openai/gpt-6-luna`, temperature 0.3, Reasoning Effort ต่ำสุด + Hide the thought process = True ในรุ่นที่มีช่องนี้ (gpt-6-luna = none · claude-haiku-5.5 = low · gpt-4.1-mini ไม่มี), Context = result, memory 10, Vision ปิด, SYSTEM = ตั้งค่าบอท + system-prompt + `<context>`) → Build Cards → Collect Codes → Save Shown → Answer
- ใช่: Clean Query → Retrieve More (คลังสินค้า Top K 50 · Dify จำกัดจริงที่ 10) → Next Page (5 รายการถัดไป จากผลค้น + รายการสินค้าที่ฝังในแอป · ไม่ใช้ AI) → Save Shown (More) → Answer (More)
- ตัวแปรบทสนทนา `shown_codes` (รหัสที่แสดงแล้ว · ล้างเมื่อเปลี่ยนหัวข้อ)
Publish: ปุ่ม **ตีพิมพ์** มุมขวาบน → **ตีพิมพ์**

### B8. ปลั๊กอิน Line Bot (Product Cards) — `nopame/linebot_cards` (fork ของ kevintsai/linebot 0.0.6)
ติดตั้ง: หน้าปลั๊กอิน → **ติดตั้ง** (มุมซ้ายบน) → **GitHub** → `https://github.com/nopame/dify-linebot-cards` → เวอร์ชันล่าสุด → `linebot_cards.difypkg` → ติดตั้ง · หรือ **ไฟล์แพ็กเกจในเครื่อง** → อัปโหลด `.difypkg` จาก release · ขึ้นป้าย LOCAL PLUGIN · สถานะ "starting" ~3 นาที (ดูไอคอนงานข้างปุ่มติดตั้ง)
ไม่ใช้ `kevintsai/linebot` จาก Marketplace (ไม่มีการ์ด บล็อก ```cards จะโผล่เป็นข้อความดิบ)
สร้าง endpoint: การผสานรวม → **การเพิ่ม** (Extensions) → คลิกการ์ด → **ปลายทาง +**

| ช่อง | บังคับ | ค่าที่ใช้ |
|---|---|---|
| Endpoint Name | ✔ | `jongstit-line-cards` |
| Channel Secret | ✔ | **ผู้ใช้วางเอง** (LINE Developers → channel → Basic settings) · **32 ตัวอักษร** |
| Channel Access Token | ✔ | **ผู้ใช้วางเอง** (แท็บ Messaging API ล่างสุด) · **~172 ตัวอักษร** · ถ้ายาว 32 = วาง secret ผิดช่อง บอทจะเงียบใน LINE |
| Dify API Key | – | เว้นว่าง |
| Dify API URL | – | `https://api.dify.ai/v1` (ค่าเริ่มต้น) |
| Image Variable Name | – | ค่าเริ่มต้น (ไม่ใช้) |
| Image Prompt | – | **ลบให้ว่าง** (ยังไม่รองรับรูป · ว่าง = ปลั๊กอินไม่ส่งรูปเข้าบอท ลูกค้าส่งรูปมา แอดมินตอบเองในแชท OA) |
| Markdown to FlexMessage | – | False |
| Product Card Button Label | – | `ดูสินค้า` (ใช้เมื่อเปิด Show Button) |
| Product Card Template | – | **`list`** (ข้อความเดียว 5 แถว + ปุ่มดูเพิ่ม · `carousel` = การ์ดเลื่อนข้าง · `overlay` = การ์ดรูปเต็มแนวตั้ง ชื่อบนแถบทึบ ตั้งแต่ปลั๊กอิน 0.1.5) |
| List Template Header | – | `ผ้าแนะนำ · {count} รายการ` |
| Product Card Size | – | `nano` (ใช้กับ carousel · เล็กสุด ~3 ใบต่อจอ · micro ~2.5 ใบ · kilo ~1.3 ใบ · mega ใหญ่) |
| Product Card "More" Label | – | `ดูเพิ่ม` (ว่าง = ไม่มีปุ่ม/การ์ดดูเพิ่ม) |
| Product Card "More" Message | – | `ดูเพิ่ม: {query}` |
| Show Spec on Product Cards | – | False (ซ่อน gsm/หน้ากว้าง) |
| Show Button on Product Cards | – | False (แตะที่การ์ดเปิดหน้าสินค้าแทน) |
| Debug Mode | – | False |
| Welcome Message | – | ข้อความจาก `Docs/ข้อความต้อนรับ.txt` |
| Pass LINE Display Name to Dify | – | True (ค่าเริ่มต้น) |
| Display Name Variable | – | `displayName` (ค่าเริ่มต้น) |
| App | ✔ | Jong Stit LINE Bot (ต้อง Publish แล้ว) · พารามิเตอร์แอปที่เด้งขึ้นมาเว้นว่าง |

ปุ่มบันทึกแปลว่า **"ประหยัด"** · **Claude กรอก Channel Secret / Token เองไม่ได้** (กฎความปลอดภัย ใช้กับ Claude Desktop ด้วย) → กรอกช่องอื่นให้ครบ เปิดหน้า LINE Developers ไว้ให้ผู้ใช้คัดลอก แล้วหยุดให้ผู้ใช้วาง (prompt A4) · หลังวางตรวจความยาวด้วย B10 ข้อ 2
หลังบันทึก: Webhook URL = บรรทัด POST ของ endpoint (`https://<id>.ai-plugin.io/`) · อัปเกรดปลั๊กอินเวอร์ชันใหม่ → endpoint และ URL คงเดิม

### B9. รูปแบบการ์ดในคำตอบของบอท
LLM เขียนแค่รหัสสินค้า (กำหนดใน `Docs/system-prompt.txt`):
````
```cards
{"codes": ["P235", "P293G", "P368", "P237-PC7322", "P301"], "more": "ผ้าโปโล"}
```
````
แล้ว node **Build Cards** (Code ใน Chatflow) เติมชื่อ รูป ลิงก์ (ไทย/อังกฤษตามภาษาลูกค้า) จากผลค้นคลังจริง · ตัดรหัสที่ไม่มีจริงทิ้ง · เติมให้ครบ 5 จากผลค้น · ได้บล็อก `{"items":[...], "more": "..."}` ส่งให้ปลั๊กอิน
ปลั๊กอินแปลงเป็น Flex ตาม Product Card Template: **list** = ข้อความเดียว หัว "ผ้าแนะนำ · 5 รายการ" + 5 แถว (รูป 48px · ชื่อ 1 บรรทัด ยาวเกินขึ้น "..." · "รหัส · gsm") + ปุ่ม "ดูเพิ่ม" (แตะแล้วส่ง `ดูเพิ่ม: <หัวข้อ>`) · carousel = การ์ด 5 ใบ + การ์ดดูเพิ่ม
กดดูเพิ่ม: ไม่ผ่าน LLM · node **Next Page** เลือก 5 รายการถัดไปที่ไม่อยู่ใน `shown_codes` จากผลค้น แล้วต่อด้วยรายการสินค้าที่ฝังในแอป (ประเภทเดียวกันก่อน) → ดูได้เรื่อย ๆ ไม่ซ้ำ จนหมด (หมดแล้วไม่มีปุ่มดูเพิ่ม)
ดูคำตอบดิบได้ในหน้า **บันทึก** (Logs) ของแอป

### B10. ชุดคำสั่งตรวจและทดสอบเร็ว (รันในแท็บ cloud.dify.ai ที่ล็อกอินแล้ว)
ใช้แทนการกดทีละหน้า · ทดสอบใช้ได้จริง 15 ธ.ค. 2569 · API ภายในของ Dify อาจเปลี่ยน ถ้าใช้ไม่ได้ให้กลับไปทำทางหน้าเว็บ · **ห้ามแสดงค่าลับ แสดงได้แค่ความยาว** · คำสั่งหมดเวลาที่ ~45 วินาที

1. ตัวช่วย (วางครั้งเดียวต่อหน้า รีเฟรชแล้ววางใหม่):
```js
window.dj = async (u, body) => { const c = (document.cookie.match(/(?:^|; )(?:__Host-)?csrf_token=([^;]+)/) || [])[1] || '';
  const r = await fetch('/console/api' + u, { method: body ? 'POST' : 'GET', credentials: 'include', headers: { 'Content-Type': 'application/json', 'X-CSRF-Token': c }, body: body && JSON.stringify(body) });
  if (!r.ok) throw new Error('HTTP ' + r.status); return r; }; 'ok'
```
2. ตรวจ endpoint: ค่าลับถูกช่องหรือไม่ (secretLen 32 · tokenLen > 100):
```js
(await (await dj('/workspaces/current/endpoints/list?page=1&page_size=50')).json()).endpoints.map(e => ({ name: e.name, enabled: e.enabled, hook: e.hook_id, app: e.settings.app?.app_id, template: e.settings.card_template, secretLen: (e.settings.channel_secret || '').length, tokenLen: (e.settings.channel_access_token || '').length }))
```
3. Retrieval Testing (เว้น 6.5 วินาทีต่อคำ รันเบื้องหลัง แล้วอ่าน `[rtDone, rt]` ทีหลัง):
```js
window.rt = []; window.rtDone = false; (async () => { const P = '<ID คลังสินค้า>', D = '<ID คลังเอกสาร>';
  for (const [id, q] of [[P,'ผ้าทำเสื้อโปโล'],[P,'ผ้าห่มเด็ก'],[P,'fleece'],[P,'ผ้ารีไซเคิล'],[P,'P235'],[D,'เวลาทำการ เบอร์ติดต่อฝ่ายขาย'],[D,'สมัครงานฝ่ายผลิต'],[D,'มีใบรับรองอะไรบ้าง']]) {
    try { const j = await (await dj(`/datasets/${id}/hit-testing`, { query: q })).json(); rt.push([q, j.records.slice(0, 3).map(x => x.segment.content.slice(0, 70))]); } catch (e) { rt.push([q, String(e)]); }
    await new Promise(r => setTimeout(r, 6500)); } rtDone = true; })(); 'started'
```
4. ถามบอทแบบ Preview (ได้ `{ans, cid, sec, err}` · คุยต่อในบทสนทนาเดิมส่ง `cid` · หลายข้อให้รันเบื้องหลังแบบข้อ 3 เว้น 6 วินาที):
```js
window.ask = async (q, cid = '') => { const t = performance.now(); const r = await dj('/apps/<app id>/advanced-chat/workflows/draft/run', { query: q, inputs: { displayName: 'ทดสอบ' }, conversation_id: cid, files: [] });
  let ans = '', fin = null, err = null; for (const l of (await r.text()).split('\n')) { if (!l.startsWith('data:')) continue; let e; try { e = JSON.parse(l.slice(5)); } catch { continue; }
    if (e.conversation_id) cid = e.conversation_id; if (e.event === 'message') ans += e.answer || ''; if (e.event === 'workflow_finished') { fin = e.data?.outputs?.answer; err = e.data?.error || err; } if (e.event === 'error') err = e.message; }
  return { ans: fin || ans, cid, sec: Math.round((performance.now() - t) / 100) / 10, err }; }; await ask('สวัสดีครับ')
```
5. ข้อความจาก LINE ล่าสุดถึง Dify หรือไม่ (ใช้ตอนบอทเงียบ):
```js
const A = '/apps/<app id>', out = []; for (const c of (await (await dj(A + '/chat-conversations?page=1&limit=5&sort_by=-updated_at')).json()).data) for (const m of (await (await dj(`${A}/chat-messages?conversation_id=${c.id}&limit=10`)).json()).data) out.push([new Date(m.created_at * 1000).toLocaleString('en-GB'), m.query, (m.answer || '').slice(0, 60), m.status, m.error]); out
```
(ดูเวลาของแต่ละข้อความ ไม่ใช่เวลาของบทสนทนา · LINE รวมทุกข้อความของคนเดียวกันไว้บทสนทนาเดียว)
มีข้อความเวลาตรงกับที่ส่งและมีคำตอบ แต่ LINE เงียบ = Channel access token ผิด · ไม่มีรายการ = webhook ไม่ถึง Dify
