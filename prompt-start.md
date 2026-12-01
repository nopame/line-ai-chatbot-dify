# Prompt เริ่มต้น 2 ชุด · วางใน Claude Desktop แท็บ Code

ก่อนเริ่ม: ล็อกอิน Chrome ครบ 4 เว็บ (Google, LINE OA Manager, LINE Developers, Dify) · เชื่อม Claude in Chrome · ในแท็บ Code เลือกโฟลเดอร์ **Desktop**
คัดลอกเฉพาะข้อความในกรอบ วางในช่องแชทแล้วกดส่ง · **ห้ามวาง key ในแชท**

## ชุดที่ 1 · เตรียมโฟลเดอร์ + .env (~2 นาที)
ระบบสร้างโฟลเดอร์ "Line AI Chatbot" บน Desktop โหลด repo ลงไป สร้าง `.env` แล้วเปิดไฟล์ให้คุณใส่ key แล้วหยุดรอ

```
เตรียมติดตั้ง LINE AI Chatbot ของ Jong Stit (ยังไม่ต้องติดตั้ง)
1. หาโฟลเดอร์ Desktop ของเครื่อง (Mac: ~/Desktop · Windows: %USERPROFILE%\Desktop หรือ %USERPROFILE%\OneDrive\Desktop ถ้ามี) → สร้างโฟลเดอร์ "Line AI Chatbot" ถ้ายังไม่มี · ทำงานทั้งหมดในโฟลเดอร์นี้
2. ถ้ายังไม่มี prompt-dify.md: curl -L -o repo.zip https://github.com/nopame/line-ai-chatbot-dify/archive/refs/heads/main.zip → แตกไฟล์ (tar -xf หรือ unzip) → ย้ายเนื้อหาขึ้นมาไว้ในโฟลเดอร์นี้โดยไม่ทับไฟล์ที่มีอยู่ (เช่น .env) → ลบ zip และโฟลเดอร์ที่แตก · ตรวจว่ามี prompt-dify.md, Docs/, tools/
3. รัน python3 tools/setup_check.py env (บน Windows อาจเป็น python หรือ py) → ได้ไฟล์ .env (ไม่มีอยู่แล้วจะสร้างจาก .env.example · มีแล้วไม่ทับ) · ห้ามเปิดดู .env ทั้งไฟล์
4. เปิดไฟล์ .env ให้ฉันในโปรแกรมแก้ข้อความ (Mac: open -e .env · Windows: notepad .env)
5. หยุด แล้วบอกฉันสั้น ๆ: โฟลเดอร์อยู่ที่ไหน · ให้วาง OpenRouter key หลัง OPENROUTER_API_KEY= (สร้าง key ที่ https://openrouter.ai/settings/keys ตั้ง Credit limit หรือใช้ key ที่ผู้ดูแลให้) แก้ชื่อ OA/บอท/เพศ/รุ่นได้ถ้าต้องการ → บันทึกไฟล์ → แล้วส่ง prompt ชุดที่ 2
```

## ชุดที่ 2 · ติดตั้งอัตโนมัติจนจบ (~35–50 นาที)
ส่งหลังใส่ key ใน `.env` และบันทึกแล้ว · ใช้แชทเดิมต่อได้เลย

```
ติดตั้ง LINE AI Chatbot ของ Jong Stit ให้ฉันอัตโนมัติจนจบ
1. ทำงานในโฟลเดอร์ "Line AI Chatbot" บน Desktop (ที่เตรียมไว้จาก prompt ชุดที่ 1)
2. อ่าน prompt-dify.md ทั้งไฟล์ แล้วทำตามข้อความใต้เส้น --- ทุกข้อ เหมือนฉันพิมพ์ข้อความนั้นให้เอง (ความยินยอมล่วงหน้า กฎความปลอดภัย และขั้นตอนในไฟล์ใช้กับงานนี้ทั้งหมด)
3. ห้ามเปิดดูไฟล์ .env ทั้งไฟล์ และห้ามวางค่าลับในแชท · เริ่มเลย ไม่ต้องถามคำถาม
```
