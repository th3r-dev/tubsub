# การตรวจจับ URL อันตรายด้วย machine learning: วิธีการและแนวทางประเมินผล

## บทคัดย่อ

blocklist ยังเป็นด่านแรกที่ browser และ gateway ใช้กัน URL อันตราย แต่จับได้เฉพาะ URL ที่มีคนพบและรายงานแล้ว บทความนี้อธิบายการใช้ machine learning ให้คะแนน URL ที่ยังไม่อยู่ในรายการ ครอบคลุม feature สามกลุ่ม ได้แก่ lexical, host-based และ content-based และ model สี่แบบ ตั้งแต่ logistic regression ไปจนถึง transformer encoder

อีกส่วนคือ protocol ประเมินผลที่แบ่งข้อมูลตามเวลา คงสัดส่วน class และเลือก threshold จากต้นทุน บทความนี้ยังไม่ได้ทดลองและไม่รายงานผลการทดลอง

**คำสำคัญ:** malicious URL detection, phishing, machine learning, concept drift, class imbalance

## 1 บทนำ

URL เป็นทางเข้าหลักของ phishing และการแจก malware ผู้โจมตีส่งมาทาง email, SMS หรือโฆษณา แล้วรอให้เหยื่อกด ระบบป้องกันจึงต้องตัดสินให้ได้เร็ว ก่อนที่หน้าปลายทางจะโหลด

วิธีที่ใช้กันมากคือ blocklist ซึ่งค้นหาได้เร็ว อธิบายง่าย และเตือนผิดน้อย แต่จะมีข้อมูลก็ต่อเมื่อมีคนเจอ รายงาน ยืนยัน และกระจายข้อมูลไปถึงเครื่องปลายทางแล้ว

งานของ Sheng และคณะ (2009) พบว่า phishing blacklist ครอบคลุมได้จำกัดในช่วงแรก ผู้โจมตีรู้ข้อนี้ จึงเปลี่ยน domain บ่อย ใส่ parameter สุ่ม ใช้บริการย่อลิงก์ หรือฝากหน้า phishing บนบริการที่คนเชื่อถือ

machine learning ช่วยตรงช่องว่างนี้ โดยเรียนรูปแบบจาก URL ในอดีต แล้วให้คะแนนความเสี่ยงกับ URL ที่ไม่เคยเห็น เป้าหมายคือเสริม blocklist

## 2 งานที่เกี่ยวข้อง

Ma และคณะ (2009a) เสนอใน "Beyond Blacklists" ให้จำแนกเว็บอันตรายจาก URL โดยไม่ต้องดูเนื้อหาของหน้า ใช้ lexical feature ของ URL ร่วมกับข้อมูล host เช่น IP, WHOIS และ DNS แล้วฝึก linear classifier งานต่อมาของกลุ่มเดียวกัน (2009b) ใช้ online learning ให้ model ปรับตามข้อมูลที่เข้ามาใหม่เรื่อย ๆ

ด้านเนื้อหา CANTINA ของ Zhang, Hong และ Cranor (2007) ใช้ TF-IDF ร่วมกับ search engine ส่วน Whittaker, Ryner และ Nazif (2010) รายงานระบบจำแนกหน้า phishing ขนาดใหญ่เพื่อดูแล blacklist

Sahoo, Liu และ Hoi (2017) สำรวจงานด้านนี้ตาม feature และ algorithm และชี้ปัญหาเรื่องปริมาณข้อมูล การได้ label และการปรับ model ตามภัยใหม่

งานกลุ่ม deep learning ลดการออกแบบ feature ด้วยมือ Zhang, Zhao และ LeCun (2015) แสดงแนวทาง character-level CNN กับข้อความทั่วไป Saxe และ Berlin (2017) ใช้ CNN ระดับตัวอักษรกับ URL, file path และ registry key ใน eXpose ส่วน URLNet ของ Le และคณะ (2018) เรียน representation จากทั้งระดับตัวอักษรและระดับคำของ URL พร้อมกัน

สำหรับการประเมิน Pendlebury และคณะ (2019) แสดงใน TESSERACT ว่าการปนข้อมูลต่างช่วงเวลา หรือใช้สัดส่วน class ที่ไม่สมจริง ทำให้ผลดูดีเกินจริง งานนั้นศึกษา Android malware แต่หลักการใช้กับ URL ได้

## 3 feature

feature ของ URL แบ่งตามแหล่งข้อมูลได้สามกลุ่ม แต่ละกลุ่มมีต้นทุน เวลา และความเสี่ยงต่างกัน ตารางที่ 1 สรุปไว้

**ตารางที่ 1** กลุ่ม feature และข้อแลกเปลี่ยน

| กลุ่ม | ต้องต่อ network | ตัวอย่าง | ข้อจำกัดหลัก |
|---|---|---|---|
| lexical | ไม่ต้อง | ความยาว, จำนวนจุด, token | ปลอมรูปแบบได้ง่าย |
| host-based | ต้องค้นข้อมูลภายนอก | อายุ domain, DNS, certificate | ช้า และข้อมูลหายได้ |
| content-based | ต้องโหลดหน้าเว็บ | HTML, JavaScript, form | แพง และเสี่ยงต่อระบบที่โหลด |

### 3.1 lexical

lexical feature คำนวณจากข้อความ URL อย่างเดียว เช่น ความยาวของ URL, hostname และ path, จำนวนจุด ขีด และตัวเลข, ความลึกของ path, จำนวน parameter, การใช้ IP แทนชื่อ domain, การมีเครื่องหมาย `@` และ entropy ของตัวอักษรใน hostname

อีกแบบคือแยก URL เป็น token ตามตัวคั่น แล้วทำ bag-of-words หรือ character n-gram วิธีนี้จับคำอย่าง `login`, `verify` หรือชื่อแบรนด์ที่โผล่ผิดตำแหน่งได้ และควรแยก token ของ hostname กับ path

ก่อนสกัด feature ต้อง normalize URL ด้วยขั้นตอนเดียวกันทั้งตอนฝึกและตอนใช้งาน ได้แก่ การจัดการตัวพิมพ์ของ scheme และ hostname, percent-encoding, punycode และ port มาตรฐาน

### 3.2 host-based

host-based feature บอกว่าใครอยู่หลัง URL เช่น อายุและวันหมดอายุของ domain, registrar, จำนวน IP, name server, ค่า TTL, autonomous system และข้อมูลใน TLS certificate domain ที่เพิ่งจดและเปลี่ยน IP บ่อยมักน่าสงสัยกว่า แต่ไม่ใช่หลักฐานพอในตัวเอง เพราะเว็บใหม่ที่ถูกต้องก็มีลักษณะเดียวกัน

ข้อมูลกลุ่มนี้ต้องเก็บ ณ เวลาที่พบ URL ถ้าไปค้น WHOIS หรือ DNS ของ URL เก่าในวันฝึก model ค่าที่ได้อาจเป็นสถานะหลังถูกปิดไปแล้ว model จะเรียนร่องรอยของการ takedown ซึ่งตอนใช้งานจริงยังไม่เกิด

### 3.3 content-based

content-based feature ได้จากหน้าที่โหลดจริง เช่น จำนวน form และช่องรหัสผ่าน, ปลายทางที่ form ส่งข้อมูลไป, สัดส่วนลิงก์ที่ออกนอก domain, iframe ที่ซ่อนอยู่, script ที่ถูก obfuscate, การ redirect และความคล้ายกับหน้าของแบรนด์ที่รู้จัก

ข้อมูลกลุ่มนี้ให้หลักฐานตรงที่สุด แต่ต้องโหลดใน sandbox ที่แยกจาก network ภายใน ผู้โจมตียังทำ cloaking ได้ คือแสดงหน้าปกติเมื่อเห็นว่าผู้เข้าชมเป็น crawler จึงควรเก็บผลการโหลดที่ล้มเหลวเป็นข้อมูลด้วย

### 3.4 ลำดับการใช้ feature

เราเสนอ cascade ขั้นแรกใช้ blocklist และ allowlist ขั้นที่สองใช้ model แบบ lexical ซึ่งเร็วและไม่ต้องต่อ network เฉพาะ URL ที่คะแนนก้ำกึ่งจึงส่งต่อให้ model ที่ใช้ข้อมูล host และเนื้อหา

## 4 model

กำหนดให้ URL คือ x และ label y เป็น 1 เมื่ออันตราย model ให้คะแนน s(x) ระหว่าง 0 ถึง 1 แล้วตัดสินว่าอันตรายเมื่อ s(x) ≥ τ โดยเลือก τ จาก validation set ไม่ใช่จาก test set

### 4.1 logistic regression

logistic regression คำนวณ s(x) = σ(w·φ(x) + b) เมื่อ φ(x) คือ vector ของ feature และ σ คือ sigmoid ฝึกด้วย log loss พร้อม L1 หรือ L2 regularization ข้อดีคือฝึกเร็ว ใช้กับ token แบบ sparse จำนวนมากได้ ดู weight เพื่ออธิบายการตัดสินได้ และอัปเดตแบบ online ได้

ข้อเสียคือเป็น linear ความสัมพันธ์ระหว่าง feature ต้องสร้างเอง แต่ควรมีเป็น baseline ทุกครั้ง

### 4.2 tree ensembles

random forest (Breiman, 2001) เฉลี่ยผลจาก decision tree หลายต้นที่ฝึกบนข้อมูลและ feature ที่สุ่มต่างกัน ส่วน gradient boosting (Friedman, 2001) เพิ่มต้นไม้ทีละต้นเพื่อแก้ความผิดพลาดของชุดก่อนหน้า XGBoost (Chen และ Guestrin, 2016) เป็น implementation ที่ใช้กันแพร่หลาย

model กลุ่มนี้เหมาะกับ feature แบบตารางที่ปนตัวเลขกับหมวดหมู่ จับความสัมพันธ์แบบ non-linear ได้โดยไม่ต้องปรับ scale ข้อที่ต้องระวังคือมันอาจยึด feature ที่บังเอิญแยก class ได้ในชุดข้อมูล เช่น ชุด benign ที่มีแต่หน้าแรกของเว็บดัง ทำให้ความยาว path กลายเป็นทางลัด

### 4.3 character-level CNN

character-level CNN รับ URL เป็นลำดับตัวอักษร แปลงแต่ละตัวเป็น embedding แล้วใช้ convolution หลายขนาดจับรูปแบบย่อย ตามด้วย pooling และ fully connected layer ไม่ต้องออกแบบ feature เอง และยังรับคำสะกดเพี้ยนหรือคำที่ไม่เคยเห็นได้

input มีความยาวจำกัด ถ้าตัดแต่ส่วนท้าย ผู้โจมตีอาจเติม path ยาว ๆ ดันส่วนสำคัญออกนอกหน้าต่าง จึงควรเก็บทั้งต้นและท้าย URLNet เพิ่ม branch ระดับคำเข้าไปด้วย

### 4.4 transformer encoder

transformer encoder (Vaswani และคณะ, 2017) ใช้ self-attention ให้ตำแหน่งต่าง ๆ ใน URL อ้างถึงกันได้โดยตรง จึงเรียนความสัมพันธ์ระยะไกลได้ เช่น ชื่อแบรนด์ใน path ที่ไม่ตรงกับ registered domain ใช้ tokenizer ระดับตัวอักษรหรือ subword ก็ได้

อีกทางคือ pre-train ด้วย URL ที่ไม่มี label แบบ masked token ตามแนว BERT (Devlin และคณะ, 2019) แล้ว fine-tune ด้วยข้อมูลที่มี label ข้อแลกเปลี่ยนคือใช้ข้อมูลและ compute มากกว่า และ latency สูงกว่า จึงควรพิสูจน์บน protocol ในหัวข้อ 5 ก่อนเลือกใช้

### 4.5 การเลือกใช้

เทียบ model ทั้งสี่บน split เดียวกันด้วยงบจูน hyperparameter เท่ากัน รายงาน latency และขนาด model คู่กับความแม่นยำ ถ้าใช้คะแนนเป็นความน่าจะเป็น ต้องตรวจ calibration ด้วย

## 5 วิธีประเมินผล

### 5.1 ชุดข้อมูลสาธารณะ

ISCX-URL2016 จาก University of New Brunswick มี URL ทั้ง benign และอันตรายหลายประเภท ใช้ตรวจ pipeline และเทียบกับงานเก่าได้ แต่เก็บมานานแล้ว จึงไม่พอเป็นหลักฐานว่ารับมือภัยปัจจุบันได้

PhishTank ให้ URL phishing ที่ชุมชนช่วยยืนยัน URLhaus ของ abuse.ch ให้ URL แจก malware ส่วนฝั่ง benign อาจเริ่มจาก Tranco (Le Pochat และคณะ, 2019) ซึ่งเป็นอันดับ domain ที่ปั่นได้ยากขึ้น

Tranco ให้แค่ domain จึงต้อง crawl เอา URL หน้าในมาด้วย ไม่อย่างนั้น model จะแยก class จากการมีหรือไม่มี path และการติดอันดับก็ไม่ได้รับประกันว่าทุก URL ปลอดภัย

### 5.2 การเตรียมข้อมูลและ time-based split

ขั้นแรกคือลบ URL ซ้ำหลัง normalize และจัดการ label ที่ขัดกัน จากนั้นแบ่งตามเวลาที่พบครั้งแรก โดย train มาก่อน validation และ validation มาก่อน test การสุ่มแบ่งทำให้ URL จาก campaign เดียวกันกระจายอยู่ทั้งสองฝั่ง ผลจึงสูงกว่าที่จะเจอจริง

ควรกันไม่ให้ registered domain เดียวกันข้ามฝั่ง หรืออย่างน้อยรายงานผลแยกระหว่าง domain ที่เคยเห็นกับไม่เคยเห็น vocabulary, scaler และการเลือก feature ต้อง fit จาก train เท่านั้น benign และอันตรายต้องมาจากช่วงเวลาเดียวกัน ไม่อย่างนั้น model อาจเรียนความต่างของยุคแทนความอันตราย

test set ควรแบ่งเป็นหลายช่วงต่อเนื่องและรายงานทีละช่วง จะเห็นว่าคะแนนลดเร็วแค่ไหน การจำลอง retrain ต้องใช้เฉพาะ label ที่มีจริง ณ เวลานั้น

### 5.3 class imbalance

ใน traffic จริง URL อันตรายเป็นส่วนน้อยมาก แต่ชุดข้อมูลทดลองมักมีสอง class ใกล้เคียงกัน การฝึกใช้ class weight หรือ undersampling ได้ แต่ test set ต้องคงสัดส่วนที่ใกล้กับการใช้งาน หรือถ่วงน้ำหนักกลับ และห้ามทำ oversampling ก่อนแบ่งข้อมูล

ปัญหานี้คือ base-rate fallacy ที่ Axelsson (2000) อธิบายไว้ในงาน intrusion detection ตัวอย่างสมมติเพื่อคำนวณเท่านั้น ไม่ใช่ผลทดลอง ให้มี URL 100,000 รายการ อันตราย 0.1% model มี recall 90% และ false positive rate 1%

จะจับได้ 90 จาก 100 รายการ แต่เตือนผิด 999 จาก 99,900 รายการ precision จึงเท่ากับ 90/1089 หรือประมาณ 8.3% เท่านั้น คำเตือนผิดจึงมากกว่าคำเตือนถูกหลายเท่า

### 5.4 precision, recall และ F1

ให้ TP, FP และ FN คือจำนวน true positive, false positive และ false negative

- precision = TP / (TP + FP) บอกว่าสิ่งที่ block ไปถูกกี่ส่วน
- recall = TP / (TP + FN) บอกว่าจับภัยได้กี่ส่วน
- F1 = 2 × precision × recall / (precision + recall) คือ harmonic mean ของสองค่า

accuracy ใช้ตัดสินไม่ได้เมื่อ class ไม่สมดุล เพราะ model ที่ตอบว่าปลอดภัยทุกครั้งก็ได้คะแนนสูง ควรรายงาน precision-recall curve ด้วย Saito และ Rehmsmeier (2015) แสดงว่ากราฟนี้ให้ข้อมูลมากกว่า ROC เมื่อข้อมูลไม่สมดุล และควรระบุ recall ที่ false positive rate ต่ำตามที่ระบบยอมรับได้

### 5.5 ต้นทุนของ false positive

F1 ให้น้ำหนัก precision กับ recall เท่ากัน ซึ่งอาจไม่ตรงกับความเสียหายจริง การ block เว็บธนาคารหรือระบบงานภายในทำให้งานหยุด สร้างภาระให้ helpdesk และทำให้ผู้ใช้หาทางปิดระบบป้องกัน ส่วน false negative อาจจบด้วยบัญชีผู้ใช้ถูกขโมย

กำหนดต้นทุนรวม C = c_FP × FP + c_FN × FN แล้วเลือก τ ที่ให้ C ต่ำสุดบน validation set ซึ่งถ่วงสัดส่วน class ตามจริงแล้ว ค่า c_FP และ c_FN ต้องมาจากเจ้าของระบบ ควรรายงานว่าผลเปลี่ยนอย่างไรเมื่ออัตราส่วนนี้เปลี่ยน

### 5.6 สรุป protocol

1. เก็บ URL พร้อมเวลา แหล่งที่มา และข้อมูล host ณ เวลาที่พบ
2. normalize, ลบรายการซ้ำ แล้วแบ่งตามเวลาและ domain
3. ฝึก baseline และ model อื่นด้วยงบจูนเท่ากัน
4. เลือก τ จาก validation ตามต้นทุน แล้วตรึงค่าไว้
5. รายงาน precision, recall, F1, false positive rate และ latency แยกตามช่วงเวลา
6. รัน blocklist อย่างเดียวบน test set เดียวกัน เพื่อดูว่า model จับเพิ่มได้เท่าใด

## 6 ข้อจำกัด

### 6.1 adversarial URL

ผู้โจมตีที่เดาได้ว่า model ดูอะไรจะปรับ URL หนี เช่น จด domain ล่วงหน้าให้มีอายุ ใช้ตัวอักษรหน้าตาคล้ายกัน เติม token ที่ดูปกติ หรือฝากบนบริการที่มีชื่อเสียงดี

การประเมินควรมีชุดทดสอบที่แปลง URL อันตรายด้วยวิธีเหล่านี้ adversarial training ช่วยได้กับรูปแบบที่คิดไว้แล้ว แต่ไม่รับประกันกับวิธีใหม่ จึงยังต้องมีการป้องกันชั้นอื่น เช่น MFA

### 6.2 concept drift

รูปแบบของ URL อันตรายเปลี่ยนตามเวลา ฝั่ง benign ก็เปลี่ยนด้วยเมื่อมีบริการและรูปแบบ URL ใหม่ Gama และคณะ (2014) สรุปวิธีรับมือ concept drift ไว้ ในระบบนี้ควรติดตามการกระจายของคะแนน สัดส่วนการ block และผลบนตัวอย่างที่เพิ่งได้ label

ระวัง feedback loop ด้วย URL ที่ถูก block จะไม่มีรายงานกลับมาว่าเตือนผิดหรือถูก จึงควรสุ่มบางส่วนให้คนตรวจซ้ำใน sandbox

### 6.3 privacy

URL อาจมีข้อมูลส่วนบุคคล token สำหรับ reset รหัสผ่าน หรือรหัส session อยู่ใน path และ parameter การส่ง URL เต็มไปตรวจที่ server หรือเก็บลง log จึงเป็นความเสี่ยงในตัวเอง ควรตัดหรือ hash ค่าที่อ่อนไหว จำกัดระยะเวลาเก็บ และจำกัดสิทธิ์การเข้าถึง

การรัน model แบบ lexical บนเครื่องผู้ใช้ช่วยลดข้อมูลที่ส่งออก ส่วนการ crawl ต้องระวังลิงก์แบบใช้ครั้งเดียว เพราะการเปิดเองอาจยืนยันบัญชีแทนเจ้าของ

## 7 สรุป

blocklist ยังจำเป็น แต่ตาม URL ใหม่ไม่ทัน machine learning เสริมช่องว่างนี้ได้ และการเรียง feature เป็น cascade ช่วยคุมทั้ง latency และความเสี่ยงจากการโหลดหน้าเว็บ

ควรเริ่มจาก logistic regression และ tree ensembles แล้วใช้ character-level CNN หรือ transformer encoder เมื่อคุ้มกับต้นทุนที่เพิ่ม ก่อนเลือก model ต้องมีการประเมินที่สมจริง งานต่อไปคือทดลองตาม protocol นี้และรายงานผลแยกตามช่วงเวลา

## เอกสารอ้างอิง

- Axelsson, S. (2000). The base-rate fallacy and the difficulty of intrusion detection. *ACM Transactions on Information and System Security*, 3(3).
- Breiman, L. (2001). Random forests. *Machine Learning*, 45.
- Chen, T., & Guestrin, C. (2016). XGBoost: A scalable tree boosting system. *Proceedings of KDD*.
- Devlin, J., Chang, M.-W., Lee, K., & Toutanova, K. (2019). BERT: Pre-training of deep bidirectional transformers for language understanding. *Proceedings of NAACL-HLT*.
- Friedman, J. H. (2001). Greedy function approximation: A gradient boosting machine. *The Annals of Statistics*, 29(5).
- Gama, J., Žliobaitė, I., Bifet, A., Pechenizkiy, M., & Bouchachia, A. (2014). A survey on concept drift adaptation. *ACM Computing Surveys*, 46(4).
- Le, H., Pham, Q., Sahoo, D., & Hoi, S. C. H. (2018). URLNet: Learning a URL representation with deep learning for malicious URL detection. arXiv:1802.03162.
- Le Pochat, V., Van Goethem, T., Tajalizadehkhoob, S., Korczyński, M., & Joosen, W. (2019). Tranco: A research-oriented top sites ranking hardened against manipulation. *Proceedings of NDSS*.
- Ma, J., Saul, L. K., Savage, S., & Voelker, G. M. (2009a). Beyond blacklists: Learning to detect malicious web sites from suspicious URLs. *Proceedings of KDD*.
- Ma, J., Saul, L. K., Savage, S., & Voelker, G. M. (2009b). Identifying suspicious URLs: An application of large-scale online learning. *Proceedings of ICML*.
- Mamun, M. S. I., Rathore, M. A., Lashkari, A. H., Stakhanova, N., & Ghorbani, A. A. (2016). Detecting malicious URLs using lexical analysis. *Proceedings of Network and System Security (NSS)*. Dataset ISCX-URL2016: https://www.unb.ca/cic/datasets/url-2016.html
- Pendlebury, F., Pierazzi, F., Jordaney, R., Kinder, J., & Cavallaro, L. (2019). TESSERACT: Eliminating experimental bias in malware classification across space and time. *Proceedings of USENIX Security*.
- PhishTank. https://phishtank.org/
- Sahoo, D., Liu, C., & Hoi, S. C. H. (2017). Malicious URL detection using machine learning: A survey. arXiv:1701.07179.
- Saito, T., & Rehmsmeier, M. (2015). The precision-recall plot is more informative than the ROC plot when evaluating binary classifiers on imbalanced datasets. *PLOS ONE*, 10(3).
- Saxe, J., & Berlin, K. (2017). eXpose: A character-level convolutional neural network with embeddings for detecting malicious URLs, file paths and registry keys. arXiv:1702.08568.
- Sheng, S., Wardman, B., Warner, G., Cranor, L. F., Hong, J., & Zhang, C. (2009). An empirical analysis of phishing blacklists. *Proceedings of the Conference on Email and Anti-Spam (CEAS)*.
- URLhaus, abuse.ch. https://urlhaus.abuse.ch/
- Vaswani, A., Shazeer, N., Parmar, N., Uszkoreit, J., Jones, L., Gomez, A. N., Kaiser, Ł., & Polosukhin, I. (2017). Attention is all you need. *Advances in Neural Information Processing Systems*.
- Whittaker, C., Ryner, B., & Nazif, M. (2010). Large-scale automatic classification of phishing pages. *Proceedings of NDSS*.
- Zhang, X., Zhao, J., & LeCun, Y. (2015). Character-level convolutional networks for text classification. *Advances in Neural Information Processing Systems*.
- Zhang, Y., Hong, J. I., & Cranor, L. F. (2007). CANTINA: A content-based approach to detecting phishing web sites. *Proceedings of WWW*.
