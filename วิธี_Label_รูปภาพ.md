# 📝 วิธี Label รูปภาพเพื่อฝึก AI

## 🎯 ขั้นตอนการ Label รูปภาพ (Step-by-Step)

### ขั้นตอนที่ 1: อัปโหลดรูปภาพ

1. เปิดโปรแกรมที่ `http://localhost:8501`
2. ไปที่หน้า **"Upload & Analyze"** (หน้าหลัก)
3. คลิก **"Choose blood smear images"**
4. เลือกไฟล์รูปภาพที่ต้องการ label (JPG, PNG, JPEG)
5. รูปภาพจะถูกอัปโหลดและแสดงขึ้นมา

---

### ขั้นตอนที่ 2: ดูรูปภาพที่อัปโหลด

1. รูปภาพที่อัปโหลดจะแสดงใน expandable section
2. คลิกที่ **"Image 1: {ชื่อไฟล์}"** เพื่อขยายดูรูปภาพ
3. คุณจะเห็น:
   - รูปภาพต้นฉบับ (ซ้าย)
   - ปุ่ม "Analyze Image" (ขวา - ไม่บังคับ)
   - ส่วน Label Cell Type (ด้านล่าง)

---

### ขั้นตอนที่ 3: เลือก Label (ประเภทเซลล์)

1. **เลื่อนลงไปดูส่วน "📝 Label Cell Type for Training"**
2. **คุณจะเห็น dropdown menu** ที่เขียนว่า:
   ```
   ประเภทเซลล์ (Cell Type) - {ชื่อไฟล์}
   ```
3. **คลิกที่ dropdown** เพื่อเลือกประเภทเซลล์:
   - **Normal Lymphocyte (Class 0)** - เซลล์เม็ดเลือดขาวปกติ (lymphocyte)
   - **Normal Monocyte (Class 1)** - เซลล์เม็ดเลือดขาวปกติ (monocyte)
   - **Myeloblast (Class 2)** - เซลล์มะเร็งเม็ดเลือดขาวชนิด AML
   - **Lymphoblast (Class 3)** - เซลล์มะเร็งเม็ดเลือดขาวชนิด ALL
   - **Ap Promyelocytic (Class 4)** - APL (อันตราย - ต้องรักษาด่วน!)
   - **Monoblast (Class 5)** - AML monocytic variant
   - **Atypical Lymphocyte (Class 6)** - เซลล์ lymphocyte แบบ reactive

4. **เลือกประเภทเซลล์ที่ถูกต้อง** ตามรูปภาพที่เห็น

---

### ขั้นตอนที่ 4: บันทึกเข้า Training Dataset

1. **หลังจากเลือก Label แล้ว** คุณจะเห็นปุ่ม:
   ```
   💾 บันทึกและเพิ่มเข้า Training Dataset
   ```
2. **คลิกปุ่มนี้**
3. **ระบบจะแสดงข้อความ**:
   - ✅ บันทึกแล้ว: {ชื่อไฟล์} → {Label ที่เลือก}
   - 📊 ตอนนี้มี X รูปใน Training Dataset
   - 💾 บันทึกลงไฟล์: training_data/training_dataset.json

---

### ขั้นตอนที่ 5: ตรวจสอบใน Training Dataset

1. ไปที่หน้า **"Training Dataset"** (จาก sidebar)
2. คุณจะเห็น:
   - จำนวนรูปภาพทั้งหมด
   - จำนวนรูปภาพที่มี label แล้ว
   - ตารางแสดงรายละเอียดทั้งหมด
   - ตัวอย่างรูปภาพที่บันทึกไว้

---

## 💡 คำแนะนำ

### 1. **วิธีเลือก Label ที่ถูกต้อง**

- **ดูรูปร่างนิวเคลียส**:
  - กลม/รี → Lymphocyte หรือ Blast
  - หลายกลีบ → Neutrophil/Eosinophil/Basophil
  - กล้ามักกีบ → Monocyte หรือ APL

- **ดูขนาด**:
  - เล็ก (8-12 μm) → Normal Lymphocyte
  - ปานกลาง (12-18 μm) → Monocyte หรือ Atypical Lymphocyte
  - ใหญ่ (12-20 μm) → Blast cells

- **ดู Chromatin**:
  - หนาแน่น → Normal cells
  - ละเอียด → Blast cells

- **ดู Cytoplasm**:
  - มี granules มาก → Myeloblast หรือ APL
  - มี Auer rods → Myeloblast หรือ APL
  - ไม่มี granules → Lymphoblast

### 2. **กรณีไม่แน่ใจ**

- ถ้าไม่แน่ใจว่าเป็นเซลล์อะไร:
  - เลือก **"Normal Lymphocyte"** หรือ **"Normal Monocyte"** ถ้าดูปกติ
  - เลือก **"Atypical Lymphocyte"** ถ้าดูแปลกแต่ไม่แน่ใจว่าเป็น blast
  - ถ้าแน่ใจว่าเป็น blast แต่ไม่แน่ใจว่าเป็นชนิดไหน → เลือก **"Myeloblast"** หรือ **"Lymphoblast"** ตามที่คิดว่าใกล้เคียงที่สุด

### 3. **เมื่อเลือก Label ผิด**

- คุณสามารถ:
  1. อัปโหลดรูปภาพเดิมอีกครั้ง
  2. เลือก Label ใหม่
  3. กดปุ่มบันทึก → ระบบจะอัปเดท Label ใหม่

---

## 📸 ตัวอย่างการ Label

### ตัวอย่างที่ 1: Normal Lymphocyte
- **ลักษณะ**: เซลล์เล็ก นิวเคลียสกลม chromatin หนาแน่น cytoplasm น้อย
- **Label**: เลือก **"Normal Lymphocyte (Class 0)"**
- **การรักษา**: ไม่ต้องทำอะไร

### ตัวอย่างที่ 2: Myeloblast
- **ลักษณะ**: เซลล์ใหญ่ นิวเคลียสกลม chromatin ละเอียด มี nucleoli เด่น อาจมี Auer rods
- **Label**: เลือก **"Myeloblast (Class 2)"**
- **การรักษา**: AML - oncology referral

### ตัวอย่างที่ 3: APL (อันตราย!)
- **ลักษณะ**: เซลล์ใหญ่ มี granules มาก มี Auer rods หลายอัน (faggot cells)
- **Label**: เลือก **"Ap Promyelocytic (Class 4)"**
- **การรักษา**: APL EMERGENCY - ต้องรักษาทันที!

---

## ⚠️ สิ่งที่ต้องระวัง

1. **ต้องเลือก Label ทุกครั้ง** ก่อนกดปุ่มบันทึก
2. **ตรวจสอบรูปภาพก่อน Label** เพื่อให้แน่ใจว่าเลือกถูกต้อง
3. **ข้อมูลที่บันทึกแล้ว** จะถูกเก็บไว้ใน `training_data/` folder
4. **ข้อมูลไม่หายไป** แม้จะ refresh หน้าเว็บ (เพราะบันทึกลงไฟล์แล้ว)

---

## 🔍 ตำแหน่งไฟล์ที่บันทึก

- **Training Dataset JSON**: `training_data/training_dataset.json`
- **รูปภาพแยกตาม Label**: 
  - `training_data/normal_lymphocyte/`
  - `training_data/myeloblast/`
  - `training_data/lymphoblast/`
  - และอื่นๆ

---

## 📋 สรุปขั้นตอนสั้นๆ

1. **Upload** → อัปโหลดรูปภาพ
2. **Select** → เลือก Label จาก dropdown
3. **Save** → กดปุ่ม "💾 บันทึกและเพิ่มเข้า Training Dataset"
4. **Check** → ไปดูที่หน้า "Training Dataset" เพื่อยืนยัน

---

**หมายเหตุ**: ถ้ายังมีคำถามหรือต้องการความช่วยเหลือเพิ่มเติม สามารถถามได้เลยค่ะ! 😊

