Title: firewall rule บล็อก payment webhook หลัง deploy

หลัง deploy ขึ้น production เมื่อวาน firewall rule ตัวใหม่ drop webhook ขาเข้าจาก payment gateway ทำให้ order ค้างอยู่ที่ PENDING 37 รายการ

rule นี้ test บน staging แล้ว แต่ staging ใช้ IP allowlist คนละชุด

สิ่งที่ต้องทำ
- สร้าง branch จาก dev
- แก้ rule ให้ allow IP range ของ gateway
- เพิ่ม test case
- เปิด PR

merge หลัง review แล้วเท่านั้น ห้าม rollback ทั้ง release
