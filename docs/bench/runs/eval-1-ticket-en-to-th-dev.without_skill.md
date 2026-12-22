หัวข้อ: กฎ firewall บล็อก webhook การชำระเงินหลัง deploy

หลัง deploy ขึ้น production เมื่อวาน กฎ firewall ตัวใหม่ drop webhook ขาเข้าจาก payment gateway ทำให้มี order ค้างสถานะ PENDING อยู่ 37 รายการ กฎนี้ทดสอบบน staging แล้ว แต่ staging ใช้ IP allowlist คนละชุด

สิ่งที่ต้องทำ
- แตก branch จาก dev
- แก้กฎให้อนุญาตช่วง IP ของ gateway
- เพิ่ม test case
- เปิด pull request

ให้ merge หลังผ่าน review แล้วเท่านั้น และห้าม rollback ทั้ง release
