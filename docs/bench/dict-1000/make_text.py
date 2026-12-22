"""Build passage.md and used.toon by filling report templates with dictionary-form terms."""
import math
import random
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
TARGET_WORDS = 1000

TEMPLATES = [
    "สัปดาห์นี้ทีมปิดงานเรื่อง{slot}ได้ครบ และเริ่มดูเรื่อง{slot}ต่อ",
    "เมื่อเช้าเราพบว่า{slot}ทำงานผิดปกติ หลังจากมีคนแก้{slot}เมื่อคืน",
    "ตอนนี้{slot}ยังติดอยู่ที่{slot} คาดว่าจะเสร็จภายในวันศุกร์",
    "ฝั่งทดสอบแจ้งว่า{slot}ไม่ผ่าน เพราะ{slot}ส่งค่ามาไม่ครบ",
    "เราตัดสินใจ{slot}ก่อน แล้วค่อยกลับมาตรวจ{slot}อีกรอบ",
    "สาเหตุเบื้องต้นน่าจะมาจาก{slot}ที่ตั้งค่าผิดใน{slot}",
    "หลังแก้{slot}แล้ว ตัวเลขของ{slot}กลับมาอยู่ในระดับปกติ",
    "ผู้ดูแลระบบได้รับ{slot}ตอนตีสอง และเข้าไปตรวจ{slot}ทันที",
    "งาน{slot}เลื่อนออกไปหนึ่งวัน เนื่องจากต้องรอ{slot}จากอีกทีม",
    "รอบนี้เราเพิ่ม{slot}เข้าไปเพื่อลดปัญหาของ{slot}",
    "ระหว่างเวลา 10.00 ถึง 10.45 น. ผู้ใช้บางส่วนใช้{slot}ไม่ได้",
    "ทีมหลังบ้านกำลังไล่ดู{slot}เพื่อหาว่า{slot}หายไปตรงไหน",
    "ยังไม่มีหลักฐานว่า{slot}เกี่ยวข้องกับเหตุการณ์นี้",
    "เราได้เปิด{slot}ไว้ติดตามแล้ว และผูกกับ{slot}เรียบร้อย",
    "การเปลี่ยน{slot}ครั้งนี้กระทบ{slot}มากกว่าที่ประเมินไว้",
    "พรุ่งนี้จะลอง{slot}บนเครื่องทดลองก่อนขึ้นระบบจริง",
    "ลูกค้ารายงานว่า{slot}ช้ามากในช่วงบ่าย",
    "เมื่อตรวจ{slot}แล้วพบข้อผิดพลาดซ้ำกันหลายร้อยรายการ",
    "ทางแก้ชั่วคราวคือปิด{slot}แล้วสั่งให้{slot}เริ่มทำงานใหม่",
    "ขอให้ทุกคนอย่าเพิ่งแตะ{slot}จนกว่าเรื่อง{slot}จะเรียบร้อย",
    "ส่วนที่เหลือของ{slot}จะย้ายไปทำในรอบถัดไป",
    "เรายืนยันแล้วว่าข้อมูลใน{slot}ไม่เสียหาย",
    "ปัญหานี้เกิดเฉพาะเมื่อ{slot}กับ{slot}ทำงานพร้อมกัน",
    "ผลการตรวจพบว่า{slot}หมดอายุโดยไม่มีใครได้รับแจ้ง",
    "ทีมหน้าบ้านปรับ{slot}ใหม่ ทำให้หน้าเว็บโหลดเร็วขึ้นราวร้อยละยี่สิบ",
    "ตอนประชุมเช้ามีการพูดถึง{slot}ซึ่งยังไม่มีเจ้าของงาน",
    "ระบบพยายาม{slot}อยู่สามครั้งก่อนจะยอมแพ้",
    "เราจะเขียน{slot}เพิ่ม เพื่อไม่ให้{slot}พังแบบนี้อีก",
    "การตั้งค่า{slot}ถูกย้ายไปเก็บไว้ที่เดียวกับ{slot}แล้ว",
    "จากการคุยกับผู้เกี่ยวข้อง เรื่อง{slot}ต้องได้ข้อสรุปก่อนสิ้นเดือน",
    "ขั้นตอน{slot}ใช้เวลานานเกินไป จึงต้องแยก{slot}ออกมาทำต่างหาก",
    "คืนวันพุธมีการ{slot}ซึ่งทำให้{slot}หยุดตอบไปประมาณเจ็ดนาที",
    "ยอดคำขอที่ล้มเหลวลดลงหลังจากเปลี่ยนวิธีจัดการ{slot}",
    "ฝ่ายความปลอดภัยเตือนว่า{slot}ของเรายังเปิดกว้างเกินไป",
    "ตัวช่วยอัจฉริยะตอบผิดบ่อย เราจึงกำลังทบทวน{slot}และ{slot}",
    "เอกสารเรื่อง{slot}ปรับปรุงแล้ว ใครเข้าใหม่ให้อ่านก่อนเริ่มงาน",
    "เราเก็บ{slot}ไว้ครบแล้ว ถ้าจำเป็นสามารถย้อนกลับได้ภายในสิบนาที",
    "หัวหน้าทีมขอให้สรุปความคืบหน้าของ{slot}ส่งภายในเย็นนี้",
    "พอเพิ่ม{slot}เข้าไป อาการค้างของ{slot}ก็หายไป",
    "เหตุการณ์นี้ไม่กระทบ{slot} แต่ทำให้{slot}ล่าช้ากว่ากำหนด",
    "สิ่งที่ต้องทำต่อคือทบทวน{slot}และกำหนดผู้รับผิดชอบ{slot}ให้ชัดเจน",
    "อีกเรื่องที่ค้างคือ{slot} ซึ่งรอการอนุมัติมาตั้งแต่ต้นสัปดาห์",
]


def read_terms():
    rows = (HERE / "terms.toon").read_text(encoding="utf-8").splitlines()[1:]
    return [row.strip().split(",") for row in rows if row.strip()]


def count_words(text):
    thai = len(re.findall(r"[\u0e00-\u0e7f]", text))
    latin = len(re.findall(r"[A-Za-z]+", text))
    return thai, latin, thai // 6 + latin


def build():
    random.seed(7)
    terms = read_terms()
    paragraphs, used, deck = [], [], []
    while count_words(" ".join(paragraphs))[2] < TARGET_WORDS:
        line = len(paragraphs) * 2 + 1
        sentences = []
        for _ in range(random.randint(3, 5)):
            if not deck:
                deck = random.sample(TEMPLATES, len(TEMPLATES))
            parts = deck.pop().split("{slot}")
            sentence = parts[0]
            for tail in parts[1:]:
                en, dictionary, _said = random.choice(terms)
                used.append((line, en, dictionary))
                sentence += dictionary + tail
            sentences.append(sentence)
        paragraphs.append(" ".join(sentences))
    return paragraphs, used


def main():
    assert len(TEMPLATES) >= 40
    paragraphs, used = build()
    passage = "\n\n".join(paragraphs) + "\n"
    lines = passage.splitlines()
    assert all(dictionary in lines[line - 1] for line, _en, dictionary in used)
    (HERE / "passage.md").write_text(passage, encoding="utf-8", newline="\n")
    rows = "".join(f"  {line},{en},{dictionary}\n" for line, en, dictionary in used)
    (HERE / "used.toon").write_text(f"used[{len(used)}]{{line,en,dictionary}}:\n{rows}", encoding="utf-8", newline="\n")
    thai, latin, total = count_words(passage)
    print(f"paragraphs={len(paragraphs)} slots={len(used)} thai_chars={thai} latin_words={latin} words={total}")


if __name__ == "__main__":
    main()
