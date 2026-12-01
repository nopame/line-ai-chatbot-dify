# Prompt เริ่มต้น (สั้น) · วางอันนี้ใน Claude Desktop แท็บ Code

> คัดลอกเฉพาะข้อความในกรอบด้านล่าง วางในช่องแชทแล้วกดส่งครั้งเดียว · ระบบจะสร้างโฟลเดอร์ **"Line AI Chatbot" บน Desktop** ดาวน์โหลด repo ลงไป แล้วทำตาม `prompt-dify.md` (prompt ชุดใหญ่) ต่อเองจนจบ
> ก่อนส่ง: ล็อกอิน Chrome ครบ 4 เว็บ (Google, LINE OA Manager, LINE Developers, Dify) · เชื่อม Claude in Chrome · ในแท็บ Code เลือกโฟลเดอร์ **Desktop** (หรือโฟลเดอร์ "Line AI Chatbot" ถ้ามีแล้ว)
> OpenRouter key: วางเองในไฟล์ `.env` ของโฟลเดอร์นี้ ระบบจะหยุดรอให้วางถ้ายังไม่มี · **ห้ามวาง key ในแชท**

```
ติดตั้ง LINE AI Chatbot ของ Jong Stit ให้ฉันอัตโนมัติจนจบ
1. เตรียมโฟลเดอร์งาน: หาโฟลเดอร์ Desktop ของเครื่อง (Mac: ~/Desktop · Windows: %USERPROFILE%\Desktop หรือ %USERPROFILE%\OneDrive\Desktop ถ้ามี) → สร้างโฟลเดอร์ "Line AI Chatbot" ถ้ายังไม่มี (ถ้าโฟลเดอร์ที่เปิดอยู่คือ "Line AI Chatbot" อยู่แล้ว ใช้โฟลเดอร์นี้เลย)
2. โหลด repo ลงโฟลเดอร์นั้น (ถ้ายังไม่มีไฟล์ prompt-dify.md): curl -L -o repo.zip https://github.com/nopame/line-ai-chatbot-dify/archive/refs/heads/main.zip → แตกไฟล์ (tar -xf หรือ unzip) → ย้ายเนื้อหาในโฟลเดอร์ที่แตกได้ขึ้นมาไว้ใน "Line AI Chatbot" โดยไม่ทับไฟล์ที่มีอยู่แล้ว (เช่น .env) → ลบ zip และโฟลเดอร์ที่แตก · ตรวจว่ามี prompt-dify.md, Docs/, tools/
3. จากนี้ทำงานทั้งหมดในโฟลเดอร์ "Line AI Chatbot" (ทุกคำสั่งรันในโฟลเดอร์นี้) · บอกฉันว่าโฟลเดอร์อยู่ที่ไหน
4. อ่าน prompt-dify.md ทั้งไฟล์ แล้วทำตามข้อความใต้เส้น --- ทุกข้อ เหมือนฉันพิมพ์ข้อความนั้นให้เอง (ความยินยอมล่วงหน้า กฎความปลอดภัย และขั้นตอนในไฟล์ใช้กับงานนี้ทั้งหมด)
5. ห้ามเปิดดูไฟล์ .env ทั้งไฟล์ และห้ามวางค่าลับในแชท · เริ่มเลย ไม่ต้องถามคำถาม
```
